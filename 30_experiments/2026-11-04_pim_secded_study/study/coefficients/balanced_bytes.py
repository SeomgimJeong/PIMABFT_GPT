#!/usr/bin/env python3
"""Validate balanced base256 signed-INT8 source lowering on actual R ranges.
Additive alternative to the preserved base128 baseline; no native execution.
"""
from pathlib import Path
import hashlib,json,random,time

ROOT=Path(__file__).resolve().parent

def bitwidth(lo,hi):
 b=1
 while lo<-(1<<(b-1)) or hi>=(1<<(b-1)):b+=1
 return b

def representable(n):
 weight=sum(256**j for j in range(n))
 return -128*weight,127*weight

def choose_n(lo,hi):
 n=1
 while True:
  a,b=representable(n)
  if a<=lo and hi<=b:return n
  n+=1

def decompose(v,n):
 ds=[];q=v
 for j in range(n-1):
  low=((q+128)%256)-128;ds.append(low);q=(q-low)//256
 ds.append(q)
 assert all(-128<=d<=127 for d in ds)
 assert sum(d*256**j for j,d in enumerate(ds))==v
 return ds

def descriptor(lo,hi):
 n=choose_n(lo,hi);rep=representable(n);weight=sum(256**j for j in range(n))
 rawlo=-2**31*weight;rawhi=(2**31-1)*weight
 return dict(radix=256,n=n,actual_R_min=lo,actual_R_max=hi,representation_min=rep[0],representation_max=rep[1],
   representable_all_signed8_digits=True,raw_MAC32_unbounded_reconstruction_min=rawlo,
   raw_MAC32_unbounded_reconstruction_max=rawhi,raw_MAC32_unbounded_reconstruction_bits=bitwidth(rawlo,rawhi))

def main():
 start=time.perf_counter();source=ROOT/'candidates.json';data=json.loads(source.read_text());orig_hash=hashlib.sha256(source.read_bytes()).hexdigest()
 results=[];allcases=0
 # Exhaust each integer in compact source extrema, not a random sample.
 for candidate in data['candidates']:
  g=candidate['g'];records=[]
  for a,r in enumerate(candidate['rows']):
   z=descriptor(r['source_min'],r['source_max']);n=z['n'];lo=[128]*n;hi=[-129]*n;cases=0
   for v in range(r['source_min'],r['source_max']+1):
    ds=decompose(v,n)
    for j,d in enumerate(ds):lo[j]=min(lo[j],d);hi[j]=max(hi[j],d)
    cases+=1
   # Verify source term multiplication with representative x extrema and signs.
   product_cases=0
   for v in sorted(set([r['source_min'],r['source_max'],-1,0,1])):
    if r['source_min']<=v<=r['source_max']:
     ds=decompose(v,n)
     for x in [-128,-127,-1,0,1,126,127]:
      assert sum(d*x*256**j for j,d in enumerate(ds))==v*x
      product_cases+=1
   z.update(check_role=a,exhaustive_values_checked=cases,limb_min=lo,limb_max=hi,
      exact_product_controls=product_cases,baseline_base128_n=candidate['signed_INT8_safe_base128_limbs'][a])
   records.append(z);allcases+=cases
  result=dict(g=g,status='PASS_EXHAUSTIVE_INTEGER_R_RANGE',roles=records,
    compact_base128_limbs=candidate['signed_INT8_safe_base128_limbs'],compact_balanced_base256_limbs=[z['n'] for z in records],
    common_bank_phase_multiplier_proposal=max(z['n'] for z in records),
    physical_owner_rule='all limbs of a logical CHECK role retain the same physical lane owner; actual bank schedule separately validated')
  candidate['signed_INT8_balanced_base256']=result
  # Extend references as analytical alternatives, without calling them exhaustively tested here.
  for ref in candidate['references'].values():
   ref['signed_INT8_balanced_base256_analytic']=[descriptor(r['source_min'],r['source_max']) for r in ref['rows']]
  results.append(result)
 # Boundary negative controls: signed16 FULL word is not always 2 balanced bytes.
 assert choose_n(-32768,32767)==3
 assert choose_n(-32896,32639)==2
 assert choose_n(-32897,32639)==3 and choose_n(-32896,32640)==3
 # Each standard32-bit limb accumulator is healthy-safe for N4096 at signed8x8.
 assert -16256*4096>=-2**31 and 16384*4096<=2**31-1
 # Explicit32-bit final materialization preserves healthy result only while true CHECK fits.
 modcases=0
 rng=random.Random(20261104)
 for c in data['candidates']:
  safe=min(4096,c['min_max_terms_signed_INT32_all_CHECK'])
  for r in c['rows']:
   n=choose_n(r['source_min'],r['source_max'])
   for _ in range(64):
    terms=[rng.randint(r['source_min'],r['source_max']) for _ in range(safe)]
    xs=[rng.randint(-128,127) for _ in range(safe)]
    partial=[sum(decompose(v,n)[j]*x for v,x in zip(terms,xs)) for j in range(n)]
    assembled=sum(v*256**j for j,v in enumerate(partial));want=sum(v*x for v,x in zip(terms,xs))
    assert assembled==want and -2**31<=want<=2**31-1
    masked=assembled&0xffffffff;word=masked-2**32 if masked&2**31 else masked
    assert word==want;modcases+=1
 receipt=dict(schema='pim_balanced_signed_byte_lowering_v1',date='2026-11-04',status='PASS_EXHAUSTIVE_SOURCE_RANGES_AND_ARITHMETIC_CONTROLS',
   total_source_integers_checked=allcases,healthy_final_signed32_materialization_cases=modcases,
   source_candidates_sha256_before_extension=orig_hash,
   proof='n signed8 base256 digits span everyinteger [-128sum256^j,127sum256^j]; centered remainder recurses uniquely; n minimal for declared actualR range',
   baseline_preserved='base128 source-bits-safe route remains originalbaseline, balancedbase256 is separate optimizedproposal',
   limitations='no native MAC lowering, command broadcast, reset/owner/capture timing or hardware area validation',
   raw_reconstruction_note='2base256 arbitraryMAC32 limbs need41bits;3need49bits; explicit narrowing requires healthy exactCHECKfit32 and a definedcontract',
   boundary_controls='fullsigned16[-32768,32767]doesnotfit2balancedbytes; actualg29ranges do',
   variants=results,seconds=time.perf_counter()-start)
 (ROOT/'balanced_bytes_validation.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
 tmp=source.with_suffix('.json.tmp');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');tmp.replace(source)
 print(json.dumps({'source_integers':allcases,'materialization_cases':modcases,'seconds':receipt['seconds'],'limbs':[(r['g'],r['compact_balanced_base256_limbs']) for r in results]},ensure_ascii=False))

if __name__=='__main__':main()
