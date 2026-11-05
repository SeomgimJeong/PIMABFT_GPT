#!/usr/bin/env python3
"""Exact PIM SECDED decoder + analytical hardware/service model.

No RTL synthesis, achieved-clock measurement or physical area estimation.
The compact K input is a separate coefficient search artifact; this module
independently checks every 3-column determinant of augmented H=[K|-I].
"""
from __future__ import annotations
import argparse
from itertools import combinations, product
from pathlib import Path
import csv
import hashlib
import json
import random

ROOT = Path(__file__).resolve().parents[1]


def bits(lo, hi):
    n = 1
    while lo < -(1 << (n-1)) or hi >= 1 << (n-1):
        n += 1
    return n


def clog2(n):
    assert n > 0
    return (n-1).bit_length()


def naf(v):
    """Canonical signed nonadjacent digits, integer LSB first."""
    original = v
    sign = -1 if v < 0 else 1
    v = abs(v)
    out = []
    while v:
        if v & 1:
            digit = 2-(v % 4)
            v -= digit
        else:
            digit = 0
        out.append(sign*digit)
        v //= 2
    assert sum(x << i for i, x in enumerate(out)) == original
    return out


def cmul_adds(c):
    return max(0, sum(bool(x) for x in naf(c))-1)


def det3(a, b, c):
    return a[0]*(b[1]*c[2]-b[2]*c[1])-b[0]*(a[1]*c[2]-a[2]*c[1])+c[0]*(a[1]*b[2]-a[2]*b[1])


def hcolumns(K):
    g=len(K[0]); return list(zip(*K))+[tuple(-int(i==j) for i in range(3)) for j in range(3)]


def validate_code(K):
    assert len(K)==3 and len({len(row) for row in K})==1
    assert all(v==1 for v in K[0]), 'division-free decoder requires first row all1'
    H=hcolumns(K); count=0
    for a,b,c in combinations(H,3):
        assert det3(a,b,c)!=0, (a,b,c)
        count += 1
    return count


def syndrome(K, raw):
    g=len(K[0]);return [sum(k*x for k,x in zip(row,raw[:g]))-raw[g+a] for a,row in enumerate(K)]


def encode(K,data):
    return list(data)+[sum(k*x for k,x in zip(row,data)) for row in K]


def decode(K, raw):
    """Exact integers. states PASS/CORRECTED/DUE. DUE returns entire raw tuple."""
    g=len(K[0]);s0,s1,s2=syndrome(K,raw)
    if (s0,s1,s2)==(0,0,0):return 'PASS',list(raw),0,None
    # Pure CHECK singleton errors produce an axis syndrome.
    nonzero=[a for a,v in enumerate((s0,s1,s2)) if v]
    if len(nonzero)==1:
        a=nonzero[0];out=list(raw);out[g+a] += (s0,s1,s2)[a]
        assert syndrome(K,out)==[0,0,0]
        return 'CORRECTED',out,0,g+a
    # Every DATA column has first coefficient1 and a,b nonzero.
    if s0==0:return 'DUE',list(raw),0,None
    for j,(a,b) in enumerate(zip(K[1],K[2]),1):
        if s1==a*s0 and s2==b*s0:
            out=list(raw);out[j-1] -= s0
            assert syndrome(K,out)==[0,0,0]
            return 'CORRECTED',out,j,j-1
    return 'DUE',list(raw),g,None


def raw_syndrome_widths(K,L):
    """Widths cover every representable received tuple, not only valid sums."""
    data_width=16+clog2(L)
    ranges=[];check_source=[];check_width=[]
    for row in K:
        lo=sum(c*(-128 if c>0 else 127) for c in row)
        hi=sum(c*(127 if c>0 else -128) for c in row)
        b=bits(lo,hi);check_source.append(b);check_width.append(b+8+clog2(L))
    dlo,dhi=-(1<<(data_width-1)),(1<<(data_width-1))-1
    for row,cw in zip(K,check_width):
        clo,chi=-(1<<(cw-1)),(1<<(cw-1))-1
        lo=sum(c*(dlo if c>0 else dhi) for c in row)-chi
        hi=sum(c*(dhi if c>0 else dlo) for c in row)-clo
        ranges.append({'lo':lo,'hi':hi,'bits':bits(lo,hi)})
    cross_width=[]
    s0=ranges[0]
    for a,row in enumerate(K[1:],1):
        worst=0
        for c in row:
            lo,hi=sorted((c*s0['lo'],c*s0['hi']))
            # Covers comparison difference c*s0-sa. No wrap before equality.
            worst=max(worst,bits(lo-ranges[a]['hi'],hi-ranges[a]['lo']))
        cross_width.append(worst)
    return dict(data_partial_bits=data_width,check_source_bits=check_source,
                check_partial_bits=check_width,syndrome_bits=[v['bits'] for v in ranges],
                data_candidate_compare_difference_bits=cross_width)


