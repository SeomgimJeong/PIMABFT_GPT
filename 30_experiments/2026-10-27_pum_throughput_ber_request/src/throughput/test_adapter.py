"""Independent bit/word/protection/replay correctness gates."""
import itertools
import json
from pathlib import Path
import random
import unittest
from .c2m import C2MRows,DUE,ExtendedHamming,Faults,RawRows,add,dot_rows,pack_values,unpack_values


class CodecTests(unittest.TestCase):
    def test_all_small_codewords_and_all_fault_pairs(self):
        c=ExtendedHamming(4)
        for payload in range(16):
            word=c.encode(payload)
            self.assertEqual(c.payload(word),payload)
            self.assertEqual(c.syndrome(c.invert(word)),(0,0))
            self.assertEqual(c.payload(c.invert(word)),payload^15)
            for j in range(c.n):
                self.assertNotEqual(c.syndrome(word^(1<<j)),(0,0))
                for k in range(j):
                    self.assertNotEqual(c.syndrome(word^(1<<j)^(1<<k)),(0,0))

    def test_real_128bit_code_and_wrong_blind_not(self):
        c=ExtendedHamming(128)
        self.assertEqual((c.r,c.n),(8,137))
        for payload in (0,1,(1<<127),(1<<128)-1,0x123456789abcdef):
            word=c.encode(payload)
            self.assertEqual(c.syndrome(word),(0,0))
            for j in range(c.n):self.assertNotEqual(c.syndrome(word^(1<<j)),(0,0))
        self.assertNotEqual(c.syndrome(c.encode(0)^c.mask),(0,0))

    def test_maj_encoded_parity_chain(self):
        c=ExtendedHamming(4)
        for a,b,d in itertools.product(range(16),repeat=3):
            rows=C2MRows(c,h=1,max_retries=0)
            got=rows.majority(*map(c.encode,(a,b,d)))
            self.assertEqual(c.payload(got),(a&b)|(a&d)|(b&d))
            self.assertEqual(c.syndrome(got),(0,0))
            self.assertEqual(rows.raw.counts['MAJ'],9)
            self.assertEqual(rows.counts['ECC_checks'],3)
            self.assertEqual(rows.counts['ECC_encodes'],4)

    def test_actual_truth_table_escapes_retained(self):
        c=ExtendedHamming(4)
        bit=c.positions[0]
        # An unlikely-in-the-paper 000 AND sense error is permitted under
        # the requested common IID stress model and can escape FR.
        rows=C2MRows(c,Faults(positions=[bit]),max_retries=0,keep_trace=True)
        got=rows.pair(c.encode(0),c.encode(0),('and',))['and']
        self.assertEqual(c.payload(got),1)
        self.assertEqual(rows.counts['detections'],0)
        self.assertEqual(rows.faults.F,1)
        self.assertTrue(all(r['after'][0]==r['after'][1]==r['after'][2] for r in rows.raw.trace))

    def test_detect_replay_exactly_once(self):
        c=ExtendedHamming(4)
        rows=C2MRows(c,Faults(positions=[c.positions[0]]),max_retries=3,keep_trace=True)
        a,b=c.encode(0),c.encode(1)
        got=rows.pair(a,b)
        self.assertEqual(c.payload(got['and']),0)
        self.assertEqual(c.payload(got['or']),1)
        self.assertEqual(rows.counts['retries'],1)
        self.assertEqual(rows.counts['macro_commits'],1)
        self.assertEqual(rows.records[0]['inputs'],rows.records[1]['inputs'])
        self.assertEqual(rows.records[0]['detected'],True)
        self.assertEqual(rows.records[1]['detected'],False)

    def test_faults_in_IR_FR_parity_and_budget(self):
        c=ExtendedHamming(4)
        for region in range(3):
            for bit in range(c.n):
                rows=C2MRows(c,Faults(positions=[region*c.n+bit]),max_retries=0)
                try:
                    result=rows.pair(c.encode(0),c.encode(1))
                    for word in result.values():self.assertEqual(c.syndrome(word),(0,0))
                except DUE:pass
                self.assertEqual(rows.faults.F,1)


class ArithmeticTests(unittest.TestCase):
    def test_extremes_carries_and_full_signed_product(self):
        for values,x,width in (([[-128,127,0,1]],[ -128],8),
                               ([[-128,127],[-1,1],[127,-128]],[127,-128,-1],8),
                               ([[-32768,32767],[-1,1]],[ -128,127],16)):
            expected=[sum(row[i]*v for row,v in zip(values,x)) for i in range(len(values[0]))]
            for protected in (False,True):
                rows=C2MRows(max_retries=0) if protected else RawRows(len(values[0]))
                got,accwidth=dot_rows(rows,values,x,width)
                self.assertEqual(got,expected)
                if not protected:
                    terms=len(x)
                    self.assertEqual(rows.counts['MAJ'],terms*(8*width+24*accwidth))
                    self.assertEqual(rows.counts['NOT'],terms*17*accwidth)
                    self.assertEqual(rows.counts['COPY'],terms*(24*width+64*accwidth))


