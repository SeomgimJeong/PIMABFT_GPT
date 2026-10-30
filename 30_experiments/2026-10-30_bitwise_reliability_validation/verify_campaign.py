"""Independent cross-check that simulated traces match the analytical model."""
from pathlib import Path
import csv,json,math,sys,hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'sweep'))
import sweep
rows=list(csv.DictReader((ROOT/'circuit/trials.csv').open()))
counts={'records':len(rows),'returned':0,'exact':0,'DUE':0,'gate_faults':0,'checked_model_trace_counts':0}
for row in rows:
    M,N,g=map(int,(row['M'],row['N'],row['g']))
    layout='uniform_max_width' if 'UNIFORM' in row['schedule'] else 'role_width'
    schedule=row['schedule']
    if schedule.startswith('MIX'):
        k=int(schedule[3]);model=sweep.bit_schedule(M,N,g,k,layout=layout)
    else:
        t=3 if schedule.startswith('TEC') else 4
        model=sweep.evaluate(M,N,g,t,1,layout=layout)
    assert int(row['MAJ_sites'])==model['MAJ'],row
    assert int(row['tuples'])==model['external_calls'],row
    assert int(row['injected_faults'])==int(row['data_faults'])+int(row['checksum_faults'])
    assert int(row['touched_tuples'])==int(row['corrected_tuples'])+int(row['DUE_tuples']),row
    assert int(row['checksum_only_restored'])<=int(row['checksum_only_wrong'])
    assert (int(row['returned'])==0)==(int(row['DUE_tuples'])>0)
    if int(row['returned']):
        assert math.isfinite(float(row['E2']))
        assert bool(int(row['exact_return']))==(float(row['Einf'])==0)
    else:
        assert math.isnan(float(row['E2'])) and math.isnan(float(row['Einf']))
    counts['returned']+=int(row['returned']);counts['exact']+=int(row['exact_return'])
    counts['DUE']+=not int(row['returned']);counts['gate_faults']+=int(row['injected_faults'])
    counts['checked_model_trace_counts']+=1
assert counts['records']==1136 and counts['DUE']==1 and counts['exact']==1135
summary=json.loads((ROOT/'circuit/summary.json').read_text())
assert sum(r['trials']for r in summary['profiles'])==len(rows)
assert sum(r['injected_faults']for r in summary['profiles'])==counts['gate_faults']
checks=json.loads((ROOT/'circuit/selftest.json').read_text())
assert checks['supported_error_cases']==13308 and checks['out_of_radius_aliases_confirmed']==6
adaptive=list(csv.DictReader((ROOT/'circuit/adaptive_trials.csv').open()))
for row in adaptive:
    assert int(row['g'])==4
    M,N,planes=map(int,(row['M'],row['N'],row['reached_planes']))
    model=sweep.evaluate(M,N,4,4,1,p=float(row['p']),protected_planes=planes,layout='uniform_max_width')
    assert int(row['MAJ_sites'])==model['MAJ']
    assert int(row['omitted_low_bits'])==8-planes
    assert int(row['returned']) and float(row['E2'])<=.01
assert len(adaptive)==24
counts['adaptive_trace_checks']=len(adaptive)
out={'status' :'PASS','counts':counts,'note':'Fixed completed receipt audit, not a new fault trial; model trace/actual simulator equality checked for every record.','source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
(ROOT/'cross_validation.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
