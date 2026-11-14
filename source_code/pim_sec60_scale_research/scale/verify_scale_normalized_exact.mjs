import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

// Deterministic arithmetic validation. This does not synthesize or time hardware.
const anchors = [
  ...[1,2,3,4,5,6,7,8].map(b=>[1,b]),
  ...[1,3,5,7].map(b=>[2,b]),
  ...[1,2,4,8].map(b=>[3,b]),
  ...[1,3,5,7].map(b=>[4,b]),
  ...[1,2,4,8].map(b=>[5,b]),
  [6,1], ...[1,2,4].map(b=>[7,b]), ...[1,3].map(b=>[8,b]),
];
const coefficients=anchors.flatMap(([a,b])=>[[a,b],[a,-b]]);
assert.equal(coefficients.length,60);
assert.equal(coefficients.reduce((s,c)=>s+c[0],0),214);
assert.equal(coefficients.reduce((s,c)=>s+Math.abs(c[1]),0),220);
for(let i=0;i<60;i++)for(let j=0;j<i;j++)
  assert.notEqual(coefficients[i][0]*coefficients[j][1],coefficients[i][1]*coefficients[j][0]);

let seed=0x15032026;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed;}
function int8(){return (rand()>>>24)-128;}
function int32(){return rand()|0;}
function dot(a,b){let s=0;for(let j=0;j<a.length;j++)s+=a[j]*b[j];return s;}
function in32(v){return Number.isInteger(v)&&v>=-2147483648&&v<=2147483647;}
function split(r){const hi=Math.floor((r+128)/256),lo=r-256*hi;assert(lo>=-128&&lo<=127&&hi>=-128&&hi<=127);return [lo,hi];}
const scaleMeta=Array.from({length:256},(_,s)=>{
  if(!s)return {shift:0,inverse:0};
  let shift=0,odd=s;while((odd&1)===0){odd>>=1;shift++;}
  let inverse=1;for(let k=0;k<5;k++)inverse=Math.imul(inverse,2-Math.imul(odd,inverse));
  assert.equal(Math.imul(odd,inverse),1);
  return {shift,inverse:inverse>>>0};
});

function fixture(L,kind){
  const x=Array.from({length:L},()=>kind==='positive_extreme'?-128:kind==='negative_extreme'?127:int8());
  const W=Array.from({length:60},()=>Array.from({length:L},()=>kind.includes('extreme')?-128:int8()));
  const notable=[0,1,2,3,127,128,254,255];
  const scales=Array.from({length:60},(_,i)=>kind==='all_zero_data'?0:kind==='one_active'?(i===17?255:0):kind==='all_unity'?1:kind.includes('extreme')?255:(i<notable.length?notable[i]:(rand()>>>24)));
  const checkScales=kind.includes('extreme')?[255,255,255,255]:[1,2,127,255].map((v,i)=>kind==='random_checks'?(rand()%255)+1:v);
  scales.push(...checkScales);
  const R=Array.from({length:2},()=>Array(L).fill(0));
  for(let i=0;i<60;i++)if(scales[i])for(let j=0;j<L;j++)for(let k=0;k<2;k++)R[k][j]+=coefficients[i][k]*W[i][j];
  const limbs=[];
  for(let k=0;k<2;k++){const lo=[],hi=[];for(const r of R[k]){const d=split(r);lo.push(d[0]);hi.push(d[1]);}limbs.push(lo,hi);}
  const cleanUnscaled=W.map((row,i)=>scales[i]?dot(row,x):0).concat(limbs.map(row=>dot(row,x)));
  const clean=cleanUnscaled.map((v,i)=>v*scales[i]);
  clean.forEach(v=>assert(in32(v),'normal physical overflow'));
  for(let k=0;k<2;k++)assert.equal(
    cleanUnscaled[60+2*k]+256*cleanUnscaled[61+2*k],
    cleanUnscaled.slice(0,60).reduce((s,v,i)=>s+coefficients[i][k]*v,0));
  return {L,kind,scales,clean,cleanUnscaled};
}

