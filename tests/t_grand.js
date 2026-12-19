const {CONTENU,GEN}=require('./_build/base.js');
let n=0,bad=[];
for(const niv of Object.keys(GEN.CLASSES))for(const cl of GEN.CLASSES[niv])for(let s=0;s<120;s++){
  for(const k of [0,1]){
  for(const [f,nm] of [[GEN.grand,'grand'],[GEN.probleme,'prob']]){
    const g=f(niv,cl,'sid'+s+'|'+s,k);n++;
    const cs={};
    g.etapes.forEach((e,i)=>{ if(e.rep.type==='texte'){if(i!==g.etapes.length-1)bad.push('rapport mal placé');return;}
      const v=CONTENU.verifier(e.rep,e.sol);if(!v.ok)bad.push([nm,cl,e.t,e.c,e.sol,v.m]);
      if(cs[e.c])bad.push(['doublon',cl,e.c]);cs[e.c]=1;
      if(!e.expl||!e.ind.length)bad.push(['meta',cl,e.t]);});
    if(nm==='grand'&&g.etapes.length!==21)bad.push(['nb étapes',cl,g.etapes.length]);
    if(nm==='prob'&&(g.etapes.length<4||g.etapes.length>6))bad.push(['nb prob',cl,g.etapes.length]);
  }}}
console.log('défis testés',n,'problèmes',bad.length);console.log(JSON.stringify(bad.slice(0,8),null,1));
const t0=Date.now();for(let i=0;i<50;i++)GEN.grand('lycee','1ère','x'+i,0);console.log('ms/grand',(Date.now()-t0)/50);
// stories par classe
for(const cl of ['6ème','2nde']){const t={};for(let s=0;s<40;s++)t[GEN.probleme(GEN.niveauDe(cl),cl,'q'+s,s%2).t]=1;console.log(cl,Object.keys(t));}
