'use strict';
const assert=require('node:assert/strict');
const groups={1:[1,2,3,4,5,6,7,8],2:[1,3,5,7],3:[1,2,4,8],4:[1,3,5,7],5:[1,2,4,8],6:[1],7:[1,2,4],8:[1,3]};
const C=[];for(const [a,bs] of Object.entries(groups))for(const b of bs)for(const sign of [1,-1])C.push([+a,sign*b]);
assert.equal(C.length,60);assert.equal(C.reduce((s,c)=>s+c[0],0),214);assert.equal(C.reduce((s,c)=>s+Math.abs(c[1]),0),220);
function gcd(a,b){while(b)[a,b]=[b,a%b];return Math.abs(a);}
function factor(S){
  const g=S.map(row=>row.reduce(gcd,0));
  const H=S[0].map((_,b)=>S.reduce((r,row,i)=>g[i]?gcd(r,row[b]/g[i]):r,0));
  const v=S.map((row,i)=>row.map((s,b)=>g[i]&&H[b]?s/(g[i]*H[b]):0));
  for(let i=0;i<60;i++)for(let b=0;b<S[0].length;b++)assert.equal(g[i]*H[b]*v[i][b],S[i][b]);
  return {g,H,v};
}
function split(r){const hi=Math.floor((r+128)/256),lo=r-256*hi;assert(lo>=-128&&lo<=127&&hi>=-128&&hi<=127);return[lo,hi];}
function encode(W,S){
  const {g,H,v}=factor(S),cols=W[0].length;
  const R=[[],[]];for(let k=0;k<2;k++)for(let j=0;j<cols;j++)R[k][j]=C.reduce((s,c,i)=>s+c[k]*v[i][Math.floor(j/8)]*W[i][j],0);
  const D=R.flatMap(row=>[row.map(r=>split(r)[0]),row.map(r=>split(r)[1])]);
  return {g,H,v,R,D};
}
function run(W,S,x,enc){
  const data=W.map((row,i)=>row.reduce((s,w,j)=>s+S[i][Math.floor(j/8)]*w*x[j],0));
  const checks=enc.D.map(row=>row.reduce((s,w,j)=>s+enc.H[Math.floor(j/8)]*w*x[j],0));
  for(const y of [...data,...checks])assert(y>=-(2**31)&&y<=2**31-1);
  return [...data,...checks];
}
function decode(received,enc){
  const q=received.slice(0,60).map((y,i)=>enc.g[i]?Math.trunc(y/enc.g[i]):0);
  const z=[received[60]+256*received[61],received[62]+256*received[63]];
  const s=[0,1].map(k=>C.reduce((sum,c,i)=>sum+c[k]*q[i],0)-z[k]);
  if(s[0]!==0&&s[1]!==0){
    const matches=[];for(let i=0;i<60;i++)if(s[0]%C[i][0]===0&&s[1]===C[i][1]*(s[0]/C[i][0]))matches.push(i);
    assert.equal(matches.length,1);const i=matches[0];q[i]-=s[0]/C[i][0];
  }
  return q.map((t,i)=>enc.g[i]*t);
}
let seed=0x63157;function rand(){seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return seed>>>0;}
function integer(lo,hi){return lo+rand()%(hi-lo+1);}
const anchors=new Set(['1,1','1,2','1,3','2,1','2,3','3,1','3,2','4,1','4,3']);
const varying=C.map(c=>anchors.has(`${c[0]},${Math.abs(c[1])}`));assert.equal(varying.filter(Boolean).length,18);
let A=0,P=0,N=0;for(let i=0;i<60;i++){const h=varying[i]?2:1;A+=C[i][0]*h;if(C[i][1]>0)P+=C[i][1]*h;else N-=C[i][1]*h;}
assert.deepEqual([-128*A,127*A],[-32768,32512]);assert.deepEqual([-(128*P+127*N),127*P+128*N],[-32385,32385]);
const summary={coefficientCount:C.length,universal18RowBounds:[[-128*A,127*A],[-(128*P+127*N),127*P+128*N]],tests:[]};
const scenarios=[
  {name:'constant scales',S:Array.from({length:60},(_,i)=>[i%255+1,i%255+1])},
  {name:'separable profiles',S:Array.from({length:60},(_,i)=>[i%100+1,2*(i%100+1)])},
  {name:'18 residual-growth rows',S:Array.from({length:60},(_,i)=>varying[i]?[30,60]:[31,31])},
  {name:'zero rows and blocks',S:Array.from({length:60},(_,i)=>i%7===0?[0,0]:[0,i%100+1])}
];
for(const scenario of scenarios){
  const W=Array.from({length:60},()=>Array.from({length:16},()=>integer(-128,127)));
  const x=Array.from({length:16},()=>integer(-128,127));
  const enc=encode(W,scenario.S),good=run(W,scenario.S,x,enc),truth=good.slice(0,60);
  assert.deepEqual(decode(good,enc),truth);
  let trials=0;
  for(let lane=0;lane<64;lane++){
    for(let bit=0;bit<32;bit++){
      const bad=good.slice();bad[lane]=(bad[lane]^(1<<bit))|0;assert.deepEqual(decode(bad,enc),truth);trials++;
    }
    for(let rep=0;rep<50;rep++){
      const bad=good.slice();bad[lane]=rand()|0;assert.deepEqual(decode(bad,enc),truth);trials++;
    }
  }
  let remainderOnlyCases=0;
  for(let lane=0;lane<60;lane++)if(enc.g[lane]>1){
    const bad=good.slice();bad[lane]+=good[lane]>=0?1:-1;
    assert.equal(Math.trunc(bad[lane]/enc.g[lane]),Math.trunc(good[lane]/enc.g[lane]));
    assert.deepEqual(decode(bad,enc),truth);trials++;remainderOnlyCases++;
  }
  summary.tests.push({name:scenario.name,trials,remainderOnlyCases,g:enc.g.slice(0,8),H:enc.H,maxAbsR:Math.max(...enc.R.flat().map(Math.abs))});
}
console.log(JSON.stringify(summary,null,2));