def qualify_decoder(K):
    g=len(K[0]);n=g+3
    rng=random.Random(20261104+g)
    data=[rng.randrange(-50000,50001) for _ in range(g)]
    original=encode(K,data);assert decode(K,original)[0]=='PASS'
    single=double=finite_range=0
    amplitudes=(-65537,-257,-128,-1,1,127,256,65536)
    for j in range(n):
        for e in amplitudes:
            raw=original.copy();raw[j]+=e
            state,out,steps,loc=decode(K,raw)
            assert state=='CORRECTED' and out==original and loc==j
            single += 1
    # Full support pairs and sixteen amplitude combinations, including s0 cancellation.
    for j,k in combinations(range(n),2):
        for e,f in product((-257,-1,1,257),repeat=2):
            raw=original.copy();raw[j]+=e;raw[k]+=f
            state,out,steps,loc=decode(K,raw)
            assert state=='DUE' and out==raw and loc is None
            double += 1
    # Word-domain overflow controls: hypothetical fixed32/64 syndrome arithmetic
    # must not replace the exact algorithm. This checks declared bound containment.
    for L in (1,4,8,12,16,32,64,128,256,512,1024,4096):
        widths=raw_syndrome_widths(K,L)
        for _ in range(16):
            all_widths=[widths['data_partial_bits']]*g+widths['check_partial_bits']
            raw=[rng.randrange(-(1<<(w-1)),1<<(w-1)) for w in all_widths]
            s=syndrome(K,raw)
            for val,w in zip(s,widths['syndrome_bits']):assert -(1<<(w-1))<=val<(1<<(w-1))
            for a,row in enumerate(K[1:],1):
                for c in row:
                    v=c*s[0]-s[a];w=widths['data_candidate_compare_difference_bits'][a-1]
                    assert -(1<<(w-1))<=v<(1<<(w-1))
            finite_range += 1
    port_cases=0
    for mode in ('raw32','preserve_raw_limbs'):
        spec=raw_regime(K,mode)
        ws=spec['role_bits']
        for case in range(20):
            raw=[]
            for w in ws:
                lo,hi=-(1<<(w-1)),(1<<(w-1))-1
                raw.append(lo if case==0 else hi if case==1 else rng.randrange(lo,hi+1))
            syn=syndrome(K,raw)
            for value,w in zip(syn,spec['normal_syndrome_bits']):
                assert -(1<<(w-1))<=value<(1<<(w-1))
            for a,row in enumerate(K[1:],1):
                w=spec['candidate_compare_difference_bits'][a-1]
                for c in row:
                    value=c*syn[0]-syn[a]
                    assert -(1<<(w-1))<=value<(1<<(w-1))
            port_cases += 1
    return {'singleton_cases':single,'two_symbol_cases':double,'rawport_bound_cases':port_cases,
            'full_word_range_random_cases':finite_range,'clean_cases':1,
            'status':'PASS_EXACT_INTEGER_DECODER_AND_DECLARED_BOUNDS'}


def source_range(row):
    return (sum(c*(-128 if c>0 else 127) for c in row),
            sum(c*(127 if c>0 else -128) for c in row))


def limbs_for_row(row):
    lo,hi=source_range(row)
    count=1
    while not (-(1<<(7*(count-1)+7)) <= lo and hi < (1<<(7*(count-1)+7))):
        count += 1
    return count


