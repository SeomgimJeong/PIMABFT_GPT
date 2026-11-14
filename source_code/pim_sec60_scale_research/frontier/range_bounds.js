const fs=require('fs');
const rows=[8,16,32,64,128,256,512].map(L=>{
  const lo=-4145280*L,hi=4177920*L,Q=hi-lo+1,den=2**32-1;
  return {L_scalar_terms:L,LdMAC_rounds:L/8,lo,hi,Q,
    single_mod32_outside_only_lower_pct:100*(1-(Q-1)/den),
    hybrid239_bad_max:Math.floor((Q-1)/239),
    hybrid239_correct_lower_pct:100*(1-Math.floor((Q-1)/239)/den),
    hybrid251_correct_lower_pct:100*(1-Math.floor((Q-1)/251)/den)};
});
console.log(JSON.stringify(rows,null,2));fs.writeFileSync(__dirname+'/range_bounds.json',JSON.stringify(rows,null,2));
