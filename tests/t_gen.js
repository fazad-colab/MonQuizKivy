const {MOTEUR,CONTENU,GEN}=require('./_build/base.js');
let bad={},n=0;
function chk(q,tag){n++;
  const v=CONTENU.verifier(q.rep,q.sol);
  if(!v.ok){bad[tag]=(bad[tag]||[]);if(bad[tag].length<2)bad[tag].push([q.c,q.sol,JSON.stringify(q.rep),v.m]);}
  if(q.rep.type==='num'){const w=CONTENU.verifier(q.rep,String(q.rep.val+ (q.rep.tol?q.rep.tol*5+1:1)));if(w.ok){bad[tag+'#wrong']=[[q.c,q.sol]];}}
  if(!q.ind||!q.ind.length||!q.expl||/undefined|NaN/.test(q.c+q.expl))bad[tag+'#meta']=[[q.c,q.expl]];
}
for(const k in GEN._G){for(let d=1;d<=3;d++)for(let s=0;s<150;s++){let q;try{q=GEN._G[k](GEN._rng?0:(function(){let a=s*7919+d;return function(){a=(a+0x6D2B79F5)|0;let t=Math.imul(a^(a>>>15),1|a);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296;}})(),d);}catch(e){bad[k+'#throw']=[[e.message]];break;} chk(q,k);}}
console.log('questions',n);console.log(JSON.stringify(bad,null,1));