def raw_regime(K,mode):
    """All physical MAC outputs are signed32, including arbitrary fault patterns.

    BASE128 top digit signed8, lower digits0..127; on a faulty role all
    retained limb MAC32 outputs may be arbitrary. Preserve full reconstruction.
    """
    g=len(K[0]); maclo, machi=-(1<<31),(1<<31)-1
    if mode=='raw32':
        roles=[(maclo,machi)]*(g+3)
    elif mode=='preserve_raw_limbs':
        roles=[(maclo,machi)]*g
        for row in K:
            n=limbs_for_row(row);scale=sum(128**j for j in range(n))
            roles.append((maclo*scale,machi*scale))
    else:
        raise ValueError(mode)
    reachable_roles=roles
    role_bits=[bits(*r) for r in roles]
    # Robust port contract covers all words of each allocated transport field.
    roles=[(-(1<<(w-1)),(1<<(w-1))-1) for w in role_bits]
    sr=[]
    for a,row in enumerate(K):
        clo,chi=roles[g+a]
        lo=sum(c*(roles[i][0] if c>0 else roles[i][1]) for i,c in enumerate(row))-chi
        hi=sum(c*(roles[i][1] if c>0 else roles[i][0]) for i,c in enumerate(row))-clo
        sr.append((lo,hi))
    cross=[]
    for a,row in enumerate(K[1:],1):
        widths=[]
        for c in row:
            lo,hi=sorted((c*sr[0][0],c*sr[0][1]))
            widths.append(bits(lo-sr[a][1],hi-sr[a][0]))
        cross.append(max(widths))
    return {'contract':mode,'role_bits':role_bits,
            'reachable_MAC32_assembly_ranges':reachable_roles,
            'normal_syndrome_bits':[bits(*r) for r in sr],
            'candidate_compare_difference_bits':cross,
            'width_scope':'conservative for every padded-port word; includes every reachableMAC32assembly and supportedfault, not claimed minimum for atmosttwoerrors'}