class TimingTests(unittest.TestCase):
    def test_paper_informed_boolean_alias_changes_actual_fault_process(self):
        from .experiment import c2m_trial
        spec=dict(M=1,G=1,K=1,m=1,p=1.,h=1,max_retries=0,paper_informed=True)
        observed=c2m_trial(spec)
        self.assertLess(observed['F'],observed['N'])
        common=c2m_trial(dict(spec,paper_informed=False))
        self.assertEqual(common['F'],common['N'])

    def test_actual_template_opportunities_and_finite_resources(self):
        from pum.experiment import build_template
        from .experiment import timing_for_template
        spec=dict(M=16,G=4,K=16,m=4,t=4,scheme='MP',arm='MP',uniform_source_width=True,
                  banks=4,service_fraction=.1,buffer_groups=2)
        template=build_template(spec)
        timed=timing_for_template(template,spec)
        self.assertEqual(timed['N'],template['N'])
        self.assertLessEqual(timed['buffer_occupancy_peak'],2)
        events=timed['timeline']
        for event in events:
            self.assertLessEqual(event['begin_cycle'],event['end_cycle'])
            for dep in event['dependency_ids']:
                self.assertLessEqual(events[dep]['end_cycle'],event['begin_cycle'])
        transfers=sorted((e['begin_cycle'],e['end_cycle']) for e in events if e['resource'] in ('source_load','gather','commit') and e['end_cycle']>e['begin_cycle'])
        self.assertTrue(all(a[1]<=b[0] for a,b in zip(transfers,transfers[1:])))
        ideal=timing_for_template(template,dict(spec,service_fraction=0))
        slower=timing_for_template(template,dict(spec,service_fraction=1))
        self.assertLessEqual(ideal['latency_proxy_seconds'],timed['latency_proxy_seconds'])
        self.assertLessEqual(timed['latency_proxy_seconds'],slower['latency_proxy_seconds'])

    def test_c2m_macro_cost_matches_executable_healthy_trace(self):
        from pum.experiment import build_template
        from .experiment import c2m_trial,timing_for_template
        spec=dict(M=4,G=4,K=2,m=2,arm='MC',h=2,scheme='M0',banks=1)
        template=build_template(spec)
        timed=timing_for_template(template,spec)
        trial=c2m_trial(spec,p=0)
        self.assertEqual(trial['status'],'EXACT')
        self.assertEqual(trial['N'],timed['N'])
        for key in ('MAJ','NOT','COPY','AP','AAP','ECC_checks','ECC_encodes','parity_write_bits'):
            self.assertEqual(trial['counts'][key],timed['counts'][key],key)


def write_proof(folder):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    c=ExtendedHamming(4)
    records=[]
    for a,b in itertools.product(range(2),repeat=2):
        for region in ('IR_and','IR_or','FR'):
            for col in ('payload','parity'):
                bit=c.positions[0] if col=='payload' else 1
                at={'IR_and':0,'IR_or':c.n,'FR':2*c.n}[region]+bit
                rows=C2MRows(c,Faults(positions=[at]),max_retries=0,keep_trace=True)
                status='PASS';result={}
                try:result=rows.pair(c.encode(a),c.encode(b))
                except DUE:status='DUE'
                records.append(dict(a=a,b=b,site=region,column=col,status=status,
                    and_value=c.payload(result['and']) if result else None,
                    or_value=c.payload(result['or']) if result else None,
                    wrong_accepted=bool(result and (c.payload(result['and'])!=(a&b) or c.payload(result['or'])!=(a|b))),
                    N=rows.faults.N,F=rows.faults.F,trace=rows.raw.trace,records=rows.records))
    (folder/'c2m_fault_truth_table.json').write_text(json.dumps(records,indent=2)+'\n')
    (folder/'codec_contract.json').write_text(json.dumps(dict(code='extended_Hamming',payload_bits=128,
        hamming_parity_bits=8,overall_parity_bits=1,physical_codeword_bits=137,
        bank_codec='PROTECTED_MODEL',parity_lifecycle='Actual nonlinear observed payload reencoded after FR checks',
        primary='common IID all active MAJ sensing columns',optimized_C2M='NOT_IMPLEMENTED',
        limits='Conservative generic adapter; not optimal paper RCA+ECC cost'),indent=2)+'\n')
    return len(records)


if __name__=='__main__':unittest.main()
