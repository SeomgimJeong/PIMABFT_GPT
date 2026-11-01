"""Actual Icarus vs C++ ring-controller dependency traces; no MC/resampling."""
import json, subprocess, tempfile
from pathlib import Path
from rtl.generate import generate

def check(build):
    cases=0
    with tempfile.TemporaryDirectory(prefix='rtl_ring_equivalence_') as temporary:
        for pipelined in (False,True):
            for barrier in (False,True):
                for depth in (1,3):
                    directory=Path(temporary)/f'{pipelined}_{barrier}_{depth}';directory.mkdir()
                    n=15;nodes=[];kinds=[]
                    for i in range(n):
                        kind=i%4;kinds.append(kind);alarm=0 if kind==0 else 5 if kind==1 else 10
                        feedback=2 if kind in (1,2) else 0
                        nodes.append(dict(parent=(i+1)//2-1 if i else -1,level=3-(i+1).bit_length()+1,
                          work=[1+i%3,1,1,alarm,feedback,1 if feedback else 0]))
                    resources=[dict(lanes=2,capacity=3,II=1,latency=1),dict(lanes=2,capacity=3,II=1,latency=1),
                      dict(lanes=1,capacity=depth,II=1,latency=1),dict(lanes=1,capacity=depth,II=1,latency=1),
                      dict(lanes=1,capacity=2,II=1,latency=1),dict(lanes=2,capacity=2,II=1,latency=1)]
                    lines=[f'{n} {int(barrier)} 1 {int(pipelined)} 0']
                    lines.extend(f"{r['lanes']} {r['capacity']} {r['II']} {r['latency']}" for r in resources)
                    lines.extend(f"{x['parent']} {x['level']} "+' '.join(map(str,x['work'])) for x in nodes)
                    cp=subprocess.run([build['binary']],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
                    trace=json.loads(cp.stdout)['digital_trace'];order=sorted(trace,key=lambda x:(x['capture_ready'],x['node']))
                    assert sorted(trace,key=lambda x:x['admitted'])==sorted(trace,key=lambda x:x['committed'])
                    from timing.replay import literal_ring
                    assert json.loads(cp.stdout)['cycles']==literal_ring(nodes,resources,pipelined,barrier)
                    generate(directory,g=4,t=1,word_w=8,depth=depth,pipelined=pipelined)
                    assignments=[]
                    for i,row in enumerate(order):
                        kind=kinds[row['node']];raw=[0]*6
                        if kind==1:raw[0]=1
                        elif kind==2:raw[-1]=1
                        elif kind==3:raw[0]=raw[1]=1
                        word=sum((v&255)<<(j*8) for j,v in enumerate(raw));state=0 if kind==0 else 2 if kind==3 else 1
                        assignments.append(f'arrival[{i}]={row["capture_ready"]};admit[{i}]={row["admitted"]};eligible[{i}]={row["eligible"]};commit[{i}]={row["committed"]};vec[{i}]=48\'h{word:x};expected_state[{i}]={state};')
                    tb=f'''module tbmatch;
 reg clk=0;always #5 clk=~clk;reg rst=1,iv=0,ack=0;wire ir,ov;reg[47:0]it;wire[47:0]ot;wire[1:0]state;wire unm;wire[31:0]steps;
 integer arrival[0:{n-1}],admit[0:{n-1}],eligible[0:{n-1}],commit[0:{n-1}],expected_state[0:{n-1}];reg[47:0]vec[0:{n-1}];integer sent=0,got=0,cycle=0,seen=-1,wanted;
 service_top dut(clk,rst,iv,ir,it,36'h208208208,ov,1'b1,ack,ot,state,unm,steps);
 initial begin {''.join(assignments)} repeat(3)@(negedge clk);rst=0;end
 always @(negedge clk)if(!rst)begin iv=(sent<{n})&&(cycle+1>=arrival[sent]);if(sent<{n})it=vec[sent];ack=(got<{n})&&(cycle+1>=commit[got]);end
 always @(posedge clk)if(!rst)begin cycle=cycle+1;
 if(iv&&ir)begin if(cycle!=admit[sent])$fatal(1,"admission mismatch item%0d actual%0d expected%0d",sent,cycle,admit[sent]);sent=sent+1;end
 if(ov)begin wanted=eligible[got];if(got>0&&wanted<commit[got-1]+1)wanted=commit[got-1]+1;if(seen!=got)begin if(cycle!=wanted)$fatal(1,"response eligibility mismatch item%0d actual%0d expected%0d",got,cycle,wanted);seen=got;end
 if(state!=expected_state[got]||unm)$fatal(1,"state mismatch");
 if(state!=1||ack)begin if(cycle!=commit[got])$fatal(1,"commit mismatch item%0d actual%0d expected%0d",got,cycle,commit[got]);got=got+1;if(got=={n})begin $display("MATCHPASS");$finish;end end end
 if(cycle>100000)$fatal(1,"match deadlock");end
 endmodule
'''
                    (directory/'tbmatch.sv').write_text(tb)
                    cp=subprocess.run(['iverilog','-g2012','-s','tbmatch','-o','sim','service.sv','tbmatch.sv'],cwd=directory,text=True,capture_output=True,check=True)
                    cp=subprocess.run(['vvp','sim'],cwd=directory,text=True,capture_output=True,timeout=30)
                    if cp.returncode or 'MATCHPASS' not in cp.stdout:raise AssertionError((pipelined,barrier,depth,cp.stdout,cp.stderr,trace))
                    cases+=1
    return dict(status='PASS_WHOLE_RTL_RING_EQUIVALENCE',cases=cases,nodes_per_case=15,
      compared='every admission, output eligibility, ordered atomic commit clock, finite full-ring semantics, feedback ACK, shared-alarm contention',
      baseline='C++ full DAG also equals independent literal cycle-step reference',external_PUM_capture_feedback='declared MODEL services; no native timing')