def exact_clean32_maxL(K):
    out=[]
    for row in K:
        lo,hi=source_range(row)
        products=[a*b for a in (lo,hi) for b in (-128,127)]
        pmin,pmax=min(products),max(products)
        limits=[]
        if pmin<0:limits.append((1<<31)//(-pmin))
        if pmax>0:limits.append(((1<<31)-1)//pmax)
        out.append(min(limits))
    return out


def model(K,name):
    g=len(K[0]);checksum_source=raw_syndrome_widths(K,1)['check_source_bits']
    mul_add=sum(cmul_adds(c) for row in K for c in row)
    data_muls=sum(c not in (0,1,-1) for row in K for c in row)
    # Naive independent constant products: no cross-output sharing, no CSE credit.
    normal_naive_adders=3*(g-1)+3+mul_add
    alarm_parallel_mul_add=sum(cmul_adds(c) for row in K[1:] for c in row)
    n=g+3
    max32=0
    for L in range(1,4097):
        if max(b+8+clog2(L) for b in checksum_source)<=32:max32=L
    # Sequential normal model: one role/cycle with 3 accumulators; one finalcheckcycle.
    # Alarm core: axis classifier1 + one DATA candidate/cycle + patch/recheck2;
    # no synthesized MHz or actualreadyvalidcycle claim.
    perL=[]
    for L in (1,4,8,12,16,32,64,128,256,512,1024,4096):
        perL.append({'L':L,**raw_syndrome_widths(K,L),
                     'checks_per_4096sq_GEMV':((4096+g-1)//g)*((4096+L-1)//L),
                     'unconditional_fullrate_normal_tuple_capacity_per_checker_cycle':1/(g+1),
                     'normal_service_cycles_model':g+1,
                     'MOD32_materialization_clean_CHECK_eligible':L<=min(exact_clean32_maxL(K)),
                     'alarm_axis_response_cycles_model':3,
                     'alarm_data_response_cycles_min_model':4,
                     'alarm_data_response_cycles_max_model':g+3,
                     'alarm_engine_next_accept_worst_cycles_model':g+4})
    return {'g':g,'name':name,'K':K,'K_sha256':hashlib.sha256(json.dumps(K,separators=(',',':')).encode()).hexdigest(),
            'h3_minors':validate_code(K),'codewords_per_group':n,
            'source_CHECK_bits':checksum_source,
            'sum_CHECK_source_bits':sum(checksum_source),
            'logical_CHECK_count_overhead':3/g,
            'packed_CHECK_weight_bits_over_DATA_weight_bits':sum(checksum_source)/(8*g),
            'signed_INT8_safe_base128_limb_count_by_CHECK':[limbs_for_row(row) for row in K],
            'largest_power_of_two_L_fitting_declared_32bit_CHECK_accumulators':max32,
            'max_absolute_coefficient':max(abs(c) for row in K for c in row),
            'exact_clean_INT32_max_terms_by_CHECK':exact_clean32_maxL(K),
            'exact_clean_INT32_max_terms_all_CHECK':min(exact_clean32_maxL(K)),
            'raw32_contract':raw_regime(K,'raw32'),
            'preserve_raw_limbs_contract':raw_regime(K,'preserve_raw_limbs'),
            'naive_parallel_normal_constant_cmul_count_nonunit':data_muls,
            'naive_parallel_normal_cmul_NAF_adders':mul_add,
            'naive_parallel_normal_total_addsub_operators':normal_naive_adders,
            'naive_parallel_alarm_constant_cmul_NAF_adders':alarm_parallel_mul_add,
            'parallel_alarm_candidate_comparators':2*g,
            'sequential_alarm_ROM_bits_naive_sign_magnitude':2*g*(max(abs(c) for row in K[1:] for c in row).bit_length()+1),
            'sequential_alarm_candidate_count_data_only':g,
            'sequential_normal_accumulator_count':3,
            'validation':qualify_decoder(K),'L_profiles':perL,
            'cost_scope':'operator counts/bitwidth/service model only, no synthesis or achieved clock'}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--candidates',type=Path,default=ROOT/'coefficients/candidates.json');ap.add_argument('--out',type=Path,default=ROOT/'hardware')
    args=ap.parse_args();args.out.mkdir(exist_ok=True,parents=True)
    records=json.loads(args.candidates.read_text())['candidates'];results=[]
    for rec in records:
        g=rec['g']
        if g>1:results.append(model([[1]*g,list(range(1,g+1)),[i*i for i in range(1,g+1)]],'moment'))
        compact=model(rec['K'],'compact_permutation')
        assert compact['source_CHECK_bits']==rec['source_check_bits']
        assert compact['signed_INT8_safe_base128_limb_count_by_CHECK']==rec['signed_INT8_safe_base128_limbs']
        assert compact['exact_clean_INT32_max_terms_all_CHECK']==rec['min_max_terms_signed_INT32_all_CHECK']
        results.append(compact)
    artifact={'schema':'pim_SECDED_decoder_cost_v1','date':'2026-11-04','synthesis_run':False,
              'tools':{'yosys':False,'iverilog':False,'verilator':False},
              'notes':['Any3 H-column independence proves unknown1symbolcorrection and any2detection including CHECKerrors.',
                       'Every cycle count is a declared microarchitecture MODEL, not RTL calibration.',
                       'CSD/NAF operatorcounts omitCSE,signlogic,muxes,registers,interconnect and control.',
                       'CHECKlimbs usebase128 withlowdigits0..127 andtop signed8. Exactreconstructionandcarrycostnotfree; safescheme notgloballyminimallimbcount.',
                       'grouptail uses prefixcolumns; physicalcapacity/owner mapping is a separate proof.'],
              'records':results}
    (args.out/'decoder_cost.json').write_text(json.dumps(artifact,indent=2)+'\n')
    fields=['g','name','source_CHECK_bits','sum_CHECK_source_bits','packed_CHECK_weight_bits_over_DATA_weight_bits','signed_INT8_safe_base128_limb_count_by_CHECK','largest_power_of_two_L_fitting_declared_32bit_CHECK_accumulators','max_absolute_coefficient','naive_parallel_normal_cmul_NAF_adders','naive_parallel_normal_total_addsub_operators','parallel_alarm_candidate_comparators','sequential_alarm_candidate_count_data_only']
    with (args.out/'decoder_cost.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fields);w.writeheader();w.writerows({k:r[k] for k in fields} for r in results)
    print(json.dumps({'status':'PASS_EXACT_MODEL','records':len(results),'single_cases':sum(r['validation']['singleton_cases'] for r in results),'double_cases':sum(r['validation']['two_symbol_cases'] for r in results),'synthesized':False}))


if __name__=='__main__':main()
