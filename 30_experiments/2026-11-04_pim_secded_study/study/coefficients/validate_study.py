#!/usr/bin/env python3
"""Exact integer SECDED coefficient audit and deterministic decoder controls.
No gem5/native hardware, Monte Carlo reliability rate, or synthesized area.
"""
from __future__ import annotations
import hashlib,itertools,json,math,random,time
from pathlib import Path

ROOT=Path(__file__).resolve().parent
GS=[1,4,5,8,13,16,29,32,61]
LS=[1,4,16,64,128,256,512,1024,2048,4096]

def digest(v):return hashlib.sha256(json.dumps(v,separators=(',',':')).encode()).hexdigest()
def bits(lo,hi):
 b=1
 while lo<-(1<<(b-1)) or hi>=(1<<(b-1)):b+=1
 return b

def csd(n):
 n=abs(n);digits=[]
 while n:
  if n&1:
   d=2-(n&3);digits.append(d);n-=d
  else:digits.append(0)
  n//=2
 return digits

def det3(a,b,c):
 return a[0]*(b[1]*c[2]-b[2]*c[1])-b[0]*(a[1]*c[2]-a[2]*c[1])+c[0]*(a[1]*b[2]-a[2]*b[1])

def Hcols(K):
 return list(zip(*K))+[(-1,0,0),(0,-1,0),(0,0,-1)]

def validate_structure(K):
 cols=Hcols(K);g=len(K[0]);count=0;minabs=None
 # Direct augmented H check; not merely the K-only Vandermonde condition.
 for a,b,c in itertools.combinations(cols,3):
  d=det3(a,b,c)
  assert d!=0,'dependent three augmented columns'
  count+=1;minabs=abs(d) if minabs is None else min(minabs,abs(d))
 # Independent superregular rectangular K characterization.
 assert all(v for col in zip(*K) for v in col)
 pair_count=0;triple_count=0
 for i,j in itertools.combinations(range(g),2):
  for a,b in itertools.combinations(range(3),2):
   assert K[a][i]*K[b][j]!=K[a][j]*K[b][i]
   pair_count+=1
 for i,j,k in itertools.combinations(range(g),3):
  assert det3(tuple(K[a][i] for a in range(3)),tuple(K[a][j] for a in range(3)),tuple(K[a][k] for a in range(3)))
  triple_count+=1
 assert count==math.comb(g+3,3)
 return dict(augmented_H_exact_3column_minors=count,min_abs_3det=minabs,
             independent_K_nonzero_entries=3*g,independent_projected_pair_minors=pair_count,
             independent_K_triple_minors=triple_count,status='PASS_CODE_STRUCTURE_ONLY')

