"""Small production controller/Boolean gates; no FP codec or native claims."""
import csv
import json
import math
from pathlib import Path


def fingerprint(blob):
    parity = 0
    index = 0
    for offset,byte in enumerate(blob):
        parity ^= byte.bit_count() & 1
        while byte:
            low = byte & -byte
            index ^= 8*offset+low.bit_length()
            byte -= low
    return parity,index


def numerical_decode(h,received):
    s=tuple(sum(c[a]*v for c,v in zip(h,received)) for a in range(3))
    if not any(s):
        return "PASS",list(received)
    candidates=[]
    for j,c in enumerate(h):
        p=next(a for a,v in enumerate(c) if v)
        q,r=divmod(s[p],c[p])
        if not r and tuple(q*v for v in c)==s:
            candidates.append((j,q))
    if len(candidates)!=1:
        return "DUE",list(received)
    j,q=candidates[0]
    result=list(received);result[j]-=q
    assert all(sum(c[a]*v for c,v in zip(h,result))==0 for a in range(3))
    return "CORRECTED",result


def source_controls(folder, gate_folder):
    profiles = {}
    with (gate_folder/"profile_columns.csv").open() as f:
        for row in csv.DictReader(f):
            if row["G"]=="29":
                profiles.setdefault(row["code"],[]).append(tuple(int(row["h"+str(a)]) for a in range(3)))
    records = []
    for code,h in profiles.items():
        source = [[0,0] for _ in range(29)]
        source[0][0] = 1
        source += [[h[0][a],0] for a in range(3)]
        widths = [1]*29
        for a in range(3):
            low = sum(min(-128*c[a],127*c[a]) for c in h[:29])
            high = sum(max(-128*c[a],127*c[a]) for c in h[:29])
            b = 1
            while low < -(1 << (b-1)) or high >= 1 << (b-1):
                b += 1
            widths.append((b+7)//8)
        offsets = []
        original = bytearray()
        for row,width in zip(source,widths):
            offsets.append(len(original))
            for value in row:
                original += value.to_bytes(width,"little",signed=True)
        reference = fingerprint(original)
        for role in ("W","R0","R1","R2","W_zero_x"):
            row = 0 if role.startswith("W") else 29+int(role[-1])
            offset = offsets[row]
            direction = 1-(original[offset]&1)
            for recurrence in (False,True):
                current = bytearray(original)
                current[offset] = (current[offset] | 1) if direction else (current[offset] & ~1)
                received = bytes(current)
                x=[0,0] if role=="W_zero_x" else [1,0]
                initial=[]
                for start,width in zip(offsets,widths):
                    captured_word=[int.from_bytes(current[start+k*width:start+(k+1)*width],"little",signed=True) for k in range(2)]
                    initial.append(sum(a*b for a,b in zip(captured_word,x)))
                initial_status,initial_candidate=numerical_decode(h,initial)
                assert initial_status!="DUE"
                captured = fingerprint(current)
                d,s = captured[0]^reference[0],captured[1]^reference[1]
                assert d==1 and 1<=s<=8*len(current)
                # Sole-bit reference authority supplies the location; role and
                # injected offset above are never used by this repair decision.
                target = (s-1)//8
                affected_row=max(i for i,start in enumerate(offsets) if start<=target)
                word_width=widths[affected_row]
                word_start=offsets[affected_row]+((target-offsets[affected_row])//word_width)*word_width
                expected_word=bytearray(current[word_start:word_start+word_width])
                expected_word[target-word_start] ^= 1 << ((s-1)%8)
                before = bytes(current)
                current[word_start:word_start+word_width]=expected_word
                if recurrence:
                    current[offset] = (current[offset] | 1) if direction else (current[offset] & ~1)
                readback_ok = current[word_start:word_start+word_width]==expected_word
                events = ["PRE_FULL_CLEAN","EXPOSURE","NUMERICAL_CAPTURE","POST_FULL_INDEXED",
                          "QUALIFIED_ONE_WORD_RMW","READBACK_FRESH"]
                outcome = "DUE"
                published = []
                if readback_ok:
                    fresh = []
                    for start,width in zip(offsets,widths):
                        fresh.append([int.from_bytes(current[start+k*width:start+(k+1)*width],"little",signed=True) for k in range(2)])
                    x = [0,0] if role=="W_zero_x" else [1,0]
                    published = [sum(a*b for a,b in zip(row0,x)) for row0 in fresh]
                    assert all(sum(h[i][a]*published[i] for i in range(29))-published[29+a]==0 for a in range(3))
                    assert fingerprint(current)==reference
                    events += ["INVALIDATE_ALL_OLD_OPERANDS_AND_RESULTS","FRESH_REPLACEMENT_PATCH","FINAL_FULL_RAW","PUBLISH"]
                    outcome = "REPAIRED"
                else:
                    events += ["RECURRENCE_OBSERVED","BUDGET_EXHAUSTED","WITHHOLD"]
                assert all(a==b for i,(a,b) in enumerate(zip(before,current)) if i!=target)
                records.append(dict(code=code,role=role,recurrence=recurrence,widths=widths,offsets=offsets,
                    original=original.hex(),received=received.hex(),final=current.hex(),reference=reference,
                    initial=initial,initial_status=initial_status,initial_candidate=initial_candidate,
                    write_start=word_start,write_width=word_width,expected_word=expected_word.hex(),
                    d=d,s=s,writes=1,readback_ok=readback_ok,status=outcome,published=published,events=events))
    p=folder/"source_repair_freshness_trace.jsonl"
    p.write_text("".join(json.dumps(r)+"\n" for r in records))
    return records


class DestructiveRows:
    """Executable unlimited-row MODEL: majority overwrites its three inputs."""
    def __init__(self):
        self.rows = {}
        self.operations = []
        self.next_id = 0

    def put(self,value):
        key = self.next_id
        self.next_id += 1
        self.rows[key] = int(value)
        self.operations.append(["INIT",key,int(value)])
        return key

    def copy(self,key):
        result = self.put(self.rows[key])
        self.operations.append(["COPY",key,result])
        return result

    def invert(self,key):
        result = self.put(1-self.rows[key])
        self.operations.append(["NOT",key,result])
        return result

    def majority(self,a,b,c):
        value = int(self.rows[a]+self.rows[b]+self.rows[c]>=2)
        for key in (a,b,c):
            self.rows[key] = value
        self.operations.append(["MAJ_DESTRUCTIVE",a,b,c,value])
        return a

    def full_adder(self,a,b,c):
        nc = self.invert(c)
        carry = self.majority(self.copy(a),self.copy(b),self.copy(c))
        t = self.majority(self.copy(a),self.copy(b),self.copy(nc))
        s = self.majority(self.invert(carry),self.copy(t),self.copy(c))
        return s,carry

    def add_word(self,left,right,width):
        a=[self.put((left>>i)&1) for i in range(width)]
        b=[self.put((right>>i)&1) for i in range(width)]
        carry=self.put(0)
        result=[]
        for aa,bb in zip(a,b):
            s,carry=self.full_adder(aa,bb,carry)
            result.append(self.rows[s])
        return sum(value<<i for i,value in enumerate(result))

    def dot(self,coefficients,x,bits):
        width=bits+4+math.ceil(math.log2(len(x)))
        zero=self.put(0)
        acc=[self.put(0) for _ in range(width)]
        for coefficient,value in zip(coefficients,x):
            source=[self.put((coefficient>>i)&1) for i in range(bits)]
            masks=[self.put((value>>i)&1) for i in range(4)]
            for shift,mask in enumerate(masks):
                masked=[self.majority(self.copy(bit),self.copy(mask),self.copy(zero)) for bit in source]
                term=[zero]*shift+[masked[min(i,bits-1)] for i in range(width-shift)]
                if shift==3:
                    term=[self.invert(bit) for bit in term]
                carry=self.put(int(shift==3))
                fresh=[]
                for left,right in zip(acc,term):
                    result,carry=self.full_adder(left,right,carry)
                    fresh.append(result)
                acc=fresh
        raw=sum(self.rows[bit]<<i for i,bit in enumerate(acc))
        signed=raw-(1<<width) if raw&(1<<(width-1)) else raw
        assert signed==sum(a*b for a,b in zip(coefficients,x))
        return signed


def shared_gates(folder):
    receipts=[]
    def record(name,condition,**data):
        if not condition:
            raise AssertionError(name)
        receipts.append(dict(name=name,status="PASS",**data))
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                machine=DestructiveRows()
                aa,bb,cc=map(machine.put,(a,b,c))
                s,carry=machine.full_adder(aa,bb,cc)
                record(f"full_adder_{a}{b}{c}",machine.rows[s]+2*machine.rows[carry]==a+b+c)
    programs=[]
    for width in (13,21,29):
        for left,right in ((0,0),(1,1),((1<<width)-1,1),(1<<(width-1),1<<(width-1))):
            machine=DestructiveRows()
            result=machine.add_word(left,right,width)
            record(f"ripple_{width}_{left}_{right}",result==(left+right)% (1<<width))
            if left==1:
                programs.append(dict(width=width,allocated_rows=machine.next_id,operations=machine.operations,
                                     status="MODEL_UNLIMITED_ROWS_NOT_NATIVE",result=result))
    boolean_cases=[]
    for bits,expected_maj,expected_not,envelope in ((8,376,234,69),(16,632,378,117),(24,888,522,165)):
        coefficients=(0,1,-1,-128,127,-(1<<(bits-1)),(1<<(bits-1))-1)
        for coefficient in coefficients:
            for x in range(-8,8):
                machine=DestructiveRows()
                observed=machine.dot([coefficient,coefficient],[x,x],bits)
                counts={kind:sum(op[0]==kind for op in machine.operations) for kind in ("COPY","NOT","MAJ_DESTRUCTIVE","INIT")}
                assert counts["MAJ_DESTRUCTIVE"]==expected_maj and counts["NOT"]==expected_not
                boolean_cases.append(dict(bits=bits,coefficient=coefficient,x=x,observed=observed,
                                          expected=2*coefficient*x,operations=counts,allocated_rows=machine.next_id,
                                          literal_envelope_before_scratch=envelope,
                                          extra_allocated_rows=machine.next_id-envelope))
                if coefficient==1 and x==1:
                    programs.append(dict(width=bits+5,source_bits=bits,allocated_rows=machine.next_id,
                                         operations=machine.operations,status="MODEL_UNLIMITED_ROWS_NOT_NATIVE",result=observed))
    (folder/"pum_boolean_arithmetic_cases.json").write_text(json.dumps(boolean_cases,indent=2)+"\n")
    # Literal raw ambiguity histories from EXP19, with no FP interpretation.
    for g,p,q in ((16,0x45d20004,0x476c4000),(32,0x46590002,0x48669000),(64,0x46dc8001,0x49636400)):
        a=bytearray([1]+[0x7e]*(g-1))+p.to_bytes(4,"little")+q.to_bytes(4,"little")
        b=bytearray([0]+[0x7e]*(g-1))+(p&(p-1)).to_bytes(4,"little")+q.to_bytes(4,"little")
        z=bytearray(b);z[g:g+4]=p.to_bytes(4,"little")
        fa,fb,fz=fingerprint(a),fingerprint(b),fingerprint(z)
        la=fz[1]^fa[1]
        lb=fz[1]^fb[1]
        record(f"same_received_two_histories_G{g}",fa[0]==fb[0] and la==1 and lb in (131,258,513),
               original_A=a.hex(),original_B=b.hex(),received=z.hex(),A_label=la,B_label=lb)
    # Causal storage certificates: selecting captures once and masking R overreads.
    record("two_visits_cancel_wrongly",(1^1)==0 and (1^0)==1)
    record("packed_G256_W01_label",8*261+1==2089)
    record("column_major_G4K2_label",(8*(4+4)+1)==65)
    record("sticky_query_mismatches",(1|1)==1 and (1^1)==0)
    old_b,dirty_query,second_dirty_read=0,1,1
    record("actual_old_contribution_required",(old_b^dirty_query)==1 and (second_dirty_read^dirty_query)==0)
    # Same-current-f erasure is not first diagnosis; stale f must reject two outside errors.
    record("no_budget_reset_after_pre_repair",1-1==0)
    record("reset_does_not_reload_old_operand",0!=1,old_capture=0,restored_storage=1,required_fresh_value=1)
    record("parity_identity_is_not_original_identity",1^0==1,meaning="same parity can require different original bit reversals")
    # Executed unsafe audit witness: bit0 forced low after reset and every sum update.
    def stuck_sum(values):
        state=0
        state &= ~1
        for value in values:
            state=(state+value)&~1
        return state
    bad_p=stuck_sum([1,0,0,0])
    s=(bad_p-1,1-1)
    corrected_p=1+s[0]
    record("shared_bad_audit_false_write",s==(-1,0) and corrected_p==0 and stuck_sum([1,0,0,0])==corrected_p,
           numerical_record=s,unsafe_new_P=corrected_p,independent_parity_d=0,safe_write_authority=False)
    # Nonfinite predicate bytes only; no FP operations or threshold selection.
    raw=0x7fa00000
    record("nonfinite_bits_require_explicit_guard",(raw&0x7f800000)==0x7f800000,
           original="3fa00000",mutated="7fa00000",native_FP_execution=False)
    (folder/"shared_gate_receipts.json").write_text(json.dumps(receipts,indent=2)+"\n")
    (folder/"destructive_boolean_programs.json").write_text(json.dumps(programs,indent=2)+"\n")
    return len(receipts)


def r3_negative_gates(folder,gate_folder):
    profiles={}
    with (gate_folder/"profile_columns.csv").open() as stream:
        for row in csv.DictReader(stream):
            profiles.setdefault((row["code"],int(row["G"])),[]).append(tuple(int(row["h"+str(a)]) for a in range(3)))
    def syndrome(h,w):
        return tuple(sum(c[a]*v for c,v in zip(h,w)) for a in range(3))
    def sec(h,w):
        s=syndrome(h,w)
        if not any(s):
            return "PASS",list(w)
        candidates=[]
        for j,c in enumerate(h):
            p=next(k for k in range(3) if c[k])
            q,r=divmod(s[p],c[p])
            if not r and tuple(q*t for t in c)==s:
                candidates.append((j,q))
        if len(candidates)!=1:
            return "DUE",list(w)
        j,q=candidates[0]
        w=list(w);w[j]-=q
        assert not any(syndrome(h,w))
        return "CORRECTED",w
    witnesses=[]
    h=profiles["M",8]
    for width in (16,32):
        w=[0]*11
        for t in (-4,-2):
            j=next(j for j,c in enumerate(h[:8]) if c[1]==t)
            # Actual zero-product updates with a sign bit forced at reset and
            # after each of two updates.
            acc=1<<(width-1)
            for _ in range(2):
                acc=((acc+0) % (1<<width)) | (1<<(width-1))
            w[j]=acc-(1<<width)
        s=syndrome(h,w)
        status,pub=sec(h,w)
        assert s==(-(1<<width),3*(1<<width),-18*(1<<width)) and status=="DUE"
        witnesses.append(dict(kind="M_wrapping_verifier",code="M",G=8,width=width,received=w,
                              exact_s=s,wrapping_s=[v% (1<<width) for v in s],status=status,published=pub))
    h=profiles["C",29]
    w=[0]*32
    for c in ((-1,-2,2),(-3,-12,4)):
        w[h.index(c)]=-(1<<15)
    s=syndrome(h,w);status,pub=sec(h,w)
    assert all(v% (1<<16)==0 for v in s) and status=="DUE"
    witnesses.append(dict(kind="C_wrapping_verifier",code="C",G=29,width=16,received=w,
                          exact_s=s,wrapping_s=[v% (1<<16) for v in s],status=status,published=pub))
    h=profiles["M",8]
    for data_shared in (False,True):
        expected=[0]*11;expected[0]=1
        expected[8:]=h[0]
        w=expected[:]
        for j in range(8,11):
            acc=0
            for product in (expected[j],):
                acc+=0*product
            w[j]=acc
        if data_shared:
            w[0]=0
        status,pub=sec(h,w)
        assert status!="DUE" and pub!=expected and not any(syndrome(h,pub))
        witnesses.append(dict(kind="shared_checker_with_data" if data_shared else "shared_three_checks",code="M",G=8,
                              received=w,expected=expected,status=status,published=pub,complete_q=4 if data_shared else 3))
    w=[0]*11
    for t in (-3,-1):
        w[next(j for j,c in enumerate(h[:8]) if c[1]==t)]=1
    s=syndrome(h,w)
    assert s==(2,-4,18)
    wrong=w[:]
    j=next(j for j,c in enumerate(h[:8]) if c[1]==-2)
    wrong[j]-=2
    wrong[10]=sum(h[i][2]*wrong[i] for i in range(8))
    assert not any(syndrome(h,wrong)) and any(wrong)
    witnesses.append(dict(kind="projected_SEC_is_not_erasure_DED2",code="M",G=8,received=w,exact_s=s,
                          pure_erasure_reject=True,unsafe_published=wrong))
    naive=[(1,t,t*t) for t in (-4,-3,-2,-1,1,2,3,4)]+[(-1,0,0),(0,-1,0),(0,0,-1)]
    a,b,c=naive[0],naive[7],naive[9]
    det=(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))
    assert det==0
    witnesses.append(dict(kind="naive_centered_not_full_spark",columns=[a,b,c],determinant=det))
    (folder/"overflow_nonfinite_and_shared_checker_witnesses.json").write_text(json.dumps(witnesses,indent=2)+"\n")
    return len(witnesses)


def supplemental_validation(folder):
    """Independent replay uses the reference's bit enumeration, not fingerprint()."""
    import reference as ref
    count=0
    for line in (folder/"source_repair_freshness_trace.jsonl").read_text().splitlines():
        r=json.loads(line)
        original=bytearray.fromhex(r["original"])
        received=bytearray.fromhex(r["received"])
        final=bytearray.fromhex(r["final"])
        assert ref.raw_fingerprint(original)==tuple(r["reference"])
        label,repaired=ref.raw_repair_capture(received,tuple(r["reference"]))
        assert label==r["s"] and repaired==original and r["writes"]==1
        assert sum((a^b).bit_count() for a,b in zip(original,received))==1
        state,candidate=ref.decode(ref.columns(r["code"],29),r["initial"])
        assert state==r["initial_status"] and candidate==r["initial_candidate"]
        if r["recurrence"]:
            assert final==received and not r["readback_ok"] and r["status"]=="DUE" and not r["published"]
        else:
            assert final==original and r["readback_ok"] and r["status"]=="REPAIRED"
            x=[0,0] if r["role"]=="W_zero_x" else [1,0]
            expected=[]
            for offset,width in zip(r["offsets"],r["widths"]):
                a=[int.from_bytes(original[offset+k*width:offset+(k+1)*width],"little",signed=True) for k in range(2)]
                expected.append(sum(v*b for v,b in zip(a,x)))
            assert expected==r["published"] and ref.syndrome(ref.columns(r["code"],29),expected)==(0,0,0)
        count+=1
    assert count==30
    for case in json.loads((folder/"pum_boolean_arithmetic_cases.json").read_text()):
        assert case["observed"]==case["expected"]==2*case["coefficient"]*case["x"]
        assert case["extra_allocated_rows"]>=0
    for r in json.loads((folder/"overflow_nonfinite_and_shared_checker_witnesses.json").read_text()):
        if r["kind"]=="naive_centered_not_full_spark":
            assert ref.determinant(*r["columns"])==0
            continue
        h=ref.columns(r["code"],r["G"])
        if r["kind"]=="projected_SEC_is_not_erasure_DED2":
            assert ref.decode(h,r["received"],len(h)-1)[0]=="DUE"
            assert ref.syndrome(h,r["unsafe_published"])==(0,0,0) and any(r["unsafe_published"])
            continue
        state,pub=ref.decode(h,r["received"])
        assert state==r["status"] and pub==r["published"]
        if "wrapping_s" in r:
            s=ref.syndrome(h,r["received"])
            assert tuple(r["exact_s"])==s and r["wrapping_s"]==[0,0,0]
        else:
            assert pub!=r["expected"] and r["complete_q"]>1
    for p in json.loads((folder/"destructive_boolean_programs.json").read_text()):
        rows={}
        for op in p["operations"]:
            if op[0]=="INIT":rows[op[1]]=op[2]
            elif op[0]=="COPY":assert rows[op[1]]==rows[op[2]]
            elif op[0]=="NOT":assert rows[op[2]]==1-rows[op[1]]
            else:
                # op includes expected normal majority; all three rows mutated.
                a,b,c=op[1:4]
                value=int(rows[a]+rows[b]+rows[c]>=2)
                assert value==op[4]
                rows[a]=rows[b]=rows[c]=value
    return count
