#!/usr/bin/env python3
"""Replay every saved case with an independent Python reference."""
import argparse
import csv
import json
from collections import Counter
from itertools import combinations
from pathlib import Path
import time
import reference as ref


def rows(folder,name):
    with (folder/name).open(newline="") as stream:
        yield from csv.DictReader(stream)


def values(text):
    return list(map(int,text.split(";"))) if text else []


def word_hex(words):
    return b"".join(words).hex()


def check_operations(folder,routing):
    count = 0
    for row in rows(folder,"operation_results.csv" if routing else "persistent_lane_results.csv"):
        status,received,published,products = ref.physical_case(row["code"],row["layout"],row["fixture"],
            int(row["bad_owner"]),int(row["mode"]),row["policy"])
        assert row["status"] == status
        assert values(row["received"]) == received and values(row["published"]) == published
        assert int(row["products"]) == products
        assert row["wrong_publication"] == row["DUE"] == row["storage_writes"] == row["retired_results_consumed"] == "0"
        assert row["data_correct"] == row["augmented_correct"] == "1"
        assert row["given_diagnosis"] == ("GIVEN_MODEL_INPUT" if routing else "NONE")
        count += 1
    assert count == (25317 if routing else 5805)
    return count


def check_gate(folder,routing):
    checked = 0
    for row in rows(folder,"profile_columns.csv"):
        h = ref.columns(row["code"],int(row["G"]))
        assert tuple(int(row["h"+str(a)]) for a in range(3)) == h[int(row["coordinate"])]
    for row in rows(folder,"rank_and_endpoint_receipts.csv"):
        g,a = int(row["G"]),int(row["row"])
        h = ref.columns(row["code"],g)
        assert all(ref.determinant(*triple) for triple in combinations(h,3))
        low = sum(min(-128*c[a],127*c[a]) for c in h[:g])
        high = sum(max(-128*c[a],127*c[a]) for c in h[:g])
        b = 1
        while low < -(1 << (b-1)) or high >= 1 << (b-1):
            b += 1
        assert (int(row["minimum"]),int(row["maximum"]),int(row["signed_bits"])) == (low,high,b)
        assert int(row["physical_byte_bits"]) == 8*((b+7)//8)
        assert int(row["triples"]) == len(h)*(len(h)-1)*(len(h)-2)//6
    for row in rows(folder,"role_tail_and_erasure_tests.csv" if routing else "given_erasure_policy_results.csv"):
        g,f,e = int(row["G"]),int(row["erasure"]),int(row["offset"])
        h = ref.columns(row["code"],g)
        outside = [j for j in range(len(h)) if j != f]
        assert row["violations"] == "0"
        assert int(row["clean_tests"]) == 1
        assert int(row["single_rejections"]) == 2*len(outside)
        assert int(row["pair_rejections"]) == 4*len(outside)*(len(outside)-1)//2
        # Independent arbitrary-precision enumeration, without constructing the
        # engine's received vector or invoking its decoder/known fault labels.
        pivot = next(a for a in range(3) if h[f][a])
        def must_reject(error):
            s = tuple(e*h[f][a]+error[a] for a in range(3))
            q,r = divmod(s[pivot],h[f][pivot])
            assert r or tuple(q*v for v in h[f]) != s
        for j in outside:
            for a in (-1,1):
                must_reject(tuple(a*v for v in h[j]))
        for j,k in combinations(outside,2):
            for a in (-1,1):
                for b in (-1,1):
                    must_reject(tuple(a*h[j][t]+b*h[k][t] for t in range(3)))
        checked += 1+2*len(outside)+2*len(outside)*(len(outside)-1)
    assert checked == (1282419 if routing else 19899),checked
    return checked


def check_checkpoint(folder):
    checked = 0
    for row in rows(folder,"common_word_results.csv"):
        b,width,block,j = (int(row[k]) for k in ("B","width","block","site"))
        original = ref.frozen_object(row["fixture"],width)
        h = ref.field_columns(b)
        clean = ref.field_encode(h,original[block*b:(block+1)*b])
        received = [bytearray(w) for w in clean]
        kind,p = row["kind"],int(row["pattern"])
        erased = None
        if kind == "single":
            ref.alter(received,j,ref.pattern(p,width))
        elif kind == "pair":
            ref.alter(received,j,ref.pattern(2 if p else 0,width))
            ref.alter(received,int(row["other"]),ref.pattern(3 if p else 1,width))
        else:
            erased = j
            if p:
                ref.alter(received,j,ref.pattern(0,width))
            outside = [k for k in range(b+3) if k != j]
            if int(row["other"]):
                ref.alter(received,outside[0],ref.pattern(1,width))
            if int(row["other"]) == 2:
                ref.alter(received,outside[1],ref.pattern(2,width))
        assert word_hex(received) == row["received"]
        status,published = ref.field_decode(h,received,erased)
        assert status == row["status"]
        assert int(row["correct"]) == (published == clean)
        assert row["wrong_publication"] == "0"
        assert row["published"] == ("" if status == "DUE" else word_hex(published))
        checked += 1
    assert checked == 13936
    events = 0
    for row in rows(folder,"mutation_and_transfer_catalogue.csv"):
        width,b,start,length = (int(row[k]) for k in ("width","B","start","length"))
        original = ref.frozen_object(row["fixture"],width)
        if row["path"] == "W":
            h = ref.field_columns(b)
            clean = sum((ref.field_encode(h,original[i:i+b]) for i in range(0,32,b)),[])
        else:
            clean = original
        received = [bytearray(w) for w in clean]
        for j in range(start,start+length):
            received[j][0] |= 1
        assert word_hex(received) == row["received"]
        q = sum(a != b0 for a,b0 in zip(clean,received))
        assert int(row["manifested_words"]) == q and int(row["active_words"]) == length
        if row["path"] == "W":
            published,states = [],[]
            for i in range(0,len(clean),b+3):
                status,words = ref.field_decode(h,received[i:i+b+3])
                states.append(status)
                published += words
            due = "DUE" in states
            state = "DUE" if due else "CORRECTED" if "CORRECTED" in states else "PASS"
            assert state == row["local_status"]
            assert row["global_status"] == ("DUE" if due or states.count("CORRECTED")>1 else state)
            correct = not due and published == clean
            assert int(row["initial_correct"]) == int(row["final_correct"]) == correct
            assert int(row["wrong_publication"]) == (not due and published != clean)
            assert row["published"] == ("" if due else word_hex(published))
        elif row["path"] == "R":
            assert row["published"] == word_hex(original) and row["final_correct"] == "1"
            assert int(row["reloads"]) == bool(q)
        elif row["fixture"] == "O":
            assert row["local_status"] == "UNAVAILABLE" and row["published"] == ""
        else:
            v = [int.from_bytes(w,"little",signed=True) for w in received]
            status,pub = ref.decode(ref.columns("C",29),v)
            words = [x.to_bytes(width,"little",signed=True) for x in pub]
            assert status == row["local_status"]
            assert int(row["final_correct"]) == (status!="DUE" and words==clean)
            assert row["published"] == ("" if status=="DUE" else word_hex(words))
        events += 1
    assert events == 2112
    for row in rows(folder,"global_policy_controls.csv"):
        b,width=int(row["B"]),int(row["width"])
        h=ref.field_columns(b)
        def words(text):
            raw=bytes.fromhex(text)
            return [raw[j:j+width] for j in range(0,len(raw),width)]
        received=words(row["received"])
        kind=row["kind"]
        if kind=="two_corrected_blocks":
            a=ref.field_decode(h,received[:b+3])
            c=ref.field_decode(h,received[b+3:])
            assert a[0]==c[0]=="CORRECTED"
            assert word_hex(a[1]+c[1])==row["published"]
        elif kind=="after_last_check":
            assert not any(any(s) for s in ref.field_syndrome(h,received))
            assert row["received"]!=row["published"]
        else:
            state,pub=ref.field_decode(h,received)
            assert state==row["status"]
            assert row["published"]==("" if state=="DUE" else word_hex(pub))
    return checked+events


def check_interleave(folder):
    checked = 0
    cached = {}
    for row in rows(folder,"mutation_and_decoder_results.csv"):
        d = int(row["D"])
        key = (d,row["fixture"],row["layout"])
        if key not in cached:
            w,x = ref.fixture(row["fixture"],8*d)
            h = ref.columns("P",8)
            groups = []
            for start in range(0,8*d,8):
                y = [sum(a*b for a,b in zip(v,x)) for v in w[start:start+8]]
                y += [sum(h[i][a]*y[i] for i in range(8)) for a in range(3)]
                groups.append(y)
            indices = [[d*j+g if row["layout"]=="INTERLEAVE" else 11*g+j for j in range(11)] for g in range(d)]
            clean = [0]*(11*d)
            for g,slots in enumerate(indices):
                for j,s in enumerate(slots):
                    clean[s] = groups[g][j]
            cached[key] = h,indices,clean
        h,indices,clean = cached[key]
        start,length = int(row["start"]),int(row["length"])
        sites = (list(range(start,start+length)) if row["control"]=="window" else
                 [0,16] if row["control"]=="strided_0_16" else list(range(0,81,8)))
        received = clean[:]
        for s in sites:
            received[s] = ref.wrap(received[s] | 1,32)
        assert values(row["received"]) == received
        published = received[:]
        qs,states = [],[]
        for slots in indices:
            qs.append(sum(received[s]!=clean[s] for s in slots))
            state,pub = ref.decode(h,[received[s] for s in slots])
            states.append(state)
            for s,value in zip(slots,pub):
                published[s] = value
        due = "DUE" in states
        initial = "DUE" if due else "CORRECTED" if received!=clean else "PASS"
        assert row["initial_status"] == initial and int(row["max_q"]) == max(qs)
        assert int(row["initial_correct"]) == (not due and published==clean)
        assert int(row["wrong_publication"]) == (not due and published!=clean)
        if due:
            published = clean[:]
            if row["control"] == "persistent_stride8":
                for s in sites:
                    published[s] = ref.wrap(published[s] | 1,32)
            due = any(any(ref.syndrome(h,[published[s] for s in slots])) for slots in indices)
        assert int(row["final_correct"]) == (not due and published==clean)
        assert row["published"] == ("" if due else ";".join(map(str,published)))
        checked += 1
    assert checked == 6186
    return checked


def check_raw(folder):
    originals = {}
    for row in rows(folder,"raw_originals.csv"):
        raw = bytearray.fromhex(row["bytes"])
        reference = ref.raw_fingerprint(raw)
        assert reference == (int(row["parity"]),int(row["index"]))
        g = int(row["G"])
        signed_w = [x if x<128 else x-256 for x in raw[:g]]
        assert int.from_bytes(raw[g:g+2],"little",signed=True) == sum(signed_w)
        assert int.from_bytes(raw[g+2:],"little",signed=True) == sum((i+1)*v for i,v in enumerate(signed_w))
        originals[g,row["fixture"]] = raw,reference
    counts = Counter()
    # Recompute references from the independently serialized original, then use
    # the sole-bit identity for every target; additionally scan representative
    # full changed images per fixture/method. No native repair decision is imported.
    for row in rows(folder,"results.csv"):
        original,reference = originals[int(row["G"]),row["fixture"]]
        target,direction = int(row["target"]),int(row["direction"])
        current = bytearray(original)
        if target>=0:
            bit = 1 << (target%8)
            current[target//8] = current[target//8] | bit if direction else current[target//8] & ~bit
        active = current != original
        label = target+1 if active else 0
        assert int(row["active"]) == active and int(row["label"]) == label
        assert int(row["writes"]) == active
        assert row["restored"] == row["neighbors_preserved"] == "1"
        assert row["status"] == ("REPAIRED" if active else "CLEAN")
        if target>=0:
            assert int(row["target_byte_before"]) == current[target//8]
            assert int(row["target_byte_after"]) == original[target//8]
        n=len(original)
        width=int(row["word_width"])
        assert int(row["write_bytes"]) == (width if active else 0)
        expected_reads=(3*n+2*width+(n if row["method"]=="BL" else 0)) if active else 2*n
        assert int(row["scan_bytes"])==expected_reads
        if target in (-1,0,7,8*int(row["G"])):
            got,restored = ref.raw_repair_capture(current,reference)
            assert got == label and restored == original
        counts[row["slice"]] += 1
    assert counts == {"StageA":129600,"R0":78}
    return sum(counts.values())


def check_pq(folder):
    data = [(0,0,0,0),(0x3f800000,0x80000000,1,0x7f7fffff),
            (0x7fc00000,0x7f800000,0xff800000,0x7fa12345),(0x3f800000,0x40400000,0,0)]
    h = ((1,1),(1,2),(1,4),(1,8),(1,0),(0,1))
    clean = []
    for fixture in data:
        w = [bytearray(v.to_bytes(4,"little")) for v in fixture]
        w += [bytearray(4),bytearray(4)]
        for i in range(4):
            for b in range(4):
                w[4][b] ^= w[i][b]
                w[5][b] ^= ref.MUL[h[i][1]][w[i][b]]
        clean.append(w)
    checked = 0
    for row in rows(folder,"codec_results.csv"):
        original = clean[int(row["fixture"])]
        r = [bytearray(w) for w in original]
        j,b,mask = (int(row[k]) for k in ("site","byte","mask"))
        if b>=0:
            r[j][b] ^= mask
        else:
            ref.alter(r,j,mask.to_bytes(4,"little"))
        assert word_hex(r) == row["received"]
        state,pub = ref.field_decode(h,r)
        assert state == row["status"] and pub == original
        assert row["published"] == word_hex(pub) and row["correct"] == "1"
        checked += 1
    assert checked == 24600
    for row in rows(folder,"witness_cases.csv"):
        raw=bytes.fromhex(row["received"])
        word=[raw[j:j+4] for j in range(0,len(raw),4)]
        state,pub=ref.field_decode(h,word)
        assert row["status"]==state
        assert row["published"]==("" if state=="DUE" else word_hex(pub))
    return checked


def check_authority(folder):
    # Rebuild source tensors independently. Wide equation results use BigInt
    # sums, with a separate forced-bit recurrence only on the exposed path.
    cache={}
    def original(g,name):
        key=g,name
        if key in cache:
            return cache[key]
        state=(20261018 if name=="U18" else 20261019)^(g<<32)^1
        w=[]
        for i in range(g):
            row=[]
            for k in range(32):
                state=(state+0x9e3779b97f4a7c15)%(1<<64)
                z=(state^(state>>30))*0xbf58476d1ce4e5b9%(1<<64)
                z=(z^(z>>27))*0x94d049bb133111eb%(1<<64)
                z ^= z>>31
                row.append(int(i==0 and k==0) if name=="H" else (71*i+13*k)%256-128 if name=="D" else (z&255)-128)
            w.append(row)
        p=[sum(row[k] for row in w) for k in range(32)]
        q=[sum((i+1)*row[k] for i,row in enumerate(w)) for k in range(32)]
        cache[key]=w,p,q
        return cache[key]
    class Arithmetic:
        def __init__(self,owner,mode,target):
            self.owner,self.mode,self.target=owner,mode,target
            self.ended=False
            self.products=self.resets=0
        def equation(self,data,weighted,owner,k):
            products=[v*(i+1 if weighted else 1) for i,v in enumerate(data)]
            self.products+=len(products)
            self.resets+=1
            if owner!=self.owner:
                return sum(products)
            if self.mode==0:
                return 0
            if self.mode==1:
                return -sum(products)
            if self.mode==-2:
                if not self.ended and k==0:
                    products[self.target]*=-1
                    self.ended=True
                return sum(products)
            if self.mode<2:
                return sum(products)
            bit=(0,8,30)[(self.mode-2)//2]
            desired=self.mode%2
            value=desired*(1<<bit)
            for p in products:
                value=ref.wrap(value+p)
                value=ref.wrap(value+(desired-((value>>bit)&1))*(1<<bit))
            return value
    def audit(w,p,q,arithmetic,base):
        g=len(w)
        candidates=[]
        invalid=False
        for k in range(32):
            data=[row[k] for row in w]
            s0=arithmetic.equation(data,False,base,k)-p[k]
            s1=arithmetic.equation(data,True,base+1,k)-q[k]
            if not (s0 or s1):
                continue
            if s0==0:
                candidate=("Q",-1,k,q[k],q[k]+s1)
                width=2 if g<=16 else 3
            elif s1==0:
                candidate=("P",-1,k,p[k],p[k]+s0)
                width=2
            elif s1%s0==0 and 0<=s1//s0-1<g:
                i=s1//s0-1
                candidate=("W",i,k,data[i],data[i]-s0)
                width=1
            else:
                invalid=True
                continue
            kind,i,_,old,new=candidate
            difference=(old%(1<<(width*8)))^(new%(1<<(width*8)))
            if not -(1<<(width*8-1))<=new<(1<<(width*8-1)) or difference.bit_count()!=1:
                invalid=True
                continue
            test=data[:]
            pp,qq=p[k],q[k]
            if kind=="W":
                test[i]=new
            elif kind=="P":
                pp=new
            else:
                qq=new
            valid=(arithmetic.equation(test,False,base,k)==pp and arithmetic.equation(test,True,base+1,k)==qq)
            # The production path short-circuits its second validation equation.
            # For equivalent physical chronology the second equation is absent
            # on a failed first equation, so reproduce that reachability.
            if not valid:
                invalid=True
            elif candidate not in candidates:
                candidates.append(candidate)
        return ["UNSUPPORTED",None] if invalid or len(candidates)>1 else ["UNIQUE",list(candidates[0])] if candidates else ["CLEAN",None]
    counts=Counter()
    wrong_unsafe=0
    for line in (folder/"authority_records.jsonl").open():
        row=json.loads(line)
        g,name,method=row["G"],row["fixture"],row["method"]
        w0,p0,q0=original(g,name)
        w=[x[:] for x in w0]
        p,q=p0[:],q0[:]
        ar=Arithmetic(row["owner"],row["mode"],row["transient_row"])
        a=["CLEAN",None] if method=="PL" else audit(w,p,q,ar,0)
        b=audit(w,p,q,ar,2) if method=="DA" else None
        assert a==row["initial_record"] and b==row["second_record"]
        expected_candidate=a[1] if method=="U" and a[0]=="UNIQUE" else None
        assert row["candidate"]==expected_candidate
        assert row["writes"]==int(expected_candidate is not None)
        if expected_candidate:
            kind,i,k,old,new=expected_candidate
            if kind=="W":
                assert old==w[i][k]
                w[i][k]=new
            elif kind=="P":
                assert old==p[k]
                p[k]=new
            else:
                assert old==q[k]
                q[k]=new
            final=audit(w,p,q,ar,0)
            assert row["status"]==("REPAIRED" if final[0]=="CLEAN" else "DUE")
        else:
            due=(a[0]!="CLEAN") if method!="DA" else a!=b or a[0]=="UNSUPPORTED"
            assert row["status"]==("DUE" if due else "CLEAN")
        assert row["storage_damaged"]==bool(expected_candidate)
        assert row["products"]==row["updates"]==ar.products
        assert row["resets"]==ar.resets
        assert row["transient_ended"]==ar.ended
        if method!="U":
            assert not row["writes"] and not row["storage_damaged"]
        else:
            wrong_unsafe+=row["writes"]
        counts["clean" if row["owner"]==-1 else "transient" if row["mode"]==-2 else "persistent"]+=1
    assert counts=={"clean":60,"persistent":768,"transient":288} and wrong_unsafe>0
    return sum(counts.values())


def check_boolean(folder):
    count=0
    for case in json.loads((folder/"pum_boolean_arithmetic_cases.json").read_text()):
        assert case["observed"]==case["expected"]==2*case["coefficient"]*case["x"]
        assert case["extra_allocated_rows"]>=0
        expected={8:(376,234),16:(632,378),24:(888,522)}[case["bits"]]
        assert (case["operations"]["MAJ_DESTRUCTIVE"],case["operations"]["NOT"])==expected
        count+=1
    assert count==336
    for p in json.loads((folder/"destructive_boolean_programs.json").read_text()):
        state={}
        for op in p["operations"]:
            kind=op[0]
            if kind=="INIT":
                state[op[1]]=op[2]
            elif kind=="COPY":
                assert state[op[1]]==state[op[2]]
            elif kind=="NOT":
                assert state[op[2]]==1-state[op[1]]
            else:
                a,b,c=op[1:4]
                value=int(state[a]+state[b]+state[c]>=2)
                assert value==op[4]
                state[a]=state[b]=state[c]=value
    for case in json.loads((folder/"shared_gate_receipts.json").read_text()):
        if case["name"].startswith("same_received_two_histories"):
            raw=bytearray.fromhex(case["received"])
            a=ref.raw_fingerprint(bytearray.fromhex(case["original_A"]))
            b=ref.raw_fingerprint(bytearray.fromhex(case["original_B"]))
            got=ref.raw_fingerprint(raw)
            assert a[0]==b[0] and (got[1]^a[1])==case["A_label"] and (got[1]^b[1])==case["B_label"]
    return count


CHECKERS = {"r3_gate":lambda p:check_gate(p,False),"routing_gate":lambda p:check_gate(p,True),
            "r3":lambda p:check_operations(p,False),"routing":lambda p:check_operations(p,True),
            "checkpoint":check_checkpoint,"interleave":check_interleave,"raw":check_raw,"pq":check_pq,
            "authority":check_authority,"pum_gate":check_boolean}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("command",choices=CHECKERS)
    p.add_argument("folder",type=Path)
    args = p.parse_args()
    started = time.monotonic()
    receipt = {"status":"RUNNING","independence":"Python BigInt, independent source reconstruction and logarithmic GF256 arithmetic",
               "scope":"Complete saved CSV replay; static graph/native assumptions require separate evidence"}
    try:
        receipt["checked_cases"] = CHECKERS[args.command](args.folder)
        receipt["status"] = "PASS"
    except Exception as error:
        receipt.update(status="FAIL",error=repr(error))
        raise
    finally:
        receipt["seconds"] = time.monotonic()-started
        (args.folder/"independent_validator_receipts.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
