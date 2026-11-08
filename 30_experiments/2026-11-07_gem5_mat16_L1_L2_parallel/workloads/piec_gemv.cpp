// Actual gem5-CIMD guest. Never execute this instruction binary on the host.
// ROI uses only tagged PuD row programs for products and reductions. The CPU
// stages/bit-packs input, issues commands and validates receipts; it does no MAC.
#include "cim_core.h"
#include "piec_op.hh"
#include "../gem5/piec_movement.hh"
#include "../gem5/piec_checkpoint.hh"
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>
#ifdef PIEC_SEQUENCE_CONTROL
#include "../validation/piec_sequence_backend.hh"
#endif

namespace {
constexpr size_t RB=piec_guest::RowBytes;
constexpr std::array<unsigned,8> SourceBits={8,8,8,8,10,11,11,11};
constexpr int K[4][4]={{1,-1,-1,-1},{1,2,-2,1},{3,-2,1,2},{2,2,-3,-1}};
#ifdef PIEC_SEQUENCE_CONTROL
constexpr const char* ResultPrefix="HOST_SEQUENCE_CONTROL_RESULT ";
constexpr const char* Backend="HOST_SEQUENCE_CONTROL_AP_AAP_NO_GEM5_TIMING";
constexpr bool NativeGem5=false;
#else
constexpr const char* ResultPrefix="PIEC_GEMV_RESULT ";
constexpr const char* Backend="GEM5_EXTENDED_BITPLANE_AP_AAP";
constexpr bool NativeGem5=true;
#endif
using Bytes=std::vector<uint8_t>;
using Words=std::vector<int64_t>;
struct Node {unsigned row=0,col=0,terms=0,start=0;};
struct Context {unsigned bits=8,mask=0;};
struct Counters {
    uint64_t productsData=0,productsCheck=0,physicalProductsData=0,physicalProductsCheck=0;
    uint64_t multiplyCommands=0,addCommands=0,LC=0,GB=0,checks=0,hookBatches=0;
    uint64_t pass=0,alarms=0,corrected=0,due=0,unmaterializable=0,supports=0;
    uint64_t stageBytes=0,stageValidData=0,stageValidCheck=0,synthetic=0,wideSameWidthAdds=0;
    unsigned peakOffers=0;
};

unsigned clog2(unsigned n){if(!n)throw std::runtime_error("zero term span");unsigned b=0;for(--n;n;n>>=1)++b;return b;}
unsigned population(unsigned n){return unsigned(__builtin_popcount(n));}
void fence(){asm volatile("mfence":::"memory");}
#ifdef PIEC_SEQUENCE_CONTROL
void stats_reset(){}
void stats_dump(){}
uint64_t ns(){return piec_sequence_control::ns();}
void carrier(void*dst,const void*a,const void*b,uint64_t size,uint64_t tag){piec_sequence_control::operation(dst,a,b,size,tag);}
#else
void stats_reset(){register uint64_t a asm("rdi")=0,b asm("rsi")=0;asm volatile(".byte 0x0f,0x04,0x40,0x00" : "+r"(a),"+r"(b)::"memory");}
void stats_dump(){register uint64_t a asm("rdi")=0,b asm("rsi")=0;asm volatile(".byte 0x0f,0x04,0x41,0x00" : "+r"(a),"+r"(b)::"memory");}
uint64_t ns(){uint64_t value;asm volatile(".byte 0x0f,0x04,0x07,0x00" : "=a"(value)::"memory");return value;}
void carrier(void*dst,const void*a,const void*b,uint64_t size,uint64_t tag){
    register uint64_t rdi asm("rdi")=reinterpret_cast<uint64_t>(dst);
    register uint64_t rsi asm("rsi")=reinterpret_cast<uint64_t>(a);
    register uint64_t rdx asm("rdx")=reinterpret_cast<uint64_t>(b);
    register uint64_t rcx asm("rcx")=size,r8 asm("r8")=tag;
    asm volatile(".byte 0x66,0x0f,0x38,0x46" : "+r"(rdi),"+r"(rsi),"+r"(rdx),"+r"(rcx),"+r"(r8)::"memory");
}
#endif
void row_operation(void*dst,const void*a,const void*b,unsigned aw,unsigned bw,unsigned ow,unsigned scratch,
                   unsigned mats,unsigned chips,unsigned columns,unsigned start,bool multiply){
#ifdef PIEC_SEQUENCE_CONTROL
    piec_sequence_control::operation(dst,a,b,columns|(uint64_t(start)<<16),piec_guest::descriptor(aw,bw,ow,scratch,mats,chips),multiply);
#else
    piec_guest::rowop(dst,a,b,aw,bw,ow,scratch,mats,chips,columns,start,multiply);
#endif
}
Bytes read_file(const std::filesystem::path&path,size_t expected){
    std::ifstream stream(path,std::ios::binary|std::ios::ate);
    if(!stream||stream.tellg()!=std::streamoff(expected))throw std::runtime_error("fixture size/open mismatch: "+path.string());
    Bytes values(expected);stream.seekg(0);stream.read(reinterpret_cast<char*>(values.data()),expected);
    if(!stream)throw std::runtime_error("fixture read failed: "+path.string());
    return values;
}
int signed8(uint8_t x){return x<128?int(x):int(x)-256;}
int16_t signed16(const Bytes&data,size_t index){uint16_t x=uint16_t(data[index*2])|(uint16_t(data[index*2+1])<<8);return int16_t(x);}
int64_t signed64(const Bytes&data,size_t index){uint64_t x=0;for(unsigned b=0;b<8;++b)x|=uint64_t(data[index*8+b])<<(8*b);return int64_t(x);}
uint64_t word_hash(const Words&values){uint64_t h=14695981039346656037ULL;for(auto v:values)for(unsigned b=0;b<8;++b)h=(h^uint8_t(uint64_t(v)>>(8*b)))*1099511628211ULL;return h;}

class Kernel {
    unsigned M,N,L,H,T,tiles,outputsPerBatch,groupsPerBatch,validGroups=0,batchFirst=0;
    bool m0=false,checked=false,inject=false,injected=false;
    uint8_t*work=nullptr;unsigned scratch,product,temp,A,B,tileRow,frontierRow,parentRow;
    std::vector<Context>contexts;
    Bytes W,x,R;Words golden,answer;
    std::vector<piec_checkpoint::Offer>offers;
    uint64_t epoch=0;
    Counters count;
    std::vector<std::array<int64_t,4>>checkAnswers;
    std::vector<std::pair<unsigned,unsigned>>checkpointKeys;
    unsigned width(unsigned b,unsigned terms)const{return b+8+clog2(terms);}
    uint8_t*row(unsigned r)const{return work+size_t(r)*RB;}
    unsigned oddmask()const{return 0xaaaa;}
    unsigned data_mask()const{
        unsigned m=0;for(unsigned j=0;j<validGroups;++j)m|=3u<<(2*j);return m;
    }
    void update_contexts(){
        contexts={{8,data_mask()}};
        if(!m0){contexts.push_back({10,0x0300});contexts.push_back({11,0xfc00});}
    }
    void set_value(unsigned r,unsigned bits,unsigned mat,unsigned col,int64_t value){
        for(unsigned p=0;p<bits;++p){auto&byte=row(r+p)[mat*64+col/8];const uint8_t mask=uint8_t(1u<<(col%8));
            byte=uint8_t((byte&uint8_t(~mask))|(((uint64_t(value)>>p)&1)?mask:0));}
    }
    int64_t get_value(unsigned r,unsigned bits,unsigned mat,unsigned col)const{
        uint64_t value=0;for(unsigned p=0;p<bits;++p)value|=uint64_t((row(r+p)[mat*64+col/8]>>(col%8))&1)<<p;
        if(value&(uint64_t(1)<<(bits-1)))value|=~((uint64_t(1)<<bits)-1);
        return int64_t(value);
    }
    void move(unsigned dst,unsigned src,unsigned bits,unsigned mask,unsigned sc,unsigned dc,unsigned kind,unsigned sm=0,unsigned dm=0){
        if(!mask)return;
        carrier(row(dst),row(src),row(src),piec_movement::size(sc,dc,4),piec_movement::tag(bits,kind,uint16_t(mask),1,sm,dm));
        if(kind==1)++count.LC;else ++count.GB;
    }
    void copy_node(unsigned dst,const Node&source,unsigned mask){
        for(auto c:contexts)if(auto selected=c.mask&mask)move(dst,source.row,width(c.bits,source.terms),selected,source.col,0,1);
    }
    void offer(const Node&node,unsigned mask,unsigned baseStart){
        if(m0)return;
        for(unsigned half=0;half<2;++half){
            if(!(mask&(half?0xaaaa:0x5555)))continue;
            for(unsigned group=0;group<validGroups;++group){
                ++count.checks;
                if(!batchFirst&&!group)checkpointKeys.emplace_back(baseStart+half*H+node.start,node.terms);
                if(!checked)continue;
                piec_checkpoint::Offer q;
                const unsigned start=baseStart+half*H+node.start;
                q.id=(uint64_t((batchFirst/4)+group)<<32)|(uint64_t(start)<<16)|node.terms;
                q.epoch=epoch+1;
                for(unsigned role=0;role<8;++role){
                    q.widths[role]=uint8_t(width(SourceBits[role],node.terms));
                    q.locations[role]={uint16_t(node.row),uint16_t(node.col+(role<4?role:group)),
                        uint8_t(role<4?2*group+half:8+2*(role-4)+half),0,0};
                }
                offers.push_back(q);
            }
        }
    }
    void offer_odd(const Node&node){
        if(m0)return;
        for(unsigned group=0;group<validGroups;++group){
            ++count.checks;
            if(!batchFirst&&!group)checkpointKeys.emplace_back(node.start,node.terms);
            if(!checked)continue;
            piec_checkpoint::Offer q;
            q.id=(uint64_t((batchFirst/4)+group)<<32)|(uint64_t(node.start)<<16)|node.terms;q.epoch=epoch+1;
            for(unsigned role=0;role<8;++role){q.widths[role]=uint8_t(width(SourceBits[role],node.terms));
                q.locations[role]={uint16_t(node.row),uint16_t(node.col+(role<4?role:group)),
                    uint8_t(role<4?2*group+1:9+2*(role-4)),0,0};}
            offers.push_back(q);
        }
    }
    void flush_batch(){
        if(offers.empty())return;
        if(offers.size()>256)throw std::runtime_error("checkpoint offer wave exceeds256");
        ++epoch;for(auto&q:offers)q.epoch=epoch;
        if(inject&&!injected){
            const auto&p=offers.front().locations[0];const auto bits=offers.front().widths[0];
            const int64_t original=get_value(p.row,bits,p.mat,p.column);
            const int64_t delta=original+1<(int64_t(1)<<(bits-1))?1:-1;
            set_value(p.row,bits,p.mat,p.column,original+delta);injected=true;++count.synthetic;
        }
        piec_checkpoint::Header header;header.count=uint32_t(offers.size());
        auto*descriptor=row(1000);auto*receipt=row(1008);
        std::memcpy(descriptor,&header,sizeof(header));std::memcpy(descriptor+sizeof(header),offers.data(),offers.size()*sizeof(offers[0]));
        std::memset(receipt,0,sizeof(piec_checkpoint::ReceiptHeader));fence();
        carrier(receipt,work,descriptor,0,piec_checkpoint::tag());fence();
        piec_checkpoint::ReceiptHeader rh;std::memcpy(&rh,receipt,sizeof(rh));
        if(rh.magic!=piec_checkpoint::Magic||rh.version!=1||rh.count!=offers.size())throw std::runtime_error("checkpoint native ACK header/count mismatch");
        for(size_t i=0;i<offers.size();++i){piec_checkpoint::Receipt r;std::memcpy(&r,receipt+sizeof(rh)+i*sizeof(r),sizeof(r));
            if(r.id!=offers[i].id||r.epoch!=offers[i].epoch||r.committedTick>rh.committedTick)throw std::runtime_error("checkpoint exactly-once epoch/fullACK mismatch");
            if(r.outcome==0)++count.pass;
            else{++count.alarms;count.supports+=r.supports;if(r.outcome==1&&r.physicalFit)++count.corrected;
                else if(r.outcome==2)++count.due;else ++count.unmaterializable;}
        }
        count.peakOffers=std::max(count.peakOffers,unsigned(offers.size()));++count.hookBatches;offers.clear();
    }
    // L1/L2 offer waves have 1024/512 descriptors. MAT payloads stay pinned
    // until this whole wave has ACKed; Q16 and each descriptor batch stay unchanged.
    void flush(){
        if(offers.size()<=256){flush_batch();return;}
        auto pending=std::move(offers);
        offers.clear();
        for(size_t first=0;first<pending.size();first+=256){
            const size_t end=std::min(first+256,pending.size());
            offers.assign(pending.begin()+first,pending.begin()+end);
            flush_batch();
        }
    }
    Node merge(Node left,Node right,unsigned mask,bool check,unsigned baseStart,bool oddOnly=false,unsigned destination=0){
        if(left.start+left.terms!=right.start)throw std::runtime_error("nonadjacent arithmetic children");
        Node parent{destination?destination:(left.row==A?B:A),left.col,left.terms+right.terms,left.start};
        for(auto c:contexts)if(auto selected=c.mask&mask){
            const auto a=width(c.bits,left.terms),b=width(c.bits,right.terms),out=width(c.bits,parent.terms);
            move(temp,right.row,b,selected,right.col,left.col,1);
            if(out==std::max(a,b))++count.wideSameWidthAdds;
            row_operation(row(parent.row),row(left.row),row(temp),a,b,out,scratch,selected,1,4,left.col,false);++count.addCommands;
        }
        if(check){if(oddOnly)offer_odd(parent);else offer(parent,mask,baseStart);}
        return parent;
    }
    Node reduce_rounds(std::vector<Node>nodes,unsigned mask,bool check,unsigned baseStart){
        while(nodes.size()>1){
            std::vector<Node>next;
            for(size_t i=0;i<nodes.size();i+=2)
                next.push_back(i+1<nodes.size()?merge(nodes[i],nodes[i+1],mask,check,baseStart):nodes[i]);
            if(check)flush();
            nodes.swap(next);
        }
        return nodes.front();
    }
    Node half_reduce(unsigned terms,unsigned mask,unsigned tileStart){
        std::vector<Node>leaves;
        for(unsigned first=0;first<terms;first+=L){
            const unsigned n=std::min(L,terms-first);std::vector<Node>products;
            for(unsigned k=first;k<first+n;++k)products.push_back(Node{product,4*k,1,k});
            auto root=reduce_rounds(products,mask,false,tileStart);offer(root,mask,tileStart);leaves.push_back(root);
        }
        // Raw first-leaf rows remain pinned until every pending offer ACKs.
        flush();return reduce_rounds(leaves,mask,true,tileStart);
    }
    void stage(){
        for(unsigned t=0;t<tiles;++t)for(unsigned mat=0;mat<16;++mat){
            unsigned bits=8;if(!m0&&mat>=8)bits=mat<10?10:11;
            const unsigned half=mat%2,valid=std::min(H,N>t*T+half*H?N-t*T-half*H:0);
            if((m0||mat<8)&&mat/2>=validGroups)continue;
            std::vector<std::array<uint64_t,8>>weights(bits),xs(8);
            for(unsigned h=0;h<valid;++h){
                const unsigned k=t*T+half*H+h;const int64_t xv=signed8(x[k]);
                for(unsigned local=0;local<4;++local){
                    const unsigned col=4*h+local;int64_t value=0;
                    if(m0||mat<8){const unsigned i=batchFirst+(mat/2)*4+local;if(i<M){value=signed8(W[size_t(i)*N+k]);++count.stageValidData;}}
                    else{const unsigned group=batchFirst/4+local;if(group<(M+3)/4){value=signed16(R,(size_t(group)*4+(mat-8)/2)*N+k);++count.stageValidCheck;}}
                    for(unsigned p=0;p<bits;++p)weights[p][col/64]|=((uint64_t(value)>>p)&1)<<(col%64);
                    for(unsigned p=0;p<8;++p)xs[p][col/64]|=((uint64_t(xv)>>p)&1)<<(col%64);
                }
            }
            for(unsigned p=0;p<bits;++p)std::memcpy(row(t*bits+p)+mat*64,weights[p].data(),64);
            for(unsigned p=0;p<8;++p)std::memcpy(row(tiles*bits+t*8+p)+mat*64,xs[p].data(),64);
            count.stageBytes+=uint64_t(bits+8)*64;
        }
    }
    void products(unsigned t,unsigned terms,unsigned mask){
        for(auto c:contexts)if(auto selected=c.mask&mask){
            row_operation(row(product),row(t*c.bits),row(tiles*c.bits+t*8),c.bits,8,c.bits+8,scratch,selected,1,4*terms,0,true);
            ++count.multiplyCommands;
            if(m0||c.bits==8)count.physicalProductsData+=uint64_t(population(selected))*4*terms;
            else count.physicalProductsCheck+=uint64_t(population(selected))*4*terms;
        }
    }
    Node tile(unsigned t){
        const unsigned start=t*T,left=std::min(H,N-start),right=std::min(H,N-start-left);
        Node a,b;
        if(left==right){products(t,left,0xffff);a=half_reduce(left,0xffff,start);b=a;b.start+=H;}
        else{
            products(t,left,0x5555);a=half_reduce(left,0x5555,start);
            if(right){products(t,right,0xaaaa);b=half_reduce(right,0xaaaa,start);b.start+=H;}
        }
        // A and B contain per-half coordinates. Move the even-MAT root to
        // an odd-MAT temporary, preserving all other MAT/column owners.
        for(auto c:contexts){const auto selected=c.mask&oddmask();
            for(unsigned mat=1;mat<16;mat+=2)if(selected&(1u<<mat))
                move(right?temp:tileRow,a.row,width(c.bits,a.terms),1u<<mat,a.col,a.col,2,mat-1,mat);
        }
        if(!right)return Node{tileRow,a.col,a.terms,start};
        Node combined{tileRow,b.col,left+right,start};
        for(auto c:contexts)if(auto selected=c.mask&oddmask()){
            row_operation(row(tileRow),row(temp),row(b.row),width(c.bits,left),width(c.bits,right),
                width(c.bits,left+right),scratch,selected,1,4,b.col,false);++count.addCommands;
        }
        offer_odd(combined);flush();return combined;
    }
public:
    Kernel(std::filesystem::path path,unsigned m,unsigned n,unsigned l,std::string mode,bool injectedControl):M(m),N(n),L(l),inject(injectedControl){
        if(!M||!N||M>4096||N>4096||(L!=1&&L!=2&&L!=4&&L!=8&&L!=12))throw std::runtime_error("bounded M/N and declared L1/2/4/8/12 required");
        m0=mode=="M0_DATA_ONLY";checked=mode=="CHECK_ONLY_HEALTHY"||mode=="P0_FULL";
        if(!m0&&!checked&&mode!="M1_MATCHED_CHECK_COMPUTE_BYPASS")throw std::runtime_error("unsupported mode");
        if(inject&&mode!="P0_FULL")throw std::runtime_error("controlled injection is P0_FULL only");
        H=L==12?120:128;T=H*2;tiles=(N+T-1)/T;outputsPerBatch=m0?32:16;groupsPerBatch=outputsPerBatch/4;
        const unsigned shift=L==12?48:0;scratch=304+shift;product=420+shift;temp=440+shift;A=472+shift;B=504+shift;
        tileRow=536+shift;frontierRow=568+shift;parentRow=728+shift;
        if(tiles*19>scratch||parentRow+32>1000)throw std::runtime_error("source/frontier/scratch or metadata row overlap");
        W=read_file(path/"W.i8",size_t(M)*N);x=read_file(path/"x.i8",N);R=m0?Bytes{}:read_file(path/"R.i16le",size_t((M+3)/4)*4*N*2);
        const auto gold=read_file(path/"golden.i64le",size_t(M)*8);golden.resize(M);for(unsigned i=0;i<M;++i)golden[i]=signed64(gold,i);
        answer.resize(M);checkAnswers.resize((M+3)/4);
        work=static_cast<uint8_t*>(cim_core::cim_malloc(1016*RB,0));if(!work)throw std::runtime_error("1016-row workspace allocation failed");
        cim_core::AllocationInfo info{};
        if(!cim_core::cim_allocation_info(work,&info)||info.first_row!=0||info.rows!=1016||info.subarray_virtual_base!=reinterpret_cast<uint64_t>(work))
            throw std::runtime_error("workspace must be one aligned allocated physical-subarray mapping");
        std::memset(work,0,1016*RB);if(!cim_core::cim_init_constants(work))throw std::runtime_error("constant initialization failed");
        std::cout<<"PIEC_GEMV_INIT workspace="<<reinterpret_cast<uint64_t>(work)<<" subarray="<<info.subarray_index
                 <<" rows=1016 reserved_checkpoint=1000:1015 L12_shift="<<shift<<" typed_backing_bytes="<<W.size()+x.size()+R.size()<<"\n";
        fence();
    }
    void run(const std::string&mode){
        // Finish all constructor/workspace/C0/C1 initialization traffic
        // outside the steady ROI; MFENCE alone cannot drain early-ACK writes.
        fence();carrier(row(1008),work,row(1000),1,piec_checkpoint::tag());fence();
        const uint64_t start=ns();stats_reset();fence();
        for(batchFirst=0;batchFirst<M;batchFirst+=outputsPerBatch){
            const auto validOutputs=std::min(outputsPerBatch,M-batchFirst);validGroups=(validOutputs+3)/4;update_contexts();stage();
            std::array<Node,5>frontiers{};std::array<bool,5>present{};
            for(unsigned t=0;t<tiles;++t){
                Node current=tile(t);unsigned order=0;
                while(present[order]){
                    const auto destination=current.row==tileRow?parentRow:tileRow;
                    current=merge(frontiers[order],current,oddmask(),!m0,0,true,destination);flush();
                    present[order]=false;++order;if(order>=present.size())throw std::runtime_error("frontier capacity exceeded");
                }
                copy_node(frontierRow+order*32,current,oddmask());current.row=frontierRow+order*32;current.col=0;
                frontiers[order]=current;present[order]=true;
            }
            Node root{};bool have=false;
            for(int order=4;order>=0;--order)if(present[unsigned(order)]){
                if(!have){root=frontiers[unsigned(order)];have=true;}
                else{unsigned destination=root.row==tileRow?parentRow:tileRow;
                    root=merge(root,frontiers[unsigned(order)],oddmask(),!m0,0,true,destination);flush();}
            }
            if(!have||root.start||root.terms!=N)throw std::runtime_error("final native root does not cover all terms");
            for(unsigned local=0;local<validOutputs;++local)answer[batchFirst+local]=get_value(root.row,width(8,N),2*(local/4)+1,local%4);
            if(!m0)for(unsigned j=0;j<validGroups;++j)for(unsigned a=0;a<4;++a)
                checkAnswers[batchFirst/4+j][a]=get_value(root.row,width(SourceBits[a+4],N),9+2*a,j);
            count.productsData+=uint64_t(validOutputs)*N;if(!m0)count.productsCheck+=uint64_t(validGroups)*4*N;
        }
        // Architectural x86 MFENCE alone does not drain gem5's early-ACK
        // DRAM write queue. The tagged DRAIN_ONLY barrier waits for it.
        fence();carrier(row(1008),work,row(1000),1,piec_checkpoint::tag());fence();
        const uint64_t end=ns();stats_dump();fence();
        // Everything below is offline scoring, outside the measured ROI.
        for(unsigned i=0;i<M;++i)if(answer[i]!=golden[i])throw std::runtime_error("native DATA differs from independent fixture golden at output"+std::to_string(i));
        if(!m0)for(unsigned group=0;group<(M+3)/4;++group)for(unsigned a=0;a<4;++a){int64_t expected=0;
            for(unsigned j=0;j<4;++j)if(group*4+j<M)expected+=K[a][j]*golden[group*4+j];
            if(checkAnswers[group][a]!=expected)throw std::runtime_error("native CHECK differs from independent K*golden");}
        for(unsigned r=0;r<1000;++r)for(unsigned byte=1024;byte<RB;++byte)
            if(row(r)[byte])throw std::runtime_error("unselected chip bitplanes damaged");
        if(count.productsData!=uint64_t(M)*N||(!m0&&count.productsCheck!=uint64_t((M+3)/4)*4*N))throw std::runtime_error("valid product count mismatch");
        if(checked&&(count.alarms!=count.synthetic||count.corrected!=count.synthetic||count.due||count.unmaterializable))
            throw std::runtime_error("unexpected alarm/outcome in clean or declared single-control input");
        std::sort(checkpointKeys.begin(),checkpointKeys.end());
        if(std::adjacent_find(checkpointKeys.begin(),checkpointKeys.end())!=checkpointKeys.end()||
           (!m0&&count.checks!=uint64_t(checkpointKeys.size())*((M+3)/4)))
            throw std::runtime_error("checkpoint node duplicate or per-group count mismatch");
        std::cout<<ResultPrefix<<"{\"status\":\"PASS\",\"M\":"<<M<<",\"N\":"<<N<<",\"L\":"<<L<<",\"mode\":\""<<mode
            <<"\",\"golden_match\":true,\"CHECK_golden_match\":"<<(m0?"null":"true")
            <<",\"output_checks\":"<<M<<",\"output_fnv1a64\":"<<word_hash(answer)<<",\"valid_DATA_products\":"<<count.productsData
            <<",\"valid_CHECK_products\":"<<count.productsCheck<<",\"physical_DATA_product_slots\":"<<count.physicalProductsData
            <<",\"physical_CHECK_product_slots\":"<<count.physicalProductsCheck<<",\"multiply_commands\":"<<count.multiplyCommands
            <<",\"add_commands\":"<<count.addCommands<<",\"LC_MOV\":"<<count.LC<<",\"GB_MOV\":"<<count.GB
            <<",\"checkpoints\":"<<count.checks<<",\"checkpoint_batches\":"<<count.hookBatches<<",\"peak_offer_wave\":"<<count.peakOffers
            <<",\"PASS\":"<<count.pass<<",\"alarms\":"<<count.alarms<<",\"CORRECTED\":"<<count.corrected<<",\"DUE\":"<<count.due
            <<",\"unmaterializable\":"<<count.unmaterializable<<",\"solver_supports\":"<<count.supports
            <<",\"source_staging_bytes\":"<<count.stageBytes<<",\"same_width_bounded_ADD_commands\":"<<count.wideSameWidthAdds
            <<",\"synthetic_symbol_controls\":"<<count.synthetic<<",\"ROI_start_ns\":"<<start<<",\"ROI_end_ns\":"<<end<<",\"steady_GEMV_ns\":"<<end-start
            <<",\"final_DRAM_DRAIN_barriers\":1"
            <<",\"initialization_DRAM_DRAIN_barriers_outside_ROI\":1"
            <<",\"ROI\":\"all_backing_to_working_staging_bitpacking_PuD_MOV_checkpoint_final_read_and_drain\""
            <<",\"backend\":\""<<Backend<<"\",\"native_gem5\":"<<(NativeGem5?"true":"false")<<",\"movement_timing\":\""<<(NativeGem5?"SERIAL_TRANSACTION_MODEL":"NO_SIMULATED_TIMING")<<"\",\"capture_feedback\":\""<<(checked?(NativeGem5?"NATIVE_DDR_WITH_CONTROLLER_MODEL_BARRIER":"HOST_FUNCTIONAL_CONTROL_NO_DDR_TIMING"):"BYPASS_DIAGNOSTIC")
            <<"\",\"quality_probability_claim\":false,\"active_MAT_budget\":16,\"outputs_per_batch\":"<<outputsPerBatch<<",\"values\":[";
        for(size_t i=0;i<answer.size();++i){if(i)std::cout<<',';std::cout<<answer[i];}
        std::cout<<"],\"checkpoint_graph_keys\":[";
        for(size_t i=0;i<checkpointKeys.size();++i){if(i)std::cout<<',';std::cout<<'['<<checkpointKeys[i].first<<','<<checkpointKeys[i].second<<']';}
        std::cout<<"]}\n";
    }
};
}

int main(int argc,char**argv){
    try{
        std::filesystem::path fixture;unsigned M=4096,N=4096,L=4;std::string mode="M1_MATCHED_CHECK_COMPUTE_BYPASS";bool inject=false;
        for(int i=1;i<argc;++i){std::string key=argv[i];
            if(key=="--inject-single-control")inject=true;
            else{if(i+1>=argc)throw std::runtime_error("missing command-line argument");std::string value=argv[++i];
                if(key=="--fixture"||key=="--fixtures")fixture=value;
                else if(key=="--M")M=unsigned(std::stoul(value));else if(key=="--N")N=unsigned(std::stoul(value));
                else if(key=="--L")L=unsigned(std::stoul(value));else if(key=="--mode")mode=value;
                else throw std::runtime_error("unknown option: "+key);}}
        if(fixture.empty())throw std::runtime_error("--fixture DIR required");
        Kernel kernel(fixture,M,N,L,mode,inject);kernel.run(mode);return 0;
    }catch(const std::exception&e){std::cerr<<"PIEC_GEMV_FAIL "<<e.what()<<'\n';return 2;}
}
