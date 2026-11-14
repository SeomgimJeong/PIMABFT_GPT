import assert from 'node:assert/strict';
const N=60,K=8;
const groups=[[1,[1,2,3,4,5,6,7,8]],[2,[1,3,5,7]],[3,[1,2,4,8]],[4,[1,3,5,7]],[5,[1,2,4,8]],[6,[1]],[7,[1,2,4]],[8,[1,3]]];
const C=[];for(const [a,bs]of groups)for(const b of bs){C.push([BigInt(a),BigInt(b)],[BigInt(a),BigInt(-b)]);}
assert.equal(C.length,N);
let seed=987654321;function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed;}
function floorDiv(a,b){let q=a/b,r=a%b;if(r<0n){q--;r+=b;}return[q,r];}
function split(r){const[h]=floorDiv(r+128n,256n),l=r-256n*h;assert(l>=-128n&&l<=127n&&h>=-128n&&h<=127n);return[l,h];}
function mkCase(){
 const W=Array.from({length:N},()=>Array.from({length:K},()=>BigInt((rnd()&255)-128)));
 const X=Array.from({length:K},()=>BigInt((rnd()&255)-128));
 const S=Array.from({length:N},()=>BigInt(rnd()&255));S[0]=0n;S[1]=17n;S[2]=255n;
 const q=W.map((w,i)=>S[i]===0n?0n:w.reduce((s,v,j)=>s+v*X[j],0n));
 const R=[[],[]];for(let k=0;k<2;k++)for(let j=0;j<K;j++)R[k][j]=W.reduce((s,w,i)=>s+(S[i]===0n?0n:C[i][k]*w[j]),0n);
 const aq=[];for(let k=0;k<2;k++){let lo=0n,hi=0n;for(let j=0;j<K;j++){const[l,h]=split(R[k][j]);lo+=l*X[j];hi+=h*X[j];}aq.push(lo,hi);}
 const cs=[1n,17n,239n,255n],scales=S.concat(cs),truth=q.concat(aq).map((v,i)=>v*scales[i]);
 assert(truth.every(v=>v>=-2147483648n&&v<=2147483647n));
 return{scales,truth};
}
function decode(observed,scales){
 const norm=observed.map((v,i)=>scales[i]===0n?[0n,v]:floorDiv(v,scales[i]));
 const q=norm.map(v=>v[0]),r=norm.map(v=>v[1]);
 const z0=q[60]+256n*q[61],z1=q[62]+256n*q[63];
 const s0=q.slice(0,N).reduce((s,v,i)=>s+C[i][0]*v,0n)-z0;
 const s1=q.slice(0,N).reduce((s,v,i)=>s+C[i][1]*v,0n)-z1;
 let loc=-1;
 if(s0!==0n&&s1!==0n){
  for(let i=0;i<N;i++)if(s0*C[i][1]===s1*C[i][0]&&s0%C[i][0]===0n){assert.equal(loc,-1);loc=i;}
  assert(loc>=0);q[loc]-=s0/C[loc][0];
 }
 return{data:q.slice(0,N).map((v,i)=>v*scales[i]),nonzeroRemainder:r.some(v=>v!==0n),s0,s1,loc};
}
let checks=0,remainderOnly=0;
for(let trial=0;trial<20;trial++){
 const{scales,truth}=mkCase();
 assert.deepEqual(decode(truth,scales).data,truth.slice(0,N));
 for(let lane=0;lane<64;lane++){
  const replacements=[-2147483648n,2147483647n,0n,BigInt(rnd()|0),truth[lane]+1n];
  for(let b=0;b<32;b++)replacements.push(BigInt.asIntN(32,BigInt.asUintN(32,truth[lane])^(1n<<BigInt(b))));
  for(const value of replacements){
   if(value<-2147483648n||value>2147483647n)continue;
   const seen=truth.slice();seen[lane]=value;
   const out=decode(seen,scales);
   assert.deepEqual(out.data,truth.slice(0,N));checks++;
   if(lane<N&&value!==truth[lane]&&out.s0===0n&&out.s1===0n)remainderOnly++;
  }
 }
}
// Two normal dot products can have identical scaled outputs but different unscaled outputs.
const nonconstantScaleCounterexample={scales:[1,2],termsA:[2,0],termsB:[0,1],scaledA:2,scaledB:2,unscaledA:2,unscaledB:1};
assert.equal(nonconstantScaleCounterexample.scaledA,nonconstantScaleCounterexample.scaledB);
assert.notEqual(nonconstantScaleCounterexample.unscaledA,nonconstantScaleCounterexample.unscaledB);
console.log(JSON.stringify({K,coefficientPairs:C.length,cases:20,arbitraryReplacementAndBitflipChecks:checks,remainderOnlyFaults:remainderOnly,status:'PASS',nonconstantScaleCounterexample}));

