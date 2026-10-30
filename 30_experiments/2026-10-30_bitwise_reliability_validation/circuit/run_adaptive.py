"""Integrated actual faulted-prefix / no-oracle 1% certificate validation."""
import csv,hashlib,io,json,subprocess,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
records=[];commands=[];start=time.time()
for shape_idx,(M,N) in enumerate([(256,256),(4096,4096),(4096,16384)]):
 for fi,family in enumerate(['fullrange','positive','even']):
  seed=202610300+shape_idx*1000003+fi*100003
  for p,trials in [('0',1),('0.000092',3 if M==256 else 1)]:
   cmd=[str(HERE/'adaptive_simulator'),str(HERE/'solvers.txt'),str(M),str(N),family,str(trials),str(seed),p,'4']
   result=subprocess.run(cmd,capture_output=True,text=True,check=True,timeout=90)
   rows=list(csv.DictReader(io.StringIO(result.stdout)));assert len(rows)==trials
   records.extend(rows);commands.append(cmd)
   print(json.dumps({'finished':[M,N,family,p,trials]}),flush=True)
with (HERE/'adaptive_trials.csv').open('w') as stream:
 writer=csv.DictWriter(stream,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
groups={}
for row in records:
 key=(row['M'],row['N'],row['family'],row['p']);groups.setdefault(key,[]).append(row)
summary=[]
for (M,N,family,p),rows in groups.items():
 summary.append(dict(M=int(M),N=int(N),family=family,p=float(p),trials=len(rows),returned=sum(int(r['returned']) for r in rows),omitted_low_bits=sorted(set(int(r['omitted_low_bits']) for r in rows)),max_E2=max(float(r['E2']) for r in rows),injected_faults=sum(int(r['injected_faults']) for r in rows),DUE_tuples=sum(int(r['DUE_tuples']) for r in rows),wrong_accepted_tuples=sum(int(r['wrong_accepted_tuples']) for r in rows)))
 # Matched p0/faulted trial0 input pair must give same result when corrected.
pair_checks=0
for (M,N,family,p),rows in groups.items():
 if float(p)==0:continue
 baseline=groups[(M,N,family,'0')][0];first=rows[0]
 assert first['fixture_seed']==baseline['fixture_seed']
 if first['returned']=='1' and first['wrong_accepted_tuples']=='0':
  assert first['omitted_low_bits']==baseline['omitted_low_bits']
  assert first['E2']==baseline['E2'];pair_checks+=1
assert all(r['returned']=='0' or float(r['E2'])<=.01 for r in records)
hashes={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in ['adaptive_simulator.cpp','run_adaptive.py','simulator.cpp','solvers.txt','adaptive_trials.csv']}
result=dict(status='COMPLETED_INTEGRATED_FUNCTIONAL_PROXY',config='g4,QEC,r8,uniform23,L1,MSB-first,no retry,healthy external exact correction and 128-bit accumulation',certificate='d=max_j(x_j mod 2^h), S_i=sum_j|W_ij|. Stop iff 101^2*d^2*sum_i S_i^2 <= sum_i observed_prefix_i^2. Integer saturating comparison avoids overflow and never uses golden output.',fault_trace='Independent fixed RNG seed per candidate plane, seed XOR (0x9e3779b97f4a7c15*(h+1)); execute only reached planes. All touched tuples actual decoder. Fault sites IID per MAJ at p=9.2e-5.',preconditions='Original source/storage/copies/capture/control/external logic healthy; no-over-radius event makes processed prefix exact. Full-eight-plane radius bound also bounds adaptively stopped executions. Arbitrary faults outside radius can miscorrect, so this is not an unconditional zero-failure guarantee.',paired_nofault_faulted_checks=pair_checks,total_trials=len(records),profiles=summary,commands=commands,elapsed_seconds=time.time()-start,sha256=hashes)
(HERE/'adaptive_summary.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result['profiles'],indent=2))
