// Arithmetic reference; no RTL/PPA claim. See README.md for assumptions and DECODER_COMPARISON.md for inverse-free implementation options.
import fs from 'node:fs';
import assert from 'node:assert/strict';

const MIN=-2147483648, MAX=2147483647, JLO=-32896, JHI=32639;
const mod=(x,p)=>((x%p)+p)%p;
function split(v,sign=1){let l=mod(v+128,256)-128;let h=(v-l)/(256*sign);assert(l>=-128&&l<=127&&h>=-128&&h<=127);return [l,h];}
function inverse(a,p){let [u,v,r,s]=[1,0,a,p];while(s){let q=Math.floor(r/s);[r,s]=[s,r-q*s];[u,v]=[v,u-q*v];}assert.equal(r,1);return mod(u,p);}
function prime(n){if(n<2)return false;for(let d=2;d*d<=n;d++)if(n%d===0)return false;return true;}
function lower(arr,v){let l=0,r=arr.length;while(l<r){let m=(l+r)>>1;if(arr[m]<v)l=m+1;else r=m;}return l;}
function upper(arr,v){let l=0,r=arr.length;while(l<r){let m=(l+r)>>1;if(arr[m]<=v)l=m+1;else r=m;}return l;}
function config(n,k,a,b,m,p,sign=1){
  const f=Array.from({length:65536},(_,i)=>{let [l,h]=split(i+JLO);return a*l+b*h;});
  const c={n,k,a,b,m,p,f,sign,Llo:sign===1?JLO:-32640,Lhi:sign===1?JHI:32895,A:[1,256*sign,a,b,...(k===5?[0]:[])],B:[0,0,1,256,...(k===5?[m]:[])]};
  const mins=[],maxs=[],runs=[];let mh=0,xh=0;
  for(let i=0;i<f.length;i++){
   while(mins.length>mh&&f[mins.at(-1)]>=f[i])mins.pop();mins.push(i);
   while(maxs.length>xh&&f[maxs.at(-1)]<=f[i])maxs.pop();maxs.push(i);
   while(mins[mh]<=i-m)mh++;while(maxs[xh]<=i-m)xh++;
   if(i>=m-1){let lo=f[maxs[xh]]+c.Llo,hi=f[mins[mh]]+c.Lhi;if(lo<=hi)runs.push({lo,hi,h0:JLO+i-m+1});}
  }
  runs.sort((x,y)=>x.lo-y.lo||y.hi-x.hi);
  c.runs=[];let last=-Infinity;
  for(const run of runs)if(run.hi>last){c.runs.push(run);last=run.hi;}
  c.highs=c.runs.map(r=>r.hi);
  let end=-n*128*255-1;
  for(const r of c.runs){if(r.hi<=end)continue;if(r.lo>end+1)break;end=r.hi;}
  assert(end>=n*127*255,'consecutive-run coverage gap');
  c.coverageEnd=end;
  return c;
}
function minFiber(c){
 const rlo=-c.n*128*255,rhi=c.n*127*255;
 const sorted=[...c.f].sort((a,b)=>a-b);
 let best=65536,arg=rlo;
 function evalAt(r){if(r<rlo||r>rhi)return;let v=upper(sorted,r-c.Llo)-lower(sorted,r-c.Lhi);if(v<best){best=v;arg=r;}}
 evalAt(rlo);evalAt(rhi);
 for(const f of c.f)evalAt(f+c.Lhi+1);
 return {min:best,arg,rlo,rhi};
}
function pack(R,T,c){
 const run=c.runs[lower(c.highs,R)];assert(run&&run.lo<=R&&R<=run.hi);
 let h0=run.h0,H,d;
 if(c.k===5){let bottom=h0-128*c.m;let rep=bottom+mod(T-bottom,c.p);d=Math.floor((rep-h0)/c.m);H=rep-c.m*d;assert(d>=-128&&d<=127);}
 else H=h0+mod(T-h0,c.p);
 assert(H>=h0&&H<=h0+c.m-1);
 let [hl,hh]=split(H),L=R-c.a*hl-c.b*hh;
 const digits=[...split(L,c.sign),hl,hh,...(c.k===5?[d]:[])];
 assert.equal(digits.reduce((s,v,i)=>s+c.A[i]*v,0),R);
 assert.equal(mod(digits.reduce((s,v,i)=>s+c.B[i]*v,0)-T,c.p),0);
 return digits;
}
function decode(y,z,c){
 let s0=y.reduce((a,b)=>a+b,0)-z.reduce((s,v,i)=>s+c.A[i]*v,0);
 let s1=mod(y.reduce((s,v,i)=>s+(i+1)*v,0)-z.reduce((s,v,i)=>s+c.B[i]*v,0),c.p);
 if(s0===0)return {status:s1?'CHECK':'SAFE',y:[...y]};
 if(mod(s0,c.p)===0)return {status:'DUE',y:null};
 let slope=mod(s1*inverse(mod(s0,c.p),c.p),c.p);
 if(slope>=1&&slope<=c.n){let result=[...y];result[slope-1]-=s0;if(result[slope-1]<MIN||result[slope-1]>MAX)return {status:'DUE',y:null};return {status:'CORRECTED',y:result};}
 let checkSlopes=c.A.map((a,i)=>a?mod(c.B[i]*inverse(mod(a,c.p),c.p),c.p):null);
 return checkSlopes.includes(slope)?{status:'CHECK',y:[...y]}:{status:'DUE',y:null};
}
let state=0x5ec2026;
function rand(){state^=state<<13;state^=state>>>17;state^=state<<5;return state>>>0;}
function tests(c){
 assert(prime(c.p));assert(c.p<=c.m*(c.k===5?256:1));
 const fiber=minFiber(c);assert(fiber.min>=c.m);
 const slopes=[...new Set(c.A.filter(Boolean).map((a,i)=>mod(c.B[i]*inverse(mod(a,c.p),c.p),c.p)))];
 assert(slopes.every(b=>b===0||b>c.n));
 let count=0,cor=0,due=0,check=0,packCount=0;
 for(let t=0;t<100000;t++){
  let R=t<2?[fiber.rlo,fiber.rhi][t]:fiber.rlo+rand()%(fiber.rhi-fiber.rlo+1);
  pack(R,rand()%c.p,c);packCount++;
 }
 const L=4096;
 for(let fixture=0;fixture<5;fixture++){
  const y=Array(c.n).fill(0),z=Array(c.k).fill(0);
  let scales=[];
  for(let j=0;j<L;j++){
   if(j%8===0)scales=Array.from({length:c.n},()=>fixture===0?255:rand()%256);
   const x=fixture===0?(j%2?-1:1):(rand()%256-128);
   const u=Array.from({length:c.n},(_,i)=>scales[i]*(fixture===0?-128:rand()%256-128));
   const R=u.reduce((a,b)=>a+b,0),T=u.reduce((s,v,i)=>s+(i+1)*v,0);
   const ds=pack(R,T,c);packCount++;
   u.forEach((v,i)=>{y[i]+=v*x;assert(y[i]>=MIN&&y[i]<=MAX);});
   ds.forEach((v,i)=>{z[i]+=v*x;assert(z[i]>=MIN&&z[i]<=MAX);});
  }
  assert.equal(y.reduce((a,b)=>a+b,0),z.reduce((s,v,i)=>s+c.A[i]*v,0));
  assert.equal(mod(y.reduce((s,v,i)=>s+(i+1)*v,0)-z.reduce((s,v,i)=>s+c.B[i]*v,0),c.p),0);
  const gold=[...y,...z];
  for(let i=0;i<gold.length;i++){
   const vals=[MIN,MAX,0,-1,1,gold[i]+c.p,gold[i]-c.p,gold[i]+2*c.p,gold[i]-2*c.p];
   for(let b=0;b<32;b++)vals.push(gold[i]^(1<<b));
   for(let j=0;j<100;j++)vals.push(rand()|0);
   for(const v of vals){if(v<MIN||v>MAX||v===gold[i])continue;let obs=[...gold];obs[i]=v;const d=decode(obs.slice(0,c.n),obs.slice(c.n),c);count++;if(d.y)assert.deepEqual(d.y,y);if(i<c.n&&mod(v-gold[i],c.p)!==0){assert.equal(d.status,'CORRECTED');cor++;}if(d.status==='DUE')due++;if(d.status==='CHECK')check++;}
  }
 }
 return {n:c.n,k:c.k,a:c.a,b:c.b,m:c.m,p:c.p,A:c.A,B:c.B,fiber,consecutiveRunLength:c.m,consecutiveRunCoverageEnd:c.coverageEnd,slopes,packCount,arbitraryINT32FaultCases:count,guaranteedDataCorrected:cor,DUE:due,CHECK:check,positiveExceptionMagnitudes:Math.floor((2**32-1)/c.p),status:'PASS'};
}
const configs=JSON.parse(process.argv[2]||'[[59,5,60,15244,1100,281581,1],[60,4,61,15616,1074,1069,1],[59,4,59,15242,1099,1097,-1]]').map(v=>config(...v));
const results=configs.map(tests);
console.log(JSON.stringify(results,null,2));
fs.writeFileSync(new URL('results.json',import.meta.url),JSON.stringify(results,null,2));
