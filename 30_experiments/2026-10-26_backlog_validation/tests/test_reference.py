import csv
import itertools
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import reference as r
import protocol_gates as p
import validate
import authority
import ledgers
import json


class CodeTests(unittest.TestCase):
    def test_numeric_recheck_can_misrepair_clean_storage(self):
        unsafe=authority.episode(16,"H","U",0,2,-1)
        self.assertEqual(unsafe["writes"],1)
        self.assertTrue(unsafe["storage_damaged"])
        for method in ("PE","DA"):
            protected=authority.episode(16,"H",method,0,2,-1)
            self.assertEqual(protected["writes"],0)
            self.assertFalse(protected["storage_damaged"])

    def test_geometry_counts_physical_masks_and_unaligned_padding(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(ledgers.geometry(Path(tmp)),56)
            with (Path(tmp)/"access_geometry.csv").open() as stream:
                records=list(csv.DictReader(stream))
            for row in records:
                masks=json.loads(row["R_masks"])
                self.assertEqual(sum(int(mask).bit_count() for mask in masks.values()),int(row["R_logical_bytes"]))
                self.assertEqual(int(row["R_cover_bytes"]),int(row["R_cover_units"])*int(row["unit_bytes"]))
            self.assertTrue(any(int(row["prefix_tail_padding"]) for row in records))

    def test_selected_endpoints(self):
        expected={(29,"P"):(13,17,22),(29,"M"):(13,16,21),(29,"C"):(16,16,17),
                  (32,"P"):(13,18,22),(32,"M"):(13,17,21),(32,"C"):(17,17,17)}
        for (g,code),want in expected.items():
            h=r.columns(code,g)
            got=[]
            for a in range(3):
                low=sum(min(-128*c[a],127*c[a]) for c in h[:g])
                high=sum(max(-128*c[a],127*c[a]) for c in h[:g])
                b=1
                while low<-(1<<(b-1)) or high>=1<<(b-1):
                    b+=1
                got.append(b)
            self.assertEqual(tuple(got),want)

    def test_all_selected_augmented_triples(self):
        for code in ("P","M","C"):
            for g in (8,29,32):
                self.assertTrue(all(r.determinant(*t) for t in itertools.combinations(r.columns(code,g),3)))

    def test_nonunit_conic_pivot_and_checks(self):
        h=r.columns("C",29)
        for j in range(len(h)):
            for delta in (-(1<<63),-7,1,6):
                w=[0]*len(h)
                w[j]=delta
                status,pub=r.decode(h,w)
                self.assertEqual(status,"CORRECTED")
                self.assertFalse(any(pub))

    def test_pure_erasure_rejects_outside_pair(self):
        h=r.columns("M",8)
        w=[0]*11
        w[1]=w[3]=1
        self.assertEqual(r.syndrome(h,w),(2,-4,18))
        self.assertEqual(r.decode(h,w,10)[0],"DUE")

    def test_two_unknown_errors_rejected(self):
        for code in ("P","M","C"):
            h=r.columns(code,8)
            for j,k in itertools.combinations(range(11),2):
                w=[0]*11
                w[j]=1
                w[k]=-1
                self.assertEqual(r.decode(h,w)[0],"DUE")

    def test_persistent_stuck_bit_after_zero_updates(self):
        self.assertEqual(r.fault_dot([0,0],[0,0],3),1)
        self.assertEqual(r.fault_dot([0,0],[0,0],5),-(1<<63))
        self.assertEqual(r.fault_dot([1],[1],2),0)

    def test_tail_retains_parent_locators(self):
        for code in ("P","M","C"):
            self.assertEqual(r.columns(code,7,29)[:7],r.columns(code,29)[:7])

    def test_retirement_and_spare_preserve_tuple(self):
        for code in ("P","M","C"):
            for policy in ("SAME","CHECK0","CHECK1","CHECK2","SPARE"):
                for owner in (0,28,32,39):
                    state,received,published,products=r.physical_case(code,"Pool32","X",owner,5,policy)
                    self.assertIn(state,("PASS","CORRECTED"))
                    self.assertEqual(len(published),74)
                    self.assertLessEqual(products,296)


class ByteTests(unittest.TestCase):
    def test_every_field_inverse(self):
        for a in range(1,256):
            self.assertEqual(r.MUL[a][r.inverse(a)],1)

    def test_common_word_cannot_mix_two_byte_locations(self):
        h=r.field_columns(8)
        clean=r.field_encode(h,[bytes(4)]*8)
        bad=[bytearray(w) for w in clean]
        bad[0][0]=1
        bad[1][1]=2
        self.assertEqual(r.field_decode(h,bad)[0],"DUE")

    def test_field_reconstructs_nan_looking_bytes(self):
        h=r.field_columns(8)
        data=[bytes.fromhex("0000a03f")]+[bytes(4)]*7
        clean=r.field_encode(h,data)
        bad=[bytearray(w) for w in clean]
        bad[0][3]^=0x40
        self.assertEqual(r.field_decode(h,bad)[1],clean)

    def test_given_erasure_must_not_project_correct(self):
        h=r.field_columns(8)
        bad=[bytearray(4) for _ in h]
        bad[0][0]=1
        bad[1][1]=2
        self.assertEqual(r.field_decode(h,bad,10)[0],"DUE")

    def test_raw_fixed_direction_not_xor_on_read(self):
        original=bytearray([0x80,0x01,0xff])
        ref=r.raw_fingerprint(original)
        for bit in range(24):
            for direction in (0,1):
                got=bytearray(original)
                mask=1<<(bit%8)
                got[bit//8]=(got[bit//8]|mask) if direction else (got[bit//8]&~mask)
                first=got[:]
                label,restored=r.raw_repair_capture(got,ref)
                self.assertEqual(got,first)
                self.assertEqual(restored,original)
                self.assertEqual(label,bit+1 if got!=original else 0)

    def test_boolean_destructive_carry(self):
        for a,b,c in itertools.product((0,1),repeat=3):
            machine=p.DestructiveRows()
            s,k=machine.full_adder(*[machine.put(v) for v in (a,b,c)])
            self.assertEqual(machine.rows[s]+2*machine.rows[k],a+b+c)

    def test_literal_pum_nodes_and_full_source_sign(self):
        for bits,maj,nots in ((8,376,234),(16,632,378),(24,888,522)):
            machine=p.DestructiveRows()
            self.assertEqual(machine.dot([-(1<<(bits-1))]*2,[-8,-8],bits),1<<(bits+3))
            self.assertEqual(sum(op[0]=="MAJ_DESTRUCTIVE" for op in machine.operations),maj)
            self.assertEqual(sum(op[0]=="NOT" for op in machine.operations),nots)

    def test_validator_rejects_changed_observation(self):
        state,received,published,products=r.physical_case("P","R29","D",0,0,"SEC")
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            fields=["code","layout","fixture","bad_owner","mode","policy","status","received","published","products",
                    "wrong_publication","DUE","storage_writes","retired_results_consumed","data_correct","augmented_correct","given_diagnosis"]
            received[0]+=1
            row=dict(zip(fields,["P","R29","D","0","0","SEC",state,";".join(map(str,received)),
                                ";".join(map(str,published)),str(products),"0","0","0","0","1","1","NONE"]))
            with (folder/"persistent_lane_results.csv").open("w") as f:
                w=csv.DictWriter(f,fieldnames=fields)
                w.writeheader()
                w.writerow(row)
            with self.assertRaises(AssertionError):
                validate.check_operations(folder,False)


if __name__=="__main__":
    unittest.main()