function decode(received,scales,mode='divide',L=8){
  const q=[],remainder=[];
  const width=Math.floor(Math.log2(16384*L))+2;
  for(let i=0;i<64;i++){
    if(scales[i]===0){assert(i<60);q.push(0);remainder.push(received[i]);}
    else {
      const meta=scaleMeta[scales[i]];
      let v;
      if(mode==='divide')v=Math.floor(received[i]/scales[i]);
      else {
        const product=Math.imul(received[i]>>meta.shift,meta.inverse);
        const signShift=mode==='inverse_full'?meta.shift:32-width;
        v=(product<<signShift)>>signShift;
      }
      q.push(v);remainder.push(received[i]-scales[i]*v);
    }
  }
  const synd=[0,1].map(k=>q.slice(0,60).reduce((s,v,i)=>s+coefficients[i][k]*v,0)-q[60+2*k]-256*q[61+2*k]);
  let kind='zero_syndrome',patched=-1;
  if(synd[0]!==0&&synd[1]!==0){
    const matches=[];
    for(let i=0;i<60;i++)if(scales[i]!==0&&synd[0]*coefficients[i][1]===synd[1]*coefficients[i][0]&&synd[0]%coefficients[i][0]===0)matches.push(i);
    assert.equal(matches.length,1,'not a unique single DATA error');
    patched=matches[0];q[patched]-=synd[0]/coefficients[patched][0];kind='data_quotient';
  } else if(synd[0]!==0||synd[1]!==0)kind='checksum_quotient';
  return {data:q.slice(0,60).map((v,i)=>v*scales[i]),q,remainder,kind,patched};
}

const counts={fixtures:0,cases:0,changedQuotientData:0,remainderOnlyData:0,zeroScaleData:0,checksumFault:0};
const byL={};
const firstExamples={};
function runCase(f,lane,replacement){
  if(!in32(replacement)||replacement===f.clean[lane])return;
  const received=f.clean.slice();received[lane]=replacement;
  const out=decode(received,f.scales,'divide',f.L);
  assert.deepEqual(out.data,f.clean.slice(0,60));
  for(const mode of ['inverse_full','inverse_narrow'])assert.deepEqual(decode(received,f.scales,mode,f.L).data,f.clean.slice(0,60),mode);
  counts.cases++;byL[f.L].cases++;
  let kind;
  if(lane>=60)kind='checksumFault';
  else if(f.scales[lane]===0)kind='zeroScaleData';
  else if(Math.floor(replacement/f.scales[lane])===f.cleanUnscaled[lane])kind='remainderOnlyData';
  else kind='changedQuotientData';
  counts[kind]++;
  if(!(kind in firstExamples))firstExamples[kind]={L:f.L,lane,scale:f.scales[lane],clean:f.clean[lane],received:replacement,decoder:out.kind};
}

for(const L of [8,16,32,64,128,256,512]){
  byL[L]={fixtures:0,cases:0};
  for(const kind of ['mixed_scales','random_checks','positive_extreme','negative_extreme','all_zero_data','one_active','all_unity']){
    const f=fixture(L,kind);counts.fixtures++;byL[L].fixtures++;
    for(const mode of ['divide','inverse_full','inverse_narrow'])assert.deepEqual(decode(f.clean,f.scales,mode,f.L).data,f.clean.slice(0,60));
    for(let lane=0;lane<64;lane++){
      const v=f.clean[lane],s=f.scales[lane];
      const choices=[-2147483648,2147483647,0,-1,1,v-1,v+1,v-s,v+s,v-2*s,v+2*s];
      for(let b=0;b<32;b++)choices.push((v^(1<<b))|0);
      for(let a=0;a<32;a++)for(let b=0;b<a;b++)choices.push((v^(1<<a)^(1<<b))|0);
      for(let j=0;j<128;j++)choices.push(int32());
      for(const replacement of new Set(choices))runCase(f,lane,replacement);
    }
  }
}

// A minimal counterexample showing why normalization after mixed scales is invalid.
const mixedScaleCounterexample={weights:[1,1],activation:[1,1],scales:[1,2],scaledSum:3,unscaledSum:2};
assert.notEqual(Math.floor(mixedScaleCounterexample.scaledSum/1),mixedScaleCounterexample.unscaledSum);
assert.notEqual(Math.floor(mixedScaleCounterexample.scaledSum/2),mixedScaleCounterexample.unscaledSum);

const result={status:'PASS',scope:'Arithmetic end-to-end signed INT8 W/x, UINT8 lane scales, 60 DATA + 4 physical checksum outputs, one arbitrary output replacement per test.',proof:'Full arbitrary replacement guarantee follows from the accompanying proof; the finite tests are validation, not exhaustive enumeration of every INT32 replacement.',decoderModes:['Euclidean division','full-width power-of-two modular inverse','bounded-width power-of-two modular inverse'],decoderEvaluations:3*counts.cases,counts,byL,firstExamples,mixedScaleCounterexample,coefficientPairs:coefficients};
const outpath=path.join(path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/,'$1')),'scale_normalized_validation.json');
fs.writeFileSync(outpath,JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify({status:result.status,decoderModes:result.decoderModes,decoderEvaluations:result.decoderEvaluations,counts,byL,firstExamples,outpath},null,2));
