"""Generate exact integer SEC/compact TEC RTL with conservative arbitrary-word bounds.

The physical interface uses a common signed WORD_W envelope for each role. It is
deliberately wider than ragged physical tuples; synthesis never silently truncates
solver intermediates. Physical feedback is all-or-nothing.
"""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, sys
from functools import lru_cache
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent

@lru_cache(None)
def modules():
    # Reuse the NEW campaign's exact table generator; never mutate its inputs.
    reference=ROOT.parent/'2026-10-31_architecture_sec_tec_frontier'
    sys.path.insert(0,str(reference))
    spec=importlib.util.spec_from_file_location('rtl_exact_codegen',reference/'src/codegen.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

@lru_cache(None)
def build_spec(g=4,t=1,word_w=40):
    cg=modules();K=cg.design.coefficients(g,t);r=2*t
    solvers=cg.exact_solvers(tuple(map(tuple,K)),t)
    # SEC uses the same augmented-column singleton locator, including checker roles.
    if t==1:
        H=list(zip(*K))+[tuple(-int(a==j) for a in range(r)) for j in range(r)]
        solvers=[]
        for j,col in enumerate(H):
            p=next(a for a,v in enumerate(col) if v)
            solvers.append(((j,),(p,),((1,),),col[p]))
    limit=1<<(word_w-1)
    sb=[(sum(abs(v) for v in row)+1)*limit for row in K]
    numerator=max(sum(abs(adj[i][j])*sb[piv[j]] for j in range(len(sup)))
                  for sup,piv,adj,d in solvers for i in range(len(sup)))
    candidate=limit+numerator
    recheck=max((sum(abs(v) for v in row)+1)*candidate for row in K)
    int_w=max(sb+[numerator,candidate,recheck]).bit_length()+2
    return dict(g=g,t=t,r=r,roles=g+r,word_w=word_w,int_w=int_w,K=K,
                solvers=solvers,syndrome_abs_bounds=sb,numerator_abs_bound=numerator,
                candidate_abs_bound=candidate,recheck_abs_bound=recheck,
                physical_tuple='common signed WORD_W envelope; no ragged-width synthesis claim')

def literal(v,w):return ("-" if v<0 else "")+f"{w}'sd{abs(v)}"

def generate(out,g=4,t=1,word_w=40,depth=16,pipelined=True):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);s=build_spec(g,t,word_w)
    R=s['roles'];r=s['r'];IW=s['int_w'];K=s['K'];ss=s['solvers'];N=len(ss)
    cases=[]
    for z,(sup,piv,adj,d) in enumerate(ss):
        lines=[f"{z}: begin size={len(sup)}; det={literal(d,IW)};"]
        for i,c in enumerate(sup):lines.append(f"col[{i}]={c};")
        for i,a in enumerate(piv):lines.append(f"pivot[{i}]={a};")
        for i,row in enumerate(adj):
            for j,v in enumerate(row):lines.append(f"adj[{i*3+j}]={literal(v,IW)};")
        lines.append('end');cases.append('\n'.join(lines)+'\n')
    hcases=[]
    for a in range(r):
        for j in range(R):
            v=K[a][j] if j<g else -int(j-g==a)
            hcases.append(f"{a*R+j}: h={literal(v,IW)};")
    text=f'''// Generated exact integer decoder. See spec.json for proven arbitrary-word bounds.
module exact_decoder(input clk,input rst,input in_valid,output in_ready,
 input [{R*word_w-1}:0] in_tuple,input [{R*6-1}:0] in_widths,output out_valid,input out_ready,
 output reg [{R*word_w-1}:0] out_tuple,output reg [1:0] status,
 output reg unmaterializable,output reg [31:0] supports_tried);
 localparam G={g},R={R},S={r},W={word_w},IW={IW},NS={N};
 reg [2:0] state; reg [31:0] step; integer a,i,j,k,size,aa,ii;
 reg signed [IW-1:0] raw[0:R-1],syn[0:S-1],candidate[0:R-1];reg [5:0] physical_width[0:R-1];
 reg signed [IW-1:0] err[0:2],adj[0:8],det,num,acc,h;
 integer col[0:2],pivot[0:2];reg valid,zero,fit; reg [R*W-1:0] packed_candidate;
 assign in_ready=(state==0);assign out_valid=(state==4);
 function signed [IW-1:0] coeff;
 input integer row,column; reg signed [IW-1:0] h;
 begin h=0;case(row*R+column)
 {''.join(hcases)}
 endcase coeff=h;end endfunction
 always @* begin
 size=0;det=1;for(i=0;i<3;i=i+1)begin col[i]=0;pivot[i]=0;err[i]=0;end
 for(i=0;i<9;i=i+1)adj[i]=0;
 case(step)
 {''.join(cases)}
 endcase
 valid=(size!=0);for(i=0;i<3;i=i+1)if(i<size)begin
 num=0;for(j=0;j<3;j=j+1)if(j<size)num=num+adj[i*3+j]*syn[pivot[j]];
 if(det==0)begin valid=0;err[i]=0;end else begin
 err[i]=num/det;if(num%det!=0 || err[i]==0)valid=0;end end
 for(a=0;a<S;a=a+1)begin acc=0;for(i=0;i<3;i=i+1)if(i<size)acc=acc+coeff(a,col[i])*err[i];if(acc!=syn[a])valid=0;end
 for(i=0;i<R;i=i+1)candidate[i]=raw[i];
 for(j=0;j<3;j=j+1)if(j<size)candidate[col[j]]=raw[col[j]]-err[j];
 fit=1;packed_candidate=0;for(i=0;i<R;i=i+1)begin
 if(physical_width[i]<1 || physical_width[i]>W || candidate[i] < -({IW}'sd1 << (physical_width[i]-1)) || candidate[i] >= ({IW}'sd1 << (physical_width[i]-1)))fit=0;
 packed_candidate[i*W+:W]=candidate[i];end
 // Validate every row again on the full candidate, including changed check fields.
 for(a=0;a<S;a=a+1)begin acc=0;for(i=0;i<R;i=i+1)acc=acc+coeff(a,i)*candidate[i];if(acc!=0)valid=0;end
 end
 always @(posedge clk)begin
 if(rst)begin state<=0;out_tuple<=0;status<=0;unmaterializable<=0;supports_tried<=0;step<=0;for(aa=0;aa<S;aa=aa+1)syn[aa]<=0;end
 else case(state)
 0:if(in_valid)begin for(ii=0;ii<R;ii=ii+1)begin raw[ii]<=$signed(in_tuple[ii*W+:W]);physical_width[ii]<=in_widths[ii*6+:6];end out_tuple<=in_tuple;supports_tried<=0;unmaterializable<=0;state<=1;end
 1:begin for(aa=0;aa<S;aa=aa+1)begin syn[aa]=0;for(ii=0;ii<R;ii=ii+1)syn[aa]=syn[aa]+coeff(aa,ii)*raw[ii];end state<=2;end
 2:begin zero=1;for(aa=0;aa<S;aa=aa+1)if(syn[aa]!=0)zero=0;
 if(zero)begin status<=0;state<=4;end else begin step<=0;state<=3;end end
 3:begin supports_tried<=supports_tried+1;if(valid)begin status<=1;unmaterializable<=!fit;if(fit)out_tuple<=packed_candidate;state<=4;end
 else if(step==NS-1)begin status<=2;state<=4;end else step<=step+1;end
 4:if(out_ready)state<=0;
 endcase end
endmodule

// Finite outstanding request/response ring and atomic readiness. The pipelined
// normal checker accepts one classification/cycle; alarm work is shared. Shared
// style sends every tuple through the same exact decoder. Output remains ordered.
module service_top(input clk,input rst,input in_valid,output in_ready,
 input [{R*word_w-1}:0] in_tuple,input [{R*6-1}:0] in_widths,output out_valid,input out_ready,input feedback_ack,
 output [{R*word_w-1}:0] out_tuple,output [1:0] status,
 output unmaterializable,output [31:0] supports_tried);
 localparam D={depth},W={word_w},R={R},S={r},IW={IW},PIPE={int(pipelined)};
 reg [R*W-1:0] tuples[0:D-1],answers[0:D-1];reg [R*6-1:0] widths[0:D-1];reg pending[0:D-1],done[0:D-1];
 reg [1:0] states[0:D-1];reg unm[0:D-1];reg [31:0] steps[0:D-1];
 integer head,tail,count,scan,active,ii,aa,offset;reg busy,allzero;
 reg signed [IW-1:0] sum;wire dec_ready,dec_valid;wire [R*W-1:0] dec_tuple;
 wire [1:0] dec_status;wire dec_unm;wire [31:0] dec_steps;
 wire commit_ready=out_valid&&out_ready&&((states[head]!=1)||unm[head]||feedback_ack);
 reg send;integer chosen;
 function signed [IW-1:0] coeff;input integer row,column;reg signed [IW-1:0] h;
 begin h=0;case(row*R+column)
 {''.join(hcases)}
 endcase coeff=h;end endfunction
 assign in_ready=(count<D);assign out_valid=(count>0)&&done[head];
 assign out_tuple=answers[head];assign status=states[head];assign unmaterializable=unm[head];assign supports_tried=steps[head];
 always @*begin chosen=-1;for(offset=0;offset<D;offset=offset+1)begin
 scan=(head+offset)%D;if(chosen<0&&pending[scan])chosen=scan;end
 send=(!busy)&&(chosen>=0);end
 exact_decoder decoder(clk,rst,send,dec_ready,tuples[chosen<0?0:chosen],widths[chosen<0?0:chosen],dec_valid,1'b1,dec_tuple,dec_status,dec_unm,dec_steps);
 always @(posedge clk)begin
 if(rst)begin head<=0;tail<=0;count<=0;busy<=0;active<=0;for(ii=0;ii<D;ii=ii+1)begin pending[ii]<=0;done[ii]<=0;answers[ii]<=0;states[ii]<=0;unm[ii]<=0;steps[ii]<=0;end end
 else begin
 case({{in_valid&&in_ready,commit_ready}})2'b10:count<=count+1;2'b01:count<=count-1;endcase
 if(commit_ready)begin done[head]<=0;head<=(head+1)%D;end
 if(in_valid&&in_ready)begin tuples[tail]<=in_tuple;widths[tail]<=in_widths;answers[tail]<=in_tuple;states[tail]<=0;unm[tail]<=0;steps[tail]<=0;allzero=1;
 for(aa=0;aa<S;aa=aa+1)begin sum=0;for(ii=0;ii<R;ii=ii+1)sum=sum+coeff(aa,ii)*$signed(in_tuple[ii*W+:W]);if(sum!=0)allzero=0;end
 if(PIPE&&allzero)begin done[tail]<=1;pending[tail]<=0;end else begin pending[tail]<=1;done[tail]<=0;end tail<=(tail+1)%D;end
 if(send&&dec_ready)begin busy<=1;active<=chosen;pending[chosen]<=0;end
 if(dec_valid)begin busy<=0;answers[active]<=dec_tuple;states[active]<=dec_status;unm[active]<=dec_unm;steps[active]<=dec_steps;done[active]<=1;end
 end end
endmodule
'''
    (out/'service.sv').write_text(text)
    serial={k:v for k,v in s.items() if k!='solvers'}
    serial.update(matrix_sha256=modules().digest(s['K']),generator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    serial.update(style='pipelined_normal_shared_alarm' if pipelined else 'time_shared',queue_entries=depth,
                  support_count=N,source_sha256=hashlib.sha256(text.encode()).hexdigest(),
                  normal_pipeline_latency_cycles=1 if pipelined else 4,
                  normal_pipeline_II_cycles=1 if pipelined else 4,
                  decoder_alarm_cycles='4 + number of supports tried, plus ring arbitration; measured in validation',
                  arbitrary_received_words=True,slack='UNAVAILABLE_NO_PDK',silicon_area_um2='UNAVAILABLE_NO_PDK')
    serial['physical_word_fit']='per-request/per-role6-bit widths retained through input/response readiness ring; common bus never relaxes node bounds'
    serial['atomic_feedback_protocol']='CORRECTED representable head retained until out_ready AND feedback_ack; no parent consumes before whole writeback acknowledgment'
    (out/'spec.json').write_text(json.dumps(serial,indent=2)+'\n');return serial

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--g',type=int,default=4);p.add_argument('--t',type=int,default=1);p.add_argument('--word-width',type=int,default=40);p.add_argument('--depth',type=int,default=16);p.add_argument('--shared',action='store_true');a=p.parse_args();print(json.dumps(generate(a.out,a.g,a.t,a.word_width,a.depth,not a.shared),indent=2))