def describe(K,name):
 g=len(K[0]);ranges=[]
 for row in K:
  lo=sum(k*(-128 if k>0 else 127) for k in row)
  hi=sum(k*(127 if k>0 else -128) for k in row)
  nz=[sum(d!=0 for d in csd(k)) for k in row]
  binaries=[abs(k).bit_count() for k in row]
  prod=[lo*(-128),lo*127,hi*(-128),hi*127]
  ranges.append(dict(source_min=lo,source_max=hi,source_bits=bits(lo,hi),coefficient_abs_sum=sum(map(abs,row)),
      coefficient_abs_max=max(map(abs,row)),signed_coefficient_sum=sum(row),
      CSD_nonzero_terms=sum(nz),CSD_extra_addsub_ops=sum(max(0,n-1) for n in nz),
      binary_extra_add_ops=sum(max(0,n-1) for n in binaries),
      shifted_or_negated_unit_terms=sum(n==1 for n in nz),
      clean_product_min=min(prod),clean_product_max=max(prod),
      max_terms_signed_INT32=min(((2**31-1)//max(prod) if max(prod)>0 else 2**63),((2**31)//(-min(prod)) if min(prod)<0 else 2**63))))
 src=[r['source_bits'] for r in ranges];m=g//2
 raw32_syndrome=[]
 for row in K:
  lo=sum(k*(-2**31 if k>0 else 2**31-1) for k in row)-(2**31-1)
  hi=sum(k*(2**31-1 if k>0 else -2**31) for k in row)+2**31
  raw32_syndrome.append(dict(min=lo,max=hi,bits=bits(lo,hi)))
 l1_lb=m*(m+1) if g%2==0 else (m+1)**2
 weighted_bits_lb=(255*l1_lb).bit_length()
 rbits=sum(src);bpad=sum(8*((b+7)//8) for b in src)
 windows=[]
 for L in LS:
  clean=[bits(r['clean_product_min']*L,r['clean_product_max']*L) for r in ranges]
  declared=[b+8+(L-1).bit_length() for b in src]
  data_clean=bits(-16256*L,16384*L)
  sym=[16+(L-1).bit_length()]*g+declared
  windows.append(dict(L=L,clean_tight_DATA_bits=data_clean,clean_tight_CHECK_bits=clean,
     conservative_declared_DATA_bits=sym[0],conservative_declared_CHECK_bits=declared,
     conservative_capture_bits=sum(sym)))
 return dict(name=name,g=g,r=3,t=1,detect_up_to_symbols=2,K=K,matrix_sha256=digest(K),
     structure=validate_structure(K),rows=ranges,source_check_bits=src,
     root_conservative_CHECK_bits=[b+20 for b in src],source_check_total_bits=rbits,
     logical_role_overhead_percent=300/g,packed_R_to_W_percent=100*rbits/(8*g),
     byte_padded_R_to_W_percent=100*bpad/(8*g),
     R_for_4096square_MiB_ideal_divisible_groups=16*rbits/(8*g),
     group_tail_note='g not dividing4096 needs actual tail code/group accounting; ideal fraction not exact total bytes',
     max_source_native_INT16_representable=max(src)<=16,
     raw32_materialized_syndrome_bounds=raw32_syndrome,
     raw32_materialization_condition='all healthy DATA and CHECK checkpoint values fit signed32; any limb reconstruction and narrowing is explicitly defined and validated; syndrome arithmetic exact and widened',
     byte_storage_limbs=[(b+7)//8 for b in src],
     signed_INT8_safe_base128_limbs=[max(1,(b-1+6)//7) for b in src],
     min_max_terms_signed_INT32_all_CHECK=min(r['max_terms_signed_INT32'] for r in ranges),
     limb_note='byte_storage_limbs is storage only; base128 signed-INT8-safe n=ceil((b-1)/7) lowdigits0..127 highdigit-128..127; actual lowering/reconstruction/scheduling costs separate',
     first_row_is_all1=all(k==1 for k in K[0]),
     weighted_rows_lower_bound=dict(condition='K0i=1 and exact integer SECDED including CHECK faults',
       minimum_max_abs_coefficient=(g+1)//2,minimum_row_L1=l1_lb,minimum_source_bits=weighted_bits_lb,
       achieves_height_L1_and_bits=all(r['coefficient_abs_max']==(g+1)//2 and r['coefficient_abs_sum']==l1_lb and r['source_bits']==weighted_bits_lb for r in ranges[1:])),
     windows=windows)

def encode(K,d):return d+[sum(k*v for k,v in zip(row,d)) for row in K]
def synd(K,v):
 g=len(K[0]);return tuple(sum(k*v[i] for i,k in enumerate(row))-v[g+a] for a,row in enumerate(K))
def decode(K,v):
 g=len(K[0]);s=synd(K,v)
 if s==(0,0,0):return 'PASS',v,0,None
 # Direct CHECK-only coordinate cases first; first DATA coefficient is1.
 if sum(x!=0 for x in s)==1:
  a=next(i for i,x in enumerate(s) if x);out=v.copy();out[g+a]+=s[a]
  assert synd(K,out)==(0,0,0)
  return 'CORRECTED',out,1,g+a
 if s[0]:
  e=s[0]
  for j in range(g):
   if s[1]==K[1][j]*e and s[2]==K[2][j]*e:
    out=v.copy();out[j]-=e
    assert synd(K,out)==(0,0,0)
    return 'CORRECTED',out,j+1,j
 return 'DUE',v,g,None

def bitflip(v,width,bit):
 raw=(v&((1<<width)-1))^(1<<bit)
 return raw-(1<<width) if raw&(1<<(width-1)) else raw

def decoder_controls(K):
 g=len(K[0]);n=g+3;rng=random.Random(200000+g)
 clean=encode(K,[rng.randint(-10000,10000) for _ in range(g)])
 assert decode(K,clean)[0]=='PASS'
 amps=[-131071,-257,-1,1,257,131071]
 single=double=bit_single=bit_double=0
 for i in range(n):
  for e in amps:
   raw=clean.copy();raw[i]+=e;s,out,_,j=decode(K,raw)
   assert s=='CORRECTED' and out==clean and j==i
   single+=1
 for i,j in itertools.combinations(range(n),2):
  for e in amps:
   for f in amps:
    raw=clean.copy();raw[i]+=e;raw[j]+=f;s,out,_,_=decode(K,raw)
    assert s=='DUE' and out==raw
    double+=1
 src=[bits(sum(k*(-128 if k>0 else 127) for k in row),sum(k*(127 if k>0 else -128) for k in row)) for row in K]
 # Literal full-word signed bitflips, including sign/high bits, coherent MAC values.
 for L in [1,4,16,64,4096]:
  x=[rng.randint(-128,127) for _ in range(L)]
  data=[sum(rng.randint(-128,127)*v for v in x) for _ in range(g)]
  clean=encode(K,data);widths=[16+(L-1).bit_length()]*g+[b+8+(L-1).bit_length() for b in src]
  assert all(-(1<<(w-1))<=v<(1<<(w-1)) for v,w in zip(clean,widths))
  for i in range(n):
   for bit in range(widths[i]):
    raw=clean.copy();raw[i]=bitflip(raw[i],widths[i],bit);s,out,_,j=decode(K,raw)
    assert s=='CORRECTED' and out==clean and i==j
    bit_single+=1
  for i,j in itertools.combinations(range(n),2):
   for b1 in sorted(set([0,widths[i]//2,widths[i]-1])):
    for b2 in sorted(set([0,widths[j]//2,widths[j]-1])):
     raw=clean.copy();raw[i]=bitflip(raw[i],widths[i],b1);raw[j]=bitflip(raw[j],widths[j],b2)
     s,out,_,_=decode(K,raw);assert s=='DUE' and out==raw
     bit_double+=1
 # Required negative control: 3symbol errors can masquerade as one, even r3.
 clean=[0]*(g+3);raw=clean.copy();raw[0]=1;raw[g]=1;raw[g+1]=K[1][0]
 status,out,steps,role=decode(K,raw)
 assert status=='CORRECTED' and out!=clean and synd(K,out)==(0,0,0)
 witness=dict(raw=raw,published=out,status=status,changed_role=role,
       corrupted_symbols_before=3,scope='outside SECDED envelope; proof prevents only up to2 symbol errors')
 return dict(status='PASS_DETERMINISTIC_DECODER_CONTROLS',singleton_error_amplitude_cases=single,
  double_error_amplitude_cases=double,finite_width_single_bit_cases=bit_single,
  finite_width_two_symbol_bit_cases=bit_double,three_error_miscorrection_witness=witness,
  native_RTL_or_timing=False)

def modular_parabola(g):
 def prime(n):return n>=2 and all(n%d for d in range(2,math.isqrt(n)+1))
 p=2*g+1
 while not prime(p):p+=1
 a=list(range(1,g+1));center=lambda x:x if x<=p//2 else x-p
 K=[[1]*g,a,[center((i*i)%p) for i in a]]
 return K,p

if __name__=='__main__':
 start=time.perf_counter();search=json.loads((ROOT/'permutation_search.json').read_text())
 picks={r['g']:r for r in search if r['steps_or_negative_conflicts']>0}
 candidates=[]
 for g in GS:
  if g==1:K=[[1],[1],[1]];family='unit_first_compact_g1';search_meta=None
  else:
   r=picks[g];K=[[1]*g,r['x'],r['y']];family='unit_first_minimum_height_permutation';search_meta={k:r[k] for k in ['B','seed','steps_or_negative_conflicts']}
  c=describe(K,family);c['search']=search_meta;c['decoder_controls']=decoder_controls(K)
  moment=describe([[1]*g,list(range(1,g+1)),[i*i for i in range(1,g+1)]],'positive_moment_reference')
  mod,p=modular_parabola(g);mod=describe(mod,'modular_parabola_OFFLINE_design_exact_integer_runtime');mod['offline_design_prime']=p
  c['references']={'moment':moment,'modular_parabola':mod}
  candidates.append(c)
  print(json.dumps({'g':g,'K':K if g<=8 else 'seeJSON','source_bits':c['source_check_bits'],'moment_source_bits':moment['source_check_bits'],'minors':c['structure']['augmented_H_exact_3column_minors'],'controls':{k:v for k,v in c['decoder_controls'].items() if isinstance(v,int)},'min_source_bound':c['weighted_rows_lower_bound']},ensure_ascii=False),flush=True)
 result=dict(schema='pim_exact_integer_SECDED_coefficients_v1',date='2026-11-04',status='PASS_STATIC_AND_DETERMINISTIC_SOFTWARE_CONTROLS',
  scope='candidate integercode/width/decoder proof only; not permanentlane mapping, hardware synthesis or workload reliability',
  theory=dict(H='[K|-I3]',criterion='every3augmentedcolumns linearlyindependent overQ',guarantee='any1unknown integer DATA/CHECK symbol correction and any2symbol errors rejection with singleton-onlydecoder',
     weighted_row_lower_bound='if K0i=1, other rows need g distinct nonzero integer coefficients; L1min m(m+1) for g2m, (m+1)^2 for g2m+1; sourcewidth b≥ceil(log2(255L1+1))',
     non_claim='firstrow1 subset bounds are not global circuit-area optimality; search success not reliabilityprobability'),
  candidates=candidates,seconds=time.perf_counter()-start)
 (ROOT/'candidates.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'total_seconds':result['seconds'],'path':str(ROOT/'candidates.json')}))
