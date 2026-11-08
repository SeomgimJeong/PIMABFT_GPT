"""Ensure continuation cannot duplicate successful or still-running cases."""
import copy
import unittest
from resume import GRID, selected_cases


class Selection(unittest.TestCase):
    def records(self):
        return [dict(L=L,mode=m,job_id='{}_{}'.format(L,m),execution_status='PASS' if m.startswith('M') else 'FAILED',
            receipt_status='PASS' if m.startswith('M') else None,returncode=0 if m.startswith('M') else -15,
            live_identity=False) for L,m in sorted(GRID)]

    def test_only_interrupted_checks_are_restarted(self):
        complete,pending=selected_cases(self.records())
        self.assertEqual(len(complete),4)
        self.assertEqual({(r['L'],r['mode']) for r in pending},
            {(L,m) for L in (1,2) for m in ('CHECK_ONLY_HEALTHY','P0_FULL')})

    def test_live_previous_job_is_never_duplicated(self):
        records=self.records()
        r=next(r for r in records if r['receipt_status'] is None)
        r.update(execution_status='RUNNING',live_identity=True)
        with self.assertRaisesRegex(RuntimeError,'still running'):
            selected_cases(records)

    def test_pass_receipt_requires_successful_execution(self):
        records=self.records()
        r=next(r for r in records if r['receipt_status']=='PASS')
        r['returncode']=-15
        with self.assertRaisesRegex(RuntimeError,'PASS receipt'):
            selected_cases(records)

    def test_duplicate_or_incomplete_grid_is_rejected(self):
        records=self.records()
        for invalid in [records[:-1],records+[copy.deepcopy(records[0])]]:
            with self.assertRaisesRegex(RuntimeError,'missing/duplicate'):
                selected_cases(invalid)


if __name__=='__main__':
    unittest.main()
