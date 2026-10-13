#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <functional>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using I=long long;
using Vec=std::vector<I>;
using Six=std::array<I,6>;
std::string q(const std::string&s){
  std::string o="\"";
  for(char c:s){
    if(c=='"'||c=='\\')o+='\\';
    if(c=='\n')o+="\\n";
    else o+=c;
  }
  return o+'"';
}
std::string arr(const Vec&v){
  std::string o="[";
  for(size_t i=0;i<v.size();++i){
    if(i)o+=',';
    o+=std::to_string(v[i]);
  }
  return o+"]";
}
std::string arr6(const Six&v){
  return arr(Vec(v.begin(),v.end()));
}
void need(bool b,const std::string&s){
  if(!b)throw std::runtime_error(s);
}
std::array<I,2> synd(const Six&a){
  return {
    a[0]+a[1]+a[2]+a[3]-a[4],a[0]+2*a[1]+3*a[2]+4*a[3]-a[5]
  };
}
struct D{
  bool ok=false;
  int row=-1,col=-1,bit=-1;
  I delta=0;
};
D direction(std::array<I,2>s){
  if(s[0]==0&&s[1]==0)return {
  };
  D a;
  int n=0;
  for(int r=0;r<6;r++){
    I u=r<4?1:(r==4?-1:0),v=r<4?r+1:(r==5?-1:0);
    I d=u?s[0]/u:s[1]/v;
    if(d&&u*d==s[0]&&v*d==s[1]){
      a.ok=true;
      a.row=r;
      a.delta=d;
      n++;
    }
  }
  if(n!=1)return {
  };
  return a;
}
int width(int r){
  return r<4?8:16;
}
I signed_raw(unsigned v,int bits){
  return v&(1U<<(bits-1))?I(v)-(1LL<<bits):I(v);
}
unsigned raw(I v,int bits){
  return unsigned(v)&((1U<<bits)-1);
}
struct Target{
  int row=0,col=0,bit=0,dir=0;
};
struct Fixture{
  int K=0;
  Vec W,R;
  std::vector<Vec>xs;
};
Fixture fixed(int K){
  Fixture f;
  f.K=K;
  for(int r=0;r<4;r++)for(int j=0;j<K;j++)f.W.push_back((71*r+13*j)%256-128);
  f.R.resize(2*K);
  for(int j=0;j<K;j++)for(int r=0;r<4;r++){
    f.R[j]+=f.W[r*K+j];
    f.R[K+j]+=(r+1)*f.W[r*K+j];
  }
  f.xs={
    Vec(K,1),Vec(K,0),Vec(K,0),Vec(K)
  };
  f.xs[1][0]=1;
  for(int j=0;j<K;j++)f.xs[3][j]=j%2?-1:1;
  return f;
}
struct Cost{
  I task_read=0,audit_read=0,probe_read=0,repair_read=0,readback_read=0,write=0,probe_products=0,audit_ops=0,task_products=0;
  I read()const{
    return task_read+audit_read+probe_read+repair_read+readback_read;
  }
};
struct Store{
  int K;
  bool unit;
  std::vector<unsigned char>b;
  Cost c;
  std::vector<std::string>ev;
  bool trace;
  Store(const Fixture&f,bool u,bool tr):K(f.K),unit(u),b(((8*f.K+15)/16)*16),trace(tr){
    for(int r=0;r<6;r++)for(int j=0;j<K;j++)set(r,j,r<4?f.W[r*K+j]:f.R[(r-4)*K+j]);
  }
  int off(int r,int j)const{
    return r<4?r*K+j:4*K+2*((r-4)*K+j);
  }
  I peek(int r,int j)const{
    int z=off(r,j);
    unsigned v=b[z];
    if(r>=4)v|=unsigned(b[z+1])<<8;
    return signed_raw(v,width(r));
  }
  void set(int r,int j,I v){
    int z=off(r,j);
    unsigned a=raw(v,width(r));
    b[z]=a&255;
    if(r>=4)b[z+1]=(a>>8)&255;
  }
  void log(const std::string&s){
    if(trace)ev.push_back(s);
  }
  int bytes(int r)const{
    return unit?16:(r<4?1:2);
  }
  I read(int r,int j,const std::string&kind){
    I n=bytes(r);
    if(kind=="task")c.task_read+=n;
    else if(kind=="probe")c.probe_read+=n;
    else if(kind=="audit")c.audit_read+=n;
    else if(kind=="readback")c.readback_read+=n;
    else c.repair_read+=n;
    I v=peek(r,j);
    int kind_code=kind=="task"?0:(kind=="probe"?1:(kind=="audit"?2:(kind=="repair"?3:4)));
    if(trace)log("[\"read\","+std::to_string(kind_code)+","+std::to_string(r)+","+std::to_string(j)+","+std::to_string(n)+","+std::to_string(v)+"]");
    return v;
  }
  bool expose(Target t,const std::string&label){
    I v=peek(t.row,t.col);
    unsigned a=raw(v,width(t.row));
    unsigned z=t.dir?(a|(1U<<t.bit)):(a&~(1U<<t.bit));
    set(t.row,t.col,signed_raw(z,width(t.row)));
    if(trace)log("{\"event\":\"exposure\",\"label\":"+q(label)+",\"row\":"+std::to_string(t.row)+",\"column\":"+std::to_string(t.col)+",\"bit\":"+std::to_string(t.bit)+",\"direction\":"+std::to_string(t.dir)+",\"before\":"+std::to_string(v)+",\"after\":"+std::to_string(peek(t.row,t.col))+"}");
    return a!=z;
  }
  Vec W()const{
    Vec a;
    for(int r=0;r<4;r++)for(int j=0;j<K;j++)a.push_back(peek(r,j));
    return a;
  }
  Vec R()const{
    Vec a;
    for(int r=4;r<6;r++)for(int j=0;j<K;j++)a.push_back(peek(r,j));
    return a;
  }
};
D rawdecode_syndrome(const Six&a,int j,std::array<I,2>sy){
  D d=direction(sy);
  if(!d.ok)return {
  };
  I mag=d.delta<0?-d.delta:d.delta;
  int b=0;
  while(b<16&&(1LL<<b)!=mag)b++;
  if(b>=width(d.row))return {
  };
  I v=a[d.row],old=v-d.delta;
  if(old<-(1LL<<(width(d.row)-1))||old>=(1LL<<(width(d.row)-1)))return {
  };
  if((raw(v,width(d.row))^raw(old,width(d.row)))!=(1U<<b))return {
  };
  d.col=j;
  d.bit=b;
  return d;
}
D rawdecode(const Six&a,int j){
  return rawdecode_syndrome(a,j,synd(a));
}
Six column(Store&s,int j,std::function<void(int)> hook={
}){
  Six a{
  };
  for(int r=0;r<6;r++){
    a[r]=s.read(r,j,"audit");
    if(hook)hook(r);
  }
  s.c.audit_ops+=11;
  return a;
}
struct Audit{
  bool clean=false;
  D d;
};
Audit audit(Store&s,std::function<void(int,int)>hook={
}){
  int n=0;
  D d;
  for(int j=0;j<s.K;j++){
    Six a=column(s,j,[&](int r){
      if(hook)hook(r,j);
    });
    auto y=synd(a);
    if(y[0]||y[1]){
      n++;
      d=rawdecode_syndrome(a,j,y);
    }
  }
  return {
    n==0,n==1?d:D{
    }
  };
}
struct Spec{
  std::string method="M1",scenario="stable",input="all1",mac="none";
  int epoch=1;
  bool unit=false;
  Target t;
};
struct Result{
  std::string outcome="ACCEPTED",event_status="N/A";
  bool manifested=false,initial_alarm=false,accepted_wrong=false,damaged=false,misrepair=false,output_effect=false,reset_ok=true,readback_ok=true;
  int writes=0,retry_requested=0,retry_performed=0,retry_completed=0,alarms=0,output_corrections=0,audit_triggers=0;
  std::vector<Six>published;
  std::vector<Vec>publication_inputs;
  std::vector<std::string>write_records;
  std::vector<std::array<I,6>>write_facts;
  Vec observedW,observedR,finalW,finalR;
  Six first_outputs{};
  Vec first_input;
  bool first_consumed=false;
  Cost cost;
  std::vector<std::string>events;
};
Six golden(const Fixture&f,const Vec&x){
  Six a{
  };
  for(int r=0;r<6;r++)for(int j=0;j<f.K;j++)a[r]+=(r<4?f.W[r*f.K+j]:f.R[(r-4)*f.K+j])*x[j];
  return a;
}
struct Engine{
  const Fixture&f;
  Spec sp;
  Store s;
  Result z;
  bool injected=false,renewed=false,mac_used=false;
  int task_index=0;
  Engine(const Fixture&a,const Spec&b,bool tr):f(a),sp(b),s(a,b.unit,tr){
    
  }
  void exposure(const std::string&label){
    bool changed=s.expose(sp.t,label);
    if(!injected){
      z.manifested=changed;
      injected=true;
    }
    else renewed=true;
  }
  void reset(){
    s.log("{\"event\":\"reset\",\"data_accumulators\":[0,0,0,0],\"checksum_accumulators\":[0,0],\"partials_cleared\":true,\"discard_tentative\":true}");
  }
  Six compute(const Vec&x,bool probe=false){
    // The MAC/probe result buffers are actual INT32; verification widens later.
    std::array<int32_t,6> accumulators{};
    for(int r=0;r<6;r++)for(int j=0;j<f.K;j++){
      if(!probe&&!injected&&task_index==0){
        if(sp.scenario=="during_first"&&r*f.K+j==f.K*3)exposure("during_first");
        if(sp.scenario=="before_operand"&&r==sp.t.row&&j==sp.t.col)exposure("before_operand");
      }
      I v=s.read(r,j,probe?"probe":"task");
      int32_t p=static_cast<int32_t>(v)*static_cast<int32_t>(x[j]);
      bool fault=sp.mac=="balanced_persistent"&&(r==0||r==4);
      if((sp.mac=="sign_transient"&&!mac_used&&r==0)||(sp.mac=="sign_persistent"&&r==0)){
        p=-p;
        mac_used=true;
      }
      if(fault)p=0;
      I next=I(accumulators[r])+p;
      need(next>=std::numeric_limits<int32_t>::min()&&next<=std::numeric_limits<int32_t>::max(),"INT32 bound violated");
      accumulators[r]+=p;
      if(probe)s.c.probe_products++;
      else s.c.task_products++;
    }
    Six a{};
    for(int r=0;r<6;r++)a[r]=accumulators[r];
    if(s.trace)s.log("{\"event\":\"compute\",\"kind\":"+q(probe?"probe":"task")+",\"outputs\":"+arr6(a)+",\"x\":"+arr(x)+"}");
    return a;
  }
  D locate(){
    int p=1;
    I k=64;
    while(k<f.K){
      p++;
      k*=64;
    }
    D candidate;
    int j=0;
    I radix=1;
    for(int h=0;h<p;h++){
      Vec x(f.K);
      for(int c=0;c<f.K;c++)x[c]=2*((c/radix)%64)+1;
      D d=direction(synd(compute(x,true)));
      if(!d.ok)return {
      };
      I a=d.delta<0?-d.delta:d.delta;
      int b=0;
      while(a&&a%2==0){
        b++;
        a/=2;
      }
      if(b>=width(d.row)||a<1||a>127||a%2==0)return {
      };
      int digit=int((a-1)/2);
      if(h==0){
        candidate=d;
        candidate.bit=b;
        candidate.delta=d.delta<0?-(1LL<<b):(1LL<<b);
      }
      else if(candidate.row!=d.row||candidate.bit!=b||(candidate.delta<0)!=(d.delta<0))return {
      };
      j+=digit*radix;
      radix*=64;
    }
    if(j>=f.K)return {
    };
    candidate.col=j;
    D authority=rawdecode(column(s,j),j);
    if(!authority.ok||authority.row!=candidate.row||authority.bit!=candidate.bit||authority.delta!=candidate.delta)return {
    };
    return authority;
  }
  bool repair(D d){
    if(!d.ok||z.writes>=1)return false;
    int pos=s.off(d.row,d.col),len=width(d.row)/8,start=sp.unit?pos/16*16:pos,n=sp.unit?16:len;
    std::vector<unsigned char>before(s.b.begin()+start,s.b.begin()+std::min(start+n,int(s.b.size())));
    I v=s.read(d.row,d.col,"repair"),a=v-d.delta;
    need((raw(v,width(d.row))^raw(a,width(d.row)))==(1U<<d.bit),"write not exact bit reversal");
    s.set(d.row,d.col,a);
    s.c.write+=n;
    z.writes++;
    z.write_facts.push_back({
      d.row,d.col,d.bit,v,a,d.delta
    });
    z.write_records.push_back("{\"row\":"+std::to_string(d.row)+",\"column\":"+std::to_string(d.col)+",\"bit\":"+std::to_string(d.bit)+",\"delta\":"+std::to_string(d.delta)+",\"before\":"+std::to_string(v)+",\"after\":"+std::to_string(a)+",\"unit_offset\":"+std::to_string(start)+",\"unit_bytes\":"+std::to_string(n)+"}");
    s.log("{\"event\":\"write\",\"record\":"+z.write_records.back()+"}");
    for(int k=0;k<int(before.size());k++)if(start+k<pos||start+k>=pos+len)need(before[k]==s.b[start+k],"unaffected physical unit byte changed");
    if(sp.scenario=="RB"&&!renewed){
      exposure("RB");
      z.event_status="REACHED";
    }
    I rb=s.read(d.row,d.col,"readback");
    if(sp.unit)for(int k=0;k<int(before.size());k++)if(start+k<pos||start+k>=pos+len)need(before[k]==s.b[start+k],"readback preserved byte mismatch");
    Six c=column(s,d.col);
    auto sy=synd(c);
    bool ok=rb==a&&!sy[0]&&!sy[1];
    z.readback_ok=z.readback_ok&&ok;
    s.log("{\"event\":\"readback_verified\",\"ok\":"+std::string(ok?"true":"false")+",\"column\":"+std::to_string(d.col)+",\"symbols\":"+arr6(c)+"}");
    if(ok&&sp.scenario=="USE"&&!renewed){
      exposure("USE");
      z.event_status="REACHED";
    }
    return ok;
  }
  void publish(const Six&a,const Vec&x){
    z.published.push_back(a);
    z.publication_inputs.push_back(x);
    if(s.trace)s.log("{\"event\":\"publication\",\"outputs\":"+arr6(a)+"}");
  }
  bool singleton(Six&a){
    D d=direction(synd(a));
    if(!d.ok)return false;
    a[d.row]-=d.delta;
    auto sy=synd(a);
    if(sy[0]||sy[1])return false;
    z.output_corrections++;
    return true;
  }
  bool task(const Vec&x){
    Six a=compute(x);
    auto sy=synd(a);
    bool alarm=sy[0]||sy[1];
    z.alarms+=alarm;
    if(task_index==0){
      z.initial_alarm=alarm;
      z.first_outputs=a;
      z.first_input=x;
      z.first_consumed=true;
    }
    if(!alarm){
      publish(a,x);
      task_index++;
      return true;
    }
    if(sp.method=="M0"){
      if(!singleton(a)){
        z.outcome="DUE";
        return false;
      }
      publish(a,x);
      task_index++;
      return true;
    }
    z.audit_triggers++;
    D d;
    if(sp.method=="M2")d=locate();
    else {
      Audit au=audit(s);
      d=au.d;
      if(au.clean&&sp.mac!="none"){
      }
    }
    if(sp.mac=="none"&&!d.ok){
      z.outcome="DUE";
      return false;
    }
    if(d.ok&&!repair(d)){
      z.outcome="DUE";
      return false;
    }
    z.retry_requested++;
    if(z.retry_performed){
      z.outcome="DUE";
      return false;
    }
    reset();
    z.retry_performed++;
    Six b=compute(x);
    auto sb=synd(b);
    if(sb[0]||sb[1]){
      z.alarms++;
      z.outcome="DUE";
      return false;
    }
    z.retry_completed++;
    publish(b,x);
    task_index++;
    return true;
  }
  bool epoch(const std::vector<Vec>&xs,bool later){
    z.audit_triggers++;
    Audit pre=audit(s);
    if(!pre.clean){
      if(!repair(pre.d)){
        z.outcome="DUE";
        return false;
      }
    }
    std::vector<Six>a;
    for(const auto&x:xs){
      a.push_back(compute(x));
      auto sy=synd(a.back());
      bool alarm=sy[0]||sy[1];
      z.alarms+=alarm;
      if(task_index==0){
        z.initial_alarm=alarm;
        z.first_outputs=a.back();
        z.first_input=x;
        z.first_consumed=true;
      }
      task_index++;
    }
    if(!injected&&sp.scenario=="after_last_mac")exposure("after_last_mac");
    z.audit_triggers++;
    Audit post=audit(s,[&](int r,int j){
      if(!later&&!injected&&sp.scenario=="after_post_word_read"&&r==sp.t.row&&j==sp.t.col)exposure("after_post_word_read");
    });
    bool alarm=std::any_of(a.begin(),a.end(),[](const Six&v){
      auto t=synd(v);return t[0]||t[1];
    });
    if(!post.clean||alarm){
      if(!post.clean&&!repair(post.d)){
        z.outcome="DUE";
        return false;
      }
      if(post.clean&&sp.mac=="none"){
        z.outcome="DUE";
        return false;
      }
      z.retry_requested++;
      if(z.retry_performed){
        z.outcome="DUE";
        return false;
      }
      reset();
      z.retry_performed++;
      a.clear();
      for(const auto&x:xs)a.push_back(compute(x));
      Audit final=audit(s);
      if(!final.clean||std::any_of(a.begin(),a.end(),[](const Six&v){
        auto t=synd(v);return t[0]||t[1];
      })){
        z.outcome="DUE";
        return false;
      }
      z.retry_completed++;
    }
    for(size_t i=0;i<a.size();i++)publish(a[i],xs[i]);
    return true;
  }
  Result run(){
    bool timing=sp.scenario=="during_first"||sp.scenario=="before_operand"||sp.scenario=="after_last_mac"||sp.scenario=="after_post_word_read";
    if(sp.mac=="none"&&sp.scenario!="clean"&&!timing)exposure(sp.scenario=="before_pre"?"before_pre":"initial");
    z.observedW=s.W();
    z.observedR=s.R();
    Vec x=sp.input=="onehot0"?f.xs[1]:(sp.input=="all0"?f.xs[2]:f.xs[0]);
    std::vector<Vec>seq(sp.epoch,x);
    if(sp.epoch==4&&f.xs.size()>=4&&sp.scenario!="stable")seq={
      f.xs[0],f.xs[1],f.xs[2],f.xs[3]
    };
    bool ok=sp.method=="M3"?epoch(seq,false):task(x);
    if(ok&&sp.scenario=="LATER"&&z.writes){
      exposure("LATER");
      z.event_status="REACHED";
    }
    if(ok){
      if(sp.method=="M3")epoch(seq,true);
      else task(x);
    }
    // Later reuse preserves bytes and the same one-rewrite/retry budget.
    for(int k=0;k<3;k++){
      s.read(sp.t.row,sp.t.col,"readback");
    }
    z.finalW=s.W();
    z.finalR=s.R();
    z.cost=s.c;
    z.events=std::move(s.ev);
    return z;
  }
};
// Hidden intended images are used only after the complete runtime episode.
// This classifier cannot trigger audits, choose a repair location or authorize writes.
void classify_result(const Fixture&f,Result&z){
  z.damaged=z.finalW!=f.W||z.finalR!=f.R;
  if(z.first_consumed)z.output_effect=z.first_outputs!=golden(f,z.first_input);
  for(size_t i=0;i<z.published.size();i++){
    if(z.published[i]!=golden(f,z.publication_inputs[i]))z.accepted_wrong=true;
  }
  for(const auto&wf:z.write_facts){
    I intended=wf[0]<4?f.W[wf[0]*f.K+wf[1]]:f.R[(wf[0]-4)*f.K+wf[1]];
    if(wf[4]!=intended)z.misrepair=true;
  }
}
Target coordinate(int n,int K,int dir){
  Target t;
  t.dir=dir;
  if(n<4*K*8){
    t.row=n/(K*8);
    t.col=(n/8)%K;
    t.bit=n%8;
  }
  else {
    n-=4*K*8;
    t.row=4+n/(K*16);
    t.col=(n/16)%K;
    t.bit=n%16;
  }
  return t;
}
std::string target_json(Target t){
  return "{\"row\":"+std::to_string(t.row)+",\"column\":"+std::to_string(t.col)+",\"bit\":"+std::to_string(t.bit)+",\"direction\":"+std::to_string(t.dir)+"}";
}
std::string strlist(const std::vector<std::string>&v){
  std::string a="[";
  for(size_t i=0;i<v.size();i++){
    if(i)a+=',';
    a+=v[i];
  }
  return a+"]";
}
std::string vecs(const std::vector<Vec>&v){
  std::vector<std::string>a;
  for(const auto&x:v)a.push_back(arr(x));
  return strlist(a);
}
std::string sixs(const std::vector<Six>&v){
  std::vector<std::string>a;
  for(const auto&x:v)a.push_back(arr6(x));
  return strlist(a);
}
std::string receipt(I id,const Fixture&f,const Spec&sp,const Result&z){
  return "{\"case_id\":"+std::to_string(id)+",\"K\":"+std::to_string(f.K)+",\"W\":"+arr(f.W)+",\"R\":"+arr(f.R)+",\"x\":"+arr(f.xs[0])+",\"target\":"+target_json(sp.t)+",\"method\":"+q(sp.method)+",\"epoch\":"+std::to_string(sp.epoch)+",\"granularity\":"+q(sp.unit?"unit16":"word")+",\"scenario\":"+q(sp.scenario)+",\"mac\":"+q(sp.mac)+",\"input\":"+q(sp.input)+",\"observed_W\":"+arr(z.observedW)+",\"observed_R\":"+arr(z.observedR)+",\"final_W\":"+arr(z.finalW)+",\"final_R\":"+arr(z.finalR)+",\"published_outputs\":"+sixs(z.published)+",\"publication_inputs\":"+vecs(z.publication_inputs)+",\"writes\":"+strlist(z.write_records)+",\"events\":"+strlist(z.events)+",\"outcome\":"+q(z.outcome)+",\"accepted_wrong\":"+(z.accepted_wrong?"true":"false")+",\"storage_damaged\":"+(z.damaged?"true":"false")+",\"manifested\":"+(z.manifested?"true":"false")+",\"read_bytes\":"+std::to_string(z.cost.read())+",\"write_bytes\":"+std::to_string(z.cost.write)+",\"retry_performed\":"+std::to_string(z.retry_performed)+",\"retry_completed\":"+std::to_string(z.retry_completed)+",\"readback_ok\":"+(z.readback_ok?"true":"false")+",\"misrepair\":"+(z.misrepair?"true":"false")+",\"initial_alarm\":"+(z.initial_alarm?"true":"false")+",\"reset_ok\":"+(z.reset_ok?"true":"false")+"}";
}
struct Writer{
  std::ofstream csv,validators,traces;
  I cases=0,violations=0,manifested=0,wrong=0,damaged=0,writes=0,retries=0,due=0,receipt_count=0,primary_wrong=0,primary_misrepair=0;
  std::map<std::string,I>strata;
  std::vector<std::string>witness;
  Writer(const std::string out):csv(out+"/results.csv"),validators(out+"/validator_cases.jsonl"),traces(out+"/cell_event_trace.jsonl"){
    need(bool(csv)&&bool(validators)&&bool(traces),"output stream open failed");
    csv<<"case_id,domain,K,method,epoch,granularity,scenario,input,object,row,column,bit,direction,manifested,initial_alarm,output_effect,outcome,accepted_wrong,storage_damaged,writes,misrepair,readback_ok,retry_requested,retry_performed,retry_completed,output_corrections,audit_triggers,event_status,read_bytes,write_bytes,task_read_bytes,audit_read_bytes,probe_read_bytes,repair_read_bytes,readback_read_bytes,probe_products,task_products,audit_integer_ops,retained_input_bytes,retained_output_bytes\n";
  }
  void add(const Fixture&f,const Spec&sp,const Result&z,bool capture,bool primary=true){
    cases++;
    manifested+=z.manifested;
    wrong+=z.accepted_wrong;
    if(primary){primary_wrong+=z.accepted_wrong;primary_misrepair+=z.misrepair;}
    damaged+=z.damaged;
    writes+=z.writes;
    retries+=z.retry_completed;
    due+=z.outcome=="DUE";
    bool bad=(sp.mac=="none"&&sp.scenario!="secondary_two_cell"&&(z.accepted_wrong||z.misrepair))||(sp.mac!="none"&&z.writes)||(sp.scenario=="clean"&&(z.writes||z.outcome!="ACCEPTED"))||z.writes>1||z.retry_performed>1;
    violations+=bad;
    strata[sp.method+"_E"+std::to_string(sp.epoch)+"|"+(sp.unit?"unit16":"word")+"|"+sp.scenario+"|"+sp.input+"|"+(sp.t.row<4?"W":"R")+"|bit"+std::to_string(sp.t.bit)+"|d"+std::to_string(sp.t.dir)+"|"+z.outcome]++;
    csv<<cases<<','<<(primary?"primary":"control")<<','<<f.K<<','<<sp.method<<','<<sp.epoch<<','<<(sp.unit?"unit16":"word")<<','<<sp.scenario<<','<<sp.input<<','<<(sp.t.row<4?"W":"R")<<','<<sp.t.row<<','<<sp.t.col<<','<<sp.t.bit<<','<<sp.t.dir<<','<<z.manifested<<','<<z.initial_alarm<<','<<z.output_effect<<','<<z.outcome<<','<<z.accepted_wrong<<','<<z.damaged<<','<<z.writes<<','<<z.misrepair<<','<<z.readback_ok<<','<<z.retry_requested<<','<<z.retry_performed<<','<<z.retry_completed<<','<<z.output_corrections<<','<<z.audit_triggers<<','<<z.event_status<<','<<z.cost.read()<<','<<z.cost.write<<','<<z.cost.task_read<<','<<z.cost.audit_read<<','<<z.cost.probe_read<<','<<z.cost.repair_read<<','<<z.cost.readback_read<<','<<z.cost.probe_products<<','<<z.cost.task_products<<','<<z.cost.audit_ops<<','<<sp.epoch*f.K<<','<<sp.epoch*6*4<<'\n';
    if(capture||bad){
      std::string r=receipt(cases,f,sp,z);
      validators<<r<<'\n';
      receipt_count++;
      for(const auto&e:z.events)if(e.empty()||e[0]!='[')traces<<"{\"case_id\":"<<cases<<",\"detail\":"<<e<<"}\n";
      if(!primary||bad)witness.push_back(r);
    }
    need(!bad,"supported invariant failure at case "+std::to_string(cases));
  }
};
void gate_checks(){
  for(int i=0;i<6;i++)for(int j=i+1;j<6;j++){
    I a=i<4?1:(i==4?-1:0),b=i<4?i+1:(i==5?-1:0),c=j<4?1:(j==4?-1:0),d=j<4?j+1:(j==5?-1:0);
    need(a*d-b*c!=0,"H determinant zero");
  }
  Fixture f=fixed(64);
  for(int r=0;r<6;r++)for(int b=0;b<width(r);b++){
    Store s(f,false,false);
    Target t{
      r,0,b,1
    };
    t.dir=1-((raw(s.peek(r,0),width(r))>>b)&1);
    I before=s.peek(r,0);
    need(s.expose(t,"gate"),"active exposure absent");
    I after=s.peek(r,0);
    for(int k=0;k<3;k++)need(s.read(r,0,"readback")==after,"read changed persistent cell");
    D d=rawdecode(column(s,0),0);
    need(d.ok&&d.row==r&&d.bit==b&&after-d.delta==before,"raw sign-bit reconstruction mismatch");
    s.set(r,0,before);
    need(s.peek(r,0)==before,"rewrite failed");
  }
}
Fixture load_fixture(const std::string p){
  std::ifstream in(p);
  int rows,K;
  in>>rows>>K;
  need(in&&rows==4&&K==128,"fixture must start 4 128");
  Fixture f;
  f.K=K;
  I v;
  for(int i=0;i<4*K;i++){
    in>>v;
    need(bool(in)&&v>=-128&&v<=127,"bad fixture W");
    f.W.push_back(v);
  }
  Vec x;
  for(int i=0;i<K;i++){
    in>>v;
    need(bool(in)&&v>=-128&&v<=127,"bad fixture x");
    x.push_back(v);
  }
  need(!(in>>v),"extra fixture token");
  f.R.resize(2*K);
  for(int j=0;j<K;j++)for(int r=0;r<4;r++){
    f.R[j]+=f.W[r*K+j];
    f.R[K+j]+=(r+1)*f.W[r*K+j];
  }
  f.xs={
    x,Vec(K),Vec(K),Vec(K)
  };
  f.xs[1][0]=1;
  for(int j=0;j<K;j++)f.xs[3][j]=j%2?-1:1;
  return f;
}
int main(int argc,char**argv){
  std::string profile="gate",out,fixture_path,locations_path;
  try{
    for(int i=1;i<argc;i++){
      std::string a=argv[i];
      need(i+1<argc,"missing option value");
      std::string v=argv[++i];
      if(a=="--profile")profile=v;
      else if(a=="--out")out=v;
      else if(a=="--fixture")fixture_path=v;
      else if(a=="--locations")locations_path=v;
      else throw std::runtime_error("unknown option "+a);
    }
    need(!out.empty(),"--out required");
    need(profile=="gate"||profile=="smoke"||profile=="deterministic"||profile=="followup","unknown profile");
    std::filesystem::create_directories(out);
    gate_checks();
    auto start=std::chrono::steady_clock::now();
    Writer w(out);
    Fixture f=profile=="followup"?load_fixture(fixture_path):fixed(64);
    std::vector<int>locations;
    I planned=0;
    auto run=[&](const Fixture&ff,Spec sp,bool capture,bool primary=true){
      Result z=Engine(ff,sp,capture).run();
      classify_result(ff,z);
      w.add(ff,sp,z,capture,primary);
    };
    // Clean controls are always explicit and do not use hidden equality for decisions.
    for(const std::string m:{
      "M0","M1","M2","M3"
    })for(bool unit:{
      false,true
    }){
      Spec sp;
      sp.method=m;
      sp.unit=unit;
      sp.scenario="clean";
      run(f,sp,profile=="gate"&&!unit&&(m=="M1"||m=="M3"),false);
    }
    for(bool unit:{false,true}){
      Spec sp;
      sp.method="M3";
      sp.epoch=4;
      sp.unit=unit;
      sp.scenario="clean";
      run(f,sp,profile=="gate",false);
    }
    if(profile=="followup"){
      std::ifstream in(locations_path);
      int n;
      while(in>>n)locations.push_back(n);
      need(locations.size()==128,"followup requires128 locations");
      std::vector<int>a=locations;
      std::sort(a.begin(),a.end());
      need(a.front()>=0&&a.back()<8192&&std::adjacent_find(a.begin(),a.end())==a.end(),"locations invalid/duplicated");
      planned=2560;
    }
    else if(profile=="deterministic"){
      for(int n=0;n<4096;n++)locations.push_back(n);
      planned=218880;
    }
    else {
      locations={
        0,7,8,31*8+6,63*8+7,64*8+7,2*64*8+3,3*64*8+7,4*64*8,4*64*8+15,4*64*8+64*16+15,4095
      };
      planned=profile=="gate"?0:I(locations.size())*2*3*4*2;
    }
    I primary_completed=0;
    if(profile!="gate"){
      std::vector<std::string>inputs=profile=="followup"?std::vector<std::string>{
        "random"
      }
      :std::vector<std::string>{
        "all1","onehot0","all0"
      };
      for(int n:locations)for(int dir:{
        0,1
      })for(const auto&input:inputs)for(const std::string m:{
        "M0","M1","M2","M3"
      })for(bool unit:{
        false,true
      })for(int E:{
        1,4
      }){
        if(E==4&&(profile!="followup"||m!="M3"))continue;
        Spec sp;
        sp.method=m;
        sp.epoch=E;
        sp.unit=unit;
        sp.input=input;
        sp.t=coordinate(n,f.K,dir);
        bool capture=w.receipt_count<16;
        run(f,sp,capture);
        primary_completed++;
      }
    }
    if(profile!="followup"){
      std::vector<int>subset;
      for(int r=0;r<6;r++)for(int j:{
        0,31,63
      })for(int b=0;b<width(r);b++){
        int n=r<4?(r*64+j)*8+b:2048+((r-4)*64+j)*16+b;
        subset.push_back(n);
      }
      if(profile!="deterministic")subset={
        7,2048+15,2048+64*16+15
      };
      for(int n:subset)for(int dir:{
        0,1
      })for(const std::string input:{
        "all1","onehot0"
      })for(const std::string m:{
        "M0","M1","M2","M3"
      })for(const std::string event:{
        "RB","USE","LATER"
      })for(bool unit:{
        false,true
      }){
        Spec sp;
        sp.t=coordinate(n,64,dir);
        sp.input=input;
        sp.method=m;
        sp.scenario=event;
        sp.unit=unit;
        run(f,sp,(profile=="gate"||profile=="deterministic")&&input=="all1"&&!unit&&((n==7&&dir==0)||(n==3087&&dir==1&&(m=="M1"||m=="M3"))));
        primary_completed++;
      }
      for(int n:subset)for(int dir:{
        0,1
      })for(const std::string event:{
        "before_pre","during_first","before_operand","after_last_mac","after_post_word_read"
      })for(bool unit:{
        false,true
      }){
        Spec sp;
        sp.t=coordinate(n,64,dir);
        sp.method="M3";
        sp.epoch=4;
        sp.scenario=event;
        sp.unit=unit;
        run(f,sp,(profile=="gate"||profile=="deterministic")&&n==7&&dir==0);
        primary_completed++;
      }
      if(profile!="deterministic")planned+=I(subset.size())*2*2*4*3*2+I(subset.size())*2*5*2;
    }
    // Compute-only negative controls: no physical stored-cell initiation.
    Fixture mf;
    mf.K=1;
    mf.W={
      2,0,0,0
    };
    mf.R={
      2,2
    };
    mf.xs={
      Vec{
        1
      },Vec{
        1
      },Vec{
        0
      },Vec{
        1
      }
    };
    for(const std::string mac:{
      "sign_transient","sign_persistent","balanced_persistent"
    })for(const std::string m:{
      "M0","M1","M2","M3"
    })for(bool unit:{
      false,true
    }){
      Fixture ff=mf;
      if(mac=="balanced_persistent"){
        ff.W={
          3,-1,0,0
        };
        ff.R={
          2,1
        };
      }
      Spec sp;
      sp.method=m;
      sp.unit=unit;
      sp.mac=mac;
      sp.scenario="mac_only";
      run(ff,sp,true,false);
    }
    // The distance-three boundary is intentionally outside primary denominators.
    Six secondary{
      4,2,2,0,6,10
    };
    D sd=rawdecode(secondary,0);
    need(sd.ok&&sd.row==1&&sd.delta==2,"secondary witness lost");
    secondary[sd.row]-=sd.delta;
    auto ss=synd(secondary);
    need(!ss[0]&&!ss[1]&&secondary[0]==4&&secondary[1]==0,"secondary wrong codeword witness lost");
    w.witness.push_back("{\"name\":\"secondary_two_cell_escape\",\"primary\":false,\"intended\":[0,2,2,0,4,10],\"observed\":[4,2,2,0,6,10],\"wrong_decoded\":[4,0,2,0,6,10],\"decoded_row\":1,\"delta\":2}");
    w.csv.flush();
    w.validators.flush();
    w.traces.flush();
    need(bool(w.csv)&&bool(w.validators)&&bool(w.traces),"output stream write failed");
    need(primary_completed==planned,"planned/completed primary matrix mismatch");
    std::ofstream witnesses(out+"/witness_cases.json");
    witnesses<<"{\"status\":\"PASS\",\"gate_assertions\":[\"all15_H_pair_determinants\",\"all64_augmented_column_bits_raw_sign_and_persistence\",\"single_rewrite_readback\",\"recurrence_and_epoch\",\"compute_only_storage_no_write\",\"secondary_two_cell_escape\"],\"cases\":"<<strlist(w.witness)<<"}\n";
    double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
    std::ofstream metrics(out+"/metrics.json");
    metrics<<"{\"status\":\"DONE\",\"profile\":"<<q(profile)<<",\"primary_planned_cases\":"<<planned<<",\"primary_completed_cases\":"<<primary_completed<<",\"all_completed_cases\":"<<w.cases<<",\"primary_accepted_wrong\":"<<w.primary_wrong<<",\"primary_misrepair\":"<<w.primary_misrepair<<",\"result_rows\":"<<w.cases<<",\"manifested_all_cases\":"<<w.manifested<<",\"accepted_wrong_all_cases\":"<<w.wrong<<",\"storage_damaged_all_cases\":"<<w.damaged<<",\"storage_rewrites_all_cases\":"<<w.writes<<",\"completed_retries_all_cases\":"<<w.retries<<",\"DUE_all_cases\":"<<w.due<<",\"supported_invariant_violations\":"<<w.violations<<",\"validator_case_count\":"<<w.receipt_count<<",\"software_seconds\":"<<std::setprecision(8)<<sec<<",\"strata\":{";
    bool comma=false;
    for(const auto&p:w.strata){
      if(comma)metrics<<',';
      comma=true;
      metrics<<q(p.first)<<':'<<p.second;
    }
    metrics<<"}}\n";
    std::ofstream cost(out+"/audit_and_repair_cost.md");
    cost<<"# Counted software traffic\n\nEach logical access reads one W8 byte or one R16 two-byte word. Unit16 mode charges one aligned 16-byte access per logical gather/MAC operand; no cache/coalescing is assumed. Repair charges a read-modify-write physical unit, a fresh unit readback and six-symbol column verification. Payload serialization is row-major W8 then row-major little-endian R16. All unaffected unit bytes are captured, preserved and checked.\n\nFull audit: 8K logical payload bytes, 6K individual gathers (96K bytes in unit16), 11K integer add/multiply/subtract operations (syndrome arithmetic only; decoder control operations separately excluded). Candidate:8 logical bytes /96 unit bytes. Odd probes: p=ceil(log_64 K), minimum1; each6K products and8K logical payload bytes. Every R product is charged. The original input retention reports E*K bytes, tentative augmented result retention6*E*4 bytes. Counts are software comparators, not LPDDR6 commands, energy or hardware latency.\n";
    std::ofstream seed(out+"/seed_fixtures.json");
    seed<<"{\"K\":"<<f.K<<",\"fixture_file\":"<<q(fixture_path)<<",\"locations_file\":"<<q(locations_path)<<",\"W\":"<<arr(f.W)<<",\"R\":"<<arr(f.R)<<",\"x\":"<<arr(f.xs[0])<<",\"selected_coordinates\":"<<arr(Vec(locations.begin(),locations.end()))<<"}\n";
    std::cout<<"PASS "<<profile<<" primary="<<primary_completed<<" all="<<w.cases<<" seconds="<<sec<<'\n';
    return 0;
  }
  catch(const std::exception&e){
    std::cerr<<"FAIL "<<e.what()<<'\n';
    if(!out.empty()){
      std::ofstream failure(out+"/failure.json");
      failure<<"{\"status\":\"FAILED\",\"message\":"<<q(e.what())<<"}\n";
    }
    return 1;
  }
}
