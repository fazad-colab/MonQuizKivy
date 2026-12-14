# -*- coding: utf-8 -*-
"""
batons_page.py — outils de calcul du PRIMAIRE (remplacent la calculatrice pour les élèves de CP à CM2).
Fragments CSS / JS ajoutés à la page « Maths du primaire » (primaire_page.py, mode « prm »).

 * CP            : « Mes bâtonnets » — on ajoute des bâtonnets (+1, +5, +10) et on en retire en les touchant, pour VOIR ce qui reste
                   (ex. −8 + 10 : j'ajoute 10 bâtonnets, je retire 8, il en reste 2). Couleurs : unités (cyan), paquets de 10 (or),
                   retirés (rouge), résultat juste (vert). Défis automatiques et indices.
 * CE1 à CM2     : « Poser une opération » — l'élève tape ses deux nombres, l'appli pose l'opération en colonnes (addition,
                   soustraction, multiplication, division) ; il écrit lui-même chaque chiffre avec un pavé numérique, vérifie,
                   demande un indice ou « Montre-moi » (étapes expliquées).
Aucune connexion, aucune récompense (ce sont des outils, pas des jeux : pas de points à « farmer »).
La logique des opérations (PZ) est séparée de l'affichage (BAT) pour pouvoir être testée.
"""

CSS = r"""
.prm-outil{display:flex;gap:12px;align-items:center;padding:12px;margin:8px 0 2px;border:2px solid var(--cy);border-radius:14px;background:linear-gradient(135deg,rgba(0,240,255,.14),rgba(57,255,136,.08));touch-action:manipulation;box-shadow:0 0 14px rgba(0,240,255,.25)}
.prm-outil:active{transform:scale(.98)}.prm-outil i{flex:none;font-style:normal;font-size:34px}.prm-outil b{display:block;font-size:15px;color:#fff;margin-bottom:2px}.prm-outil span{font-size:12px;line-height:1.4;color:#d6d8f5}
#batDock{flex:none;display:none;border-top:2px solid var(--cy);background:linear-gradient(180deg,#0c0818,#07060f);padding:8px 10px 10px}
.bt-btns{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:6px}
.bt-btns div,.bt-kp div{padding:12px 4px;text-align:center;font:800 14px ui-monospace,monospace;color:#fff;border:1px solid rgba(0,240,255,.5);background:rgba(0,240,255,.08);border-radius:10px;touch-action:manipulation;-webkit-user-select:none;user-select:none}
.bt-btns div:active,.bt-kp div:active{transform:scale(.94);background:rgba(0,240,255,.35)}
.bt-btns .ad{border-color:var(--ok);background:rgba(57,255,136,.12);color:#b8ffd2}.bt-btns .ro{border-color:var(--ro);background:rgba(255,59,92,.1);color:#ffc0cb}
.bt-btns .or{border-color:var(--or);background:rgba(255,176,0,.1);color:#ffe9a8}.bt-btns .go{border-color:var(--ok);background:linear-gradient(135deg,#39ff88,#14c46a);color:#06130b}
.bt-kp{display:grid;grid-template-columns:repeat(6,1fr);gap:5px;margin-bottom:6px}.bt-kp div{padding:11px 0;font-size:19px}.bt-kp .eff{color:var(--ro);border-color:var(--ro);background:rgba(255,59,92,.1)}.bt-kp .nul{opacity:.25}
/* ---- bâtonnets ---- */
.bt-exo{padding:12px;margin-bottom:8px;text-align:center;border:2px solid var(--mg);border-radius:14px;background:linear-gradient(135deg,rgba(255,43,214,.18),rgba(0,240,255,.08))}
.bt-q{font:800 30px ui-monospace,monospace;color:#fff;margin:2px 0}.bt-exo small{display:block;font-size:12px;color:#e0e2ff;line-height:1.5}
.bt-ind{margin-top:6px;padding:8px;font-size:13px;color:#ffe9a8;border:1px dashed var(--or);border-radius:10px;background:rgba(255,176,0,.08)}
.bt-cnt{display:grid;grid-template-columns:1fr 1fr 1.3fr;gap:7px;margin-bottom:8px}
.bt-cnt div{padding:8px 2px;text-align:center;border:1px solid #3a2f63;border-radius:10px;background:#120f24;font-size:10px;color:var(--mut);letter-spacing:.04em}
.bt-cnt b{display:block;font:800 26px ui-monospace,monospace;line-height:1.15}.bt-cnt .a b{color:var(--cy)}.bt-cnt .r b{color:var(--ro)}.bt-cnt .t{border-color:var(--ok);background:rgba(57,255,136,.1)}.bt-cnt .t b{color:var(--ok);font-size:32px}
.bt-jr{display:flex;flex-wrap:wrap;gap:6px;align-items:center;justify-content:center;min-height:30px;margin-bottom:8px;font:800 15px ui-monospace,monospace;color:#fff}
.bt-jr span{padding:3px 10px;border-radius:14px}.bt-jr .p{background:rgba(0,240,255,.18);color:var(--cy);border:1px solid var(--cy)}.bt-jr .m{background:rgba(255,59,92,.18);color:#ff8aa0;border:1px solid var(--ro)}
.bt-sc{min-height:150px;padding:10px 6px;margin-bottom:8px;display:flex;flex-wrap:wrap;gap:10px;align-content:flex-start;justify-content:center;border:1px dashed rgba(0,240,255,.4);border-radius:14px;background:rgba(0,240,255,.03)}
.bt-sc.vide::before{content:"Ajoute des bâtonnets avec les boutons du bas 👇";color:var(--mut);font-size:13px;align-self:center}
.bt-dz{display:flex;gap:4px;padding:6px 6px 4px;border:2px solid var(--or);border-radius:10px;background:rgba(255,176,0,.08);position:relative}
.bt-dz.l{border-color:var(--cy);background:rgba(0,240,255,.06)}.bt-dz em{position:absolute;top:-9px;left:8px;padding:0 5px;font:800 10px ui-monospace,monospace;font-style:normal;color:var(--or);background:#0b0818;border-radius:6px}.bt-dz.l em{color:var(--cy)}
.bt-s{display:block;width:13px;height:58px;border-radius:7px;background:linear-gradient(180deg,#9ffaff,#00b8d4);border:1px solid #00f0ff;box-shadow:0 0 6px rgba(0,240,255,.6);touch-action:manipulation}
.bt-dz:not(.l) .bt-s{background:linear-gradient(180deg,#ffe08a,#ff9d00);border-color:#ffb000;box-shadow:0 0 6px rgba(255,176,0,.6)}
.bt-s:active{transform:scale(.8)}.bt-s.new{animation:btpop .3s cubic-bezier(.2,1.4,.4,1) both}.bt-sc.ok .bt-s{background:linear-gradient(180deg,#8dffbf,#1fbf6b)!important;border-color:#39ff88!important;box-shadow:0 0 8px rgba(57,255,136,.8)!important}
@keyframes btpop{from{transform:scaleY(.1);opacity:0}to{transform:none;opacity:1}}
.bt-co{display:flex;flex-wrap:wrap;gap:3px;justify-content:center;align-items:center;min-height:26px;margin-bottom:8px}.bt-co small{width:100%;text-align:center;color:var(--ro);font-size:11px}
.bt-co .bt-s{width:7px;height:22px;background:linear-gradient(180deg,#ff8aa0,#c4203f);border-color:#ff3b5c;box-shadow:none;border-radius:4px}
.bt-msg{margin:6px 0;padding:10px;text-align:center;font-size:14px;line-height:1.5;color:#e0e2ff;border:1px solid #3a2f63;border-radius:10px}.bt-msg:empty{display:none}
.bt-msg.ok{border-color:var(--ok);background:rgba(57,255,136,.1);color:#b8ffd2;font-weight:700}.bt-msg.ko{border-color:var(--or);background:rgba(255,176,0,.08);color:#ffe9a8}
/* ---- opérations posées ---- */
.pz-ops{display:flex;gap:6px;margin-bottom:10px}.pz-ops div{flex:1;padding:11px 0;text-align:center;font:800 24px ui-monospace,monospace;color:var(--mut);border:1px solid #3a2f63;border-radius:10px;touch-action:manipulation}
.pz-ops div.on{color:#06130b;background:linear-gradient(135deg,#39ff88,#00f0ff);border-color:var(--ok);box-shadow:0 0 10px rgba(57,255,136,.45)}
.pz-in{display:flex;gap:8px;align-items:center;justify-content:center;margin:10px 0}.pz-in b{font:800 28px ui-monospace,monospace;color:var(--or)}
.pz-f{flex:1;min-height:52px;padding:8px;text-align:center;font:800 28px ui-monospace,monospace;color:#fff;border:2px solid #3a2f63;border-radius:12px;background:#0b0818;word-break:break-all}.pz-f.on{border-color:var(--cy);box-shadow:0 0 12px rgba(0,240,255,.4)}.pz-f.vide{color:#4a4470}
.pz-note{margin:6px 0;font-size:12px;line-height:1.5;color:var(--mut);text-align:center}
.pz-tit{margin:4px 0 8px;text-align:center;font:800 18px ui-monospace,monospace;color:#fff}
.pz-g{width:fit-content;max-width:100%;margin:0 auto 10px;padding:12px 10px;border:2px solid var(--cy);border-radius:14px;background:linear-gradient(160deg,#0b2430,#0b0818)}
.pz-row{display:grid;grid-template-columns:26px repeat(var(--n),minmax(0,44px));gap:4px;margin-bottom:4px;align-items:center;justify-content:center}
.pz-sg{text-align:center;font:800 24px ui-monospace,monospace;color:var(--or)}
.pz-c{aspect-ratio:1;display:grid;place-items:center;font:800 24px ui-monospace,monospace;color:#fff;border-radius:8px;border:1px solid transparent}
.pz-c.fx{color:#fff}.pz-c.z{color:#6b6490;border:1px dashed #3a2f63}
.pz-c.e{border:2px solid #4a3f7a;background:#150f2c;touch-action:manipulation}.pz-c.e.f{border-color:var(--cy);background:rgba(0,240,255,.16);box-shadow:0 0 10px rgba(0,240,255,.6)}
.pz-c.e.ok{border-color:var(--ok);background:rgba(57,255,136,.18);color:#b8ffd2}.pz-c.e.ko{border-color:var(--ro);background:rgba(255,59,92,.2);color:#ffc0cb}
.pz-c.k{font-size:15px;color:var(--or);border:1px dashed rgba(255,176,0,.5);aspect-ratio:auto;height:26px;background:transparent}.pz-c.k.f{border-color:var(--or);background:rgba(255,176,0,.15)}
.pz-ln{height:3px;margin:4px 0 6px;border-radius:2px;background:linear-gradient(90deg,var(--mg),var(--cy))}
.pz-d{display:flex;align-items:flex-start;justify-content:center;gap:0;margin-bottom:8px}.pz-dd{display:flex;gap:4px;padding:6px 10px 6px 4px;border-right:3px solid var(--cy)}
.pz-dv{padding:0 0 0 10px;min-width:60px}.pz-dv .pz-c{margin-bottom:0}.pz-dr{height:3px;margin:4px 0 6px;background:var(--cy)}.pz-dq{display:flex;gap:4px}
.pz-lab{margin:8px 0 4px;text-align:center;font-size:12px;letter-spacing:.1em;color:var(--mg)}.pz-rs{display:flex;gap:4px;justify-content:center}.pz-rs .pz-c{width:44px}.pz-dq .pz-c{width:44px}.pz-dd .pz-c{width:36px;aspect-ratio:auto;height:44px}
.pz-etp{margin:8px 0;padding:10px;font-size:13px;line-height:1.55;color:#e0e2ff;border:1px solid var(--vi);border-radius:10px;background:rgba(157,107,255,.08);text-align:left}.pz-etp b{color:var(--or)}.pz-etp p{margin:0 0 6px}.pz-etp .rp{margin-top:6px;font:800 16px ui-monospace,monospace;color:var(--ok);text-align:center}
"""

JS = r"""
/* ======================= PZ : logique des opérations posées (sans DOM, testée automatiquement) ======================= */
var PZ=(function(){
  var RANG=["unités","dizaines","centaines","unités de mille","dizaines de mille","centaines de mille","millions"];
  function rang(k){return RANG[k]||("rang "+k);}
  function pad(s,n){s=String(s);while(s.length<n)s=" "+s;return s;}
  function ri(a,b){return a+Math.floor(Math.random()*(b-a+1));}
  function nb(d){return ri(d<=1?1:Math.pow(10,d-1),Math.pow(10,d)-1);}
  /* chiffres maximum selon la classe (1 = CE1 … 4 = CM2) : [dividende/premier nombre, second nombre] */
  var LIM={"+":{1:[3,3],2:[4,4],3:[5,5],4:[6,6]},"-":{1:[3,3],2:[4,4],3:[5,5],4:[6,6]},"*":{1:[3,1],2:[3,2],3:[4,2],4:[4,3]},"/":{1:[2,1],2:[3,1],3:[4,2],4:[4,2]}};
  function lim(op,niv){var l=LIM[op]||LIM["+"];return l[Math.max(1,Math.min(4,niv))];}
  function exemple(op,niv){
    var L=lim(op,niv),a,b,q;
    if(op==="+"||op==="-"){a=nb(ri(2,L[0]));b=nb(ri(2,L[1]));if(op==="-"&&b>a){var t=a;a=b;b=t;}return [a,b];}
    if(op==="*"){a=nb(ri(2,L[0]));b=nb(ri(1,L[1]));return [a,b];}
    b=ri(2,L[1]>1?25:9);var mx=Math.pow(10,L[0])-1;q=ri(1,Math.max(1,Math.floor((mx-(b-1))/b)));a=b*q+ri(0,b-1);return [a,b];
  }
  /* ---- explications pas à pas ---- */
  function stepsAdd(a,b){var n=Math.max(a.length,b.length),c=0,out=[];
    for(var k=0;k<n;k++){var da=+(a.charAt(a.length-1-k)||0),db=+(b.charAt(b.length-1-k)||0),s=da+db+c;
      out.push("Colonne des "+rang(k)+" : "+da+" + "+db+(c?" + "+c+" (retenue)":"")+" = "+s+". "+(s>=10?"J'écris "+(s%10)+" et je retiens 1.":"J'écris "+s+"."));c=s>=10?1:0;}
    if(c)out.push("Il reste la retenue : j'écris 1 tout à gauche.");return out;}
  function stepsSub(a,b){var n=a.length,br=0,out=[];
    for(var k=0;k<n;k++){var da=+a.charAt(n-1-k),db=+(b.charAt(b.length-1-k)||0),bas=db+br;
      if(da>=bas){out.push("Colonne des "+rang(k)+" : "+da+" − "+bas+(br?" ("+db+" + 1 de retenue)":"")+" = "+(da-bas)+". J'écris "+(da-bas)+".");br=0;}
      else{out.push("Colonne des "+rang(k)+" : "+da+" − "+bas+(br?" ("+db+" + 1 de retenue)":"")+" est impossible. J'ajoute 10 : "+(da+10)+" − "+bas+" = "+(da+10-bas)+". J'écris "+(da+10-bas)+" et je retiens 1.");br=1;}}
    return out;}
  function stepsMul(a,b){var A=+a,out=[],parts=[];
    for(var k=0;k<b.length;k++){var d=+b.charAt(b.length-1-k),p=A*d;parts.push(p*Math.pow(10,k));
      out.push((k?"Je décale d'un rang (j'écris "+(k===1?"un 0":k+" zéros")+" à droite). ":"")+A+" × "+d+" = "+p+(k?" ; avec le décalage : "+(p*Math.pow(10,k))+".":"."));}
    if(b.length>1)out.push("J'additionne les lignes : "+parts.join(" + ")+" = "+(A*(+b))+".");return out;}
  function stepsDiv(a,b){var B=+b,cur=0,out=[],q="",dep=false;
    for(var i=0;i<a.length;i++){cur=cur*10+(+a.charAt(i));var f=Math.floor(cur/B);
      if(f===0&&!dep){if(i<a.length-1)out.push("Je prends "+cur+" : c'est plus petit que "+B+", j'abaisse le chiffre suivant.");continue;}
      dep=true;out.push("Je prends "+cur+" : dans "+cur+", il y a "+f+" fois "+B+" ("+f+" × "+B+" = "+(f*B)+"). Il reste "+(cur-f*B)+".");q+=f;cur-=f*B;}
    out.push("Le quotient est "+(+q||0)+" et le reste est "+cur+".");return out;}
  /* ---- modèle d'une opération posée ---- */
  function chiffres(s,n){s=pad(s,n);var c=[];for(var i=0;i<n;i++){var h=s.charAt(i);c.push({id:null,v:h===" "?"":h,e:false,t:h===" "?"vd":"fx"});}return c;}
  function saisie(M,pref,s,n,vide,zeros){          /* ligne de cases à remplir ; `zeros` cases de droite déjà remplies par 0 */
    var c=[],p=pad(s,n),ids=[];zeros=zeros||0;
    for(var i=0;i<n;i++){var h=p.charAt(i),id=pref+i;
      if(i>=n-zeros){c.push({id:null,v:"0",e:false,t:"z"});continue;}
      c.push({id:id,v:"",e:true,t:"e"});M.att[id]=h===" "?vide.slice():[h];if(h!==" ")ids.push(id);}
    ids.reverse();M.ordre=M.ordre.concat(ids);return {t:"res",sg:"",cells:c};}
  function option(pref,n){var c=[];for(var i=0;i<n;i++)c.push({id:pref+i,v:"",e:true,t:"k"});return {t:"opt",sg:"",cells:c};}
  function construire(op,A,B){
    var a=String(A),b=String(B),M={op:op,A:A,B:B,rows:[],ordre:[],att:{},steps:[],rep:"",kind:"col",n:0},n,r;
    if(op==="+"){r=String(A+B);n=Math.max(a.length,b.length)+1;M.n=n;
      M.rows.push(option("k",n),{t:"num",sg:"",cells:chiffres(a,n)},{t:"num",sg:"+",cells:chiffres(b,n)},{t:"ligne"});
      var x=saisie(M,"r",r,n,[""]);M.rows.push(x);M.rep=r;M.steps=stepsAdd(a,b);}
    else if(op==="-"){r=String(A-B);n=a.length;M.n=n;
      M.rows.push(option("k",n),{t:"num",sg:"",cells:chiffres(a,n)},{t:"num",sg:"−",cells:chiffres(b,n)},{t:"ligne"});
      M.rows.push(saisie(M,"r",r,n,["","0"]));M.rep=r;M.steps=stepsSub(a,b);}
    else if(op==="*"){r=String(A*B);n=Math.max(r.length,a.length,b.length);M.n=n;
      M.rows.push({t:"num",sg:"",cells:chiffres(a,n)},{t:"num",sg:"×",cells:chiffres(b,n)},{t:"ligne"});
      if(b.length>1){for(var k=0;k<b.length;k++){var d=+b.charAt(b.length-1-k);
        var zz="";for(var z=0;z<k;z++)zz+="0";
        M.rows.push(saisie(M,"p"+k+"_",String(A*d)+zz,n,[""],k));}
        M.rows.push({t:"ligne"});}
      M.rows.push(saisie(M,"r",r,n,[""]));M.rep=r;M.steps=stepsMul(a,b);}
    else{var q=Math.floor(A/B),rs=A%B;M.kind="div";M.q=String(q);M.r=String(rs);M.n=a.length;
      for(var i=0;i<M.q.length;i++){M.att["q"+i]=[M.q.charAt(i)];M.ordre.push("q"+i);}
      for(var j=0;j<M.r.length;j++){M.att["v"+j]=[M.r.charAt(j)];M.ordre.push("v"+j);}
      M.rep=M.q+(rs?" reste "+rs:"");M.steps=stepsDiv(a,b);}
    return M;
  }
  /* la multiplication à plusieurs chiffres : le produit partiel k est A × (chiffre k) décalé de k rangs (k zéros déjà écrits) */
  function attendusMul(M){return M;}
  function juste(M,id,val){var l=M.att[id];if(!l)return true;return l.indexOf(val||"")>=0;}
  function verifier(M,vals){var mauvais=[],vides=0;
    for(var id in M.att){var v=vals[id]||"";if(!juste(M,id,v)){mauvais.push(id);if(v==="")vides++;}}
    return {ok:mauvais.length===0,mauvais:mauvais,vides:vides};}
  function reponse(op,A,B){
    var sg={"+":"+","-":"−","*":"×","/":"÷"}[op],r;
    if(op==="+")r=String(A+B);else if(op==="-")r=String(A-B);else if(op==="*")r=String(A*B);
    else{var q=Math.floor(A/B),rs=A%B;r=q+(rs?" reste "+rs:"");}
    return {rep:r,texte:A+" "+sg+" "+B+" = "+r};}
  function valide(op,A,B){
    if(A===""||B==="")return "Écris les deux nombres.";
    if(op==="-"&&+A<+B)return "Dans une soustraction, le premier nombre doit être le plus grand.";
    if(op==="/"&&+B===0)return "On ne peut pas diviser par 0 !";
    return "";}
  return {construire:construire,verifier:verifier,valide:valide,exemple:exemple,lim:lim,rang:rang,pad:pad,reponse:reponse};
})();

/* ======================= BAT : affichage (bâtonnets CP, opérations posées CE-CM) ======================= */
var BAT=(function(){
  var niv=0,mode="cp",C=null,P=null,MAXB=60;
  function $(i){return document.getElementById(i);}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;"}[c];});}
  function ri(a,b){return a+Math.floor(Math.random()*(b-a+1));}
  function dock(h){var d=$("batDock");if(!d)return;d.innerHTML=h||"";d.style.display=h?"block":"none";}
  function corps(h,garder){var c=$("prmCorps"),t=garder?c.scrollTop:0;c.innerHTML=h;c.scrollTop=t;}
  function sg(n){return n>1?"s":"";}
  /* ------------------------------------------------ CP : bâtonnets */
  function cpVide(){return {n:0,aj:0,re:0,jr:[],h:[],exo:null,essais:0,fini:false,msg:"",cls:"",ind:"",nouv:0};}
  function cpExo(){
    var t=ri(0,2),a,b;
    if(t===0){a=ri(1,9);b=ri(1,Math.min(9,20-a));return {q:a+" + "+b,rep:a+b,plan:"Ajoute "+a+" bâtonnets, puis ajoute encore "+b+" bâtonnets."};}
    if(t===1){a=ri(4,20);b=ri(1,a-1);return {q:a+" − "+b,rep:a-b,plan:"Ajoute "+a+" bâtonnets, puis retire-en "+b+"."};}
    a=ri(2,9);b=ri(a+1,Math.min(20,a+10));return {q:"−"+a+" + "+b,rep:b-a,plan:"Ajoute "+b+" bâtonnets, puis retire-en "+a+". Regarde ce qui reste !"};
  }
  function snap(){C.h.push({n:C.n,aj:C.aj,re:C.re,jr:C.jr.map(function(x){return {t:x.t,n:x.n};})});if(C.h.length>60)C.h.shift();}
  function jr(t,k){var l=C.jr[C.jr.length-1];if(l&&l.t===t)l.n+=k;else C.jr.push({t:t,n:k});}
  function cpDock(){
    dock("<div class='bt-btns'><div class='ad' onclick='BAT.add(1)'>➕ 1</div><div class='ad' onclick='BAT.add(5)'>➕ 5</div><div class='ad' onclick='BAT.add(10)'>➕ 10</div>"+
      "<div class='or' onclick='BAT.annuler()'>↶ ANNULER</div><div class='ro' onclick='BAT.vider()'>🧹 VIDER</div>"+(C.exo?"<div class='go' onclick='BAT.verif()'>✔ VÉRIFIER</div>":"<div class='or' onclick='BAT.defi()'>🎲 DÉFI</div>")+"</div>");
  }
  function cpRendre(garder){
    var h="";
    if(C.exo){h+="<div class='bt-exo'><small>Défi — combien font :</small><div class='bt-q'>"+esc(C.exo.q)+" = ?</div><small>Ajoute et retire des bâtonnets, puis touche ✔ VÉRIFIER.</small>"+
      (C.ind?"<div class='bt-ind'>💡 "+esc(C.ind)+"</div>":"<div class='pz-note' onclick='BAT.indice()' style='color:var(--or);margin-top:6px'>💡 Un indice ?</div>")+
      "<div class='pz-note' onclick='BAT.libre()' style='margin-top:4px'>↩ Mode libre</div></div>";}
    else h+="<div class='pz-note'>Mode libre : ajoute des bâtonnets avec les boutons, <b>touche un bâtonnet pour le retirer</b>. Ou lance un 🎲 DÉFI.</div>";
    h+="<div class='bt-cnt'><div class='a'>AJOUTÉS<b>"+C.aj+"</b></div><div class='r'>RETIRÉS<b>"+C.re+"</b></div><div class='t'>IL RESTE<b>"+C.n+"</b></div></div>";
    h+="<div class='bt-jr'>"+(C.jr.length?C.jr.map(function(x){return "<span class='"+(x.t==="+"?"p":"m")+"'>"+(x.t==="+"?"+":"−")+x.n+"</span>";}).join("")+"<span style='color:var(--ok)'>= "+C.n+"</span>":"<span style='color:var(--mut)'>ton calcul apparaît ici</span>")+"</div>";
    var g=Math.floor(C.n/10),l=C.n%10,s="",idx=0;
    function bat(){var nw=idx>=C.n-C.nouv;idx++;return "<i class='bt-s"+(nw?" new":"")+"' onclick='BAT.ret()'></i>";}
    for(var i=0;i<g;i++){s+="<div class='bt-dz'><em>10</em>";for(var j=0;j<10;j++)s+=bat();s+="</div>";}
    if(l){s+="<div class='bt-dz l'><em>"+l+"</em>";for(var m=0;m<l;m++)s+=bat();s+="</div>";}
    h+="<div class='bt-sc"+(C.n?"":" vide")+(C.cls==="ok"?" ok":"")+"'>"+s+"</div>";
    if(C.re){var r="";for(var q=0;q<Math.min(C.re,40);q++)r+="<i class='bt-s'></i>";h+="<div class='bt-co'><small>🗑 Retirés : "+C.re+"</small>"+r+"</div>";}
    h+="<div class='bt-msg "+C.cls+"'>"+esc(C.msg)+"</div>";
    C.nouv=0;corps(h,garder);cpDock();
  }
  function cpOuvrir(){C=cpVide();$("prmTitre").textContent="MES BÂTONNETS";cpRendre();}
  /* ------------------------------------------------ CE / CM : opérations posées */
  var NOMS={"+":"Addition","-":"Soustraction","*":"Multiplication","/":"Division"},SIG={"+":"+","-":"−","*":"×","/":"÷"};
  function pzVide(op){return {ph:"saisie",op:op||"+",A:"",B:"",sel:"A",M:null,vals:{},foc:null,h:0,reveler:false,verif:null,msg:"",cls:""};}
  function kp(autre){
    return "<div class='bt-kp'><div onclick='BAT.k(1)'>1</div><div onclick='BAT.k(2)'>2</div><div onclick='BAT.k(3)'>3</div><div onclick='BAT.k(4)'>4</div><div onclick='BAT.k(5)'>5</div><div class='eff' onclick='BAT.eff()'>⌫</div>"+
      "<div onclick='BAT.k(6)'>6</div><div onclick='BAT.k(7)'>7</div><div onclick='BAT.k(8)'>8</div><div onclick='BAT.k(9)'>9</div><div onclick='BAT.k(0)'>0</div>"+(autre||"<div class='nul'>·</div>")+"</div>";
  }
  function pzSaisie(garder){
    var L=PZ.lim(P.op,niv),h="<div class='pz-ops'>";
    ["+","-","*","/"].forEach(function(o){h+="<div class='"+(P.op===o?"on":"")+"' onclick='BAT.op(\""+o+"\")'>"+SIG[o]+"</div>";});
    h+="</div><div class='pz-tit'>"+NOMS[P.op]+"</div>";
    h+="<div class='pz-in'><div class='pz-f"+(P.sel==="A"?" on":"")+(P.A?"":" vide")+"' onclick='BAT.sel(\"A\")'>"+(P.A||"?")+"</div><b>"+SIG[P.op]+"</b><div class='pz-f"+(P.sel==="B"?" on":"")+(P.B?"":" vide")+"' onclick='BAT.sel(\"B\")'>"+(P.B||"?")+"</div></div>";
    h+="<div class='pz-note'>Touche un nombre puis écris-le avec le pavé. Maximum : "+L[0]+" chiffre"+sg(L[0])+" pour le premier, "+L[1]+" pour le second.</div>"+
       "<div class='bt-msg "+P.cls+"'>"+esc(P.msg)+"</div>";
    corps(h,garder);
    dock(kp("<div onclick='BAT.sel(\""+(P.sel==="A"?"B":"A")+"\")'>⇄</div>")+"<div class='bt-btns' style='margin:0'><div class='or' onclick='BAT.exemple()'>🎲 EXEMPLE</div><div class='ad' onclick='BAT.rep()'>= RÉPONSE</div><div class='go' onclick='BAT.poser()'>✏️ POSER</div></div>");
  }
  function cell(c){
    if(!c.e){return "<div class='pz-c "+(c.t==="z"?"z":c.t==="vd"?"vd":"fx")+"'>"+esc(c.v)+"</div>";}
    var v=P.vals[c.id]||"",cl="pz-c e"+(c.t==="k"?" k":"")+(P.foc===c.id?" f":"");
    if(P.verif&&P.M.att[c.id]){cl+=P.verif.mauvais.indexOf(c.id)>=0?" ko":" ok";}
    return "<div class='"+cl+"' onclick='BAT.foc(\""+c.id+"\")'>"+esc(v)+"</div>";
  }
  function pzPose(garder){
    var M=P.M,h="<div class='pz-tit'>"+M.A+" "+SIG[M.op]+" "+M.B+" = ?</div>";
    if(M.kind==="div"){
      var dd="";M.A.toString().split("").forEach(function(ch){dd+="<div class='pz-c fx'>"+esc(ch)+"</div>";});
      var qs="";M.q.split("").forEach(function(ch,i){qs+=cell({id:"q"+i,v:"",e:true,t:"e"});});
      var rs="";M.r.split("").forEach(function(ch,i){rs+=cell({id:"v"+i,v:"",e:true,t:"e"});});
      h+="<div class='pz-g'><div class='pz-d'><div class='pz-dd'>"+dd+"</div><div class='pz-dv'><div class='pz-c fx' style='width:auto;aspect-ratio:auto;height:44px;justify-content:start'>"+M.B+"</div><div class='pz-dr'></div><div class='pz-dq'>"+qs+"</div></div></div>"+
        "<div class='pz-lab'>RESTE</div><div class='pz-rs'>"+rs+"</div></div>";
    }else{
      h+="<div class='pz-g' style='--n:"+M.n+"'>";
      M.rows.forEach(function(r){
        if(r.t==="ligne"){h+="<div class='pz-ln'></div>";return;}
        h+="<div class='pz-row' style='--n:"+M.n+"'><div class='pz-sg'>"+esc(r.sg)+"</div>"+r.cells.map(cell).join("")+"</div>";});
      h+="</div>";
    }
    h+="<div class='bt-msg "+P.cls+"'>"+esc(P.msg)+"</div>";
    if(P.reveler||P.h>0){
      var n=P.reveler?M.steps.length:Math.min(P.h,M.steps.length);
      h+="<div class='pz-etp'>"+M.steps.slice(0,n).map(function(t,i){return "<p><b>"+(i+1)+".</b> "+esc(t)+"</p>";}).join("")+(P.reveler?"<div class='rp'>Réponse : "+esc(M.rep)+"</div>":"")+"</div>";}
    h+="<div class='bt-btns' style='grid-template-columns:1fr;margin-top:6px'><div class='or' onclick='BAT.nouvelle()'>✏️ NOUVELLE OPÉRATION</div></div>";
    corps(h,garder);
    dock(kp()+"<div class='bt-btns' style='margin:0'><div class='or' onclick='BAT.indice()'>💡 INDICE</div><div class='go' onclick='BAT.verif()'>✔ VÉRIFIER</div><div class='ro' onclick='BAT.montre()'>👁 MONTRE-MOI</div></div>");
  }
  function pzRendre(garder){if(P.ph==="saisie")pzSaisie(garder);else pzPose(garder);}
  function pzOuvrir(){P=pzVide("+");$("prmTitre").textContent="POSER UNE OPÉRATION";pzRendre();}
  function suivantId(id){var o=P.M.ordre,i=o.indexOf(id);return i>=0&&i<o.length-1?o[i+1]:id;}
  function precedentId(id){var o=P.M.ordre,i=o.indexOf(id);return i>0?o[i-1]:id;}
  /* ------------------------------------------------ interface publique */
  return {
    ouvrir:function(n){niv=Math.max(0,Math.min(4,parseInt(n,10)||0));mode=niv===0?"cp":"pose";if(mode==="cp")cpOuvrir();else pzOuvrir();},
    reprendre:function(n){n=Math.max(0,Math.min(4,parseInt(n,10)||0));var m=n===0?"cp":"pose";
      if(m===mode&&((m==="cp"&&C)||(m==="pose"&&P))){niv=n;$("prmTitre").textContent=m==="cp"?"MES BÂTONNETS":"POSER UNE OPÉRATION";if(m==="cp")cpRendre();else pzRendre();}
      else BAT.ouvrir(n);},
    cacher:function(){dock("");var a=$("batAide");if(a)a.classList.remove("on");},
    aide:function(o){$("batAide").innerHTML=mode==="cp"?
      "<h4>MES BÂTONNETS</h4><p>Un bâtonnet = 1. Pour <b>ajouter</b>, touche ➕ 1, ➕ 5 ou ➕ 10 en bas. Pour <b>retirer</b>, touche un bâtonnet : il part dans la corbeille rouge.</p><p>🟦 bâtonnets seuls (unités) · 🟧 paquets de 10 · 🟥 retirés · 🟩 bonne réponse.</p><p>Exemple : −8 + 10 → j'ajoute 10 bâtonnets, je retire 8, il en reste 2 !</p><p>Touche 🎲 DÉFI pour un calcul à trouver, puis ✔ VÉRIFIER.</p><div class='atl-big sec' style='text-align:center' onclick='BAT.aide(false)'>J'AI COMPRIS</div>":
      "<h4>POSER UNE OPÉRATION</h4><p>1. Choisis +, −, × ou ÷. 2. Écris tes deux nombres (touche un nombre, puis le pavé). 3. Touche ✏️ POSER.</p><p>L'opération se pose en colonnes. Touche une case et écris le chiffre. Les petites cases pointillées servent à noter tes retenues (elles ne sont pas corrigées).</p><p>💡 INDICE te donne l'étape suivante, ✔ VÉRIFIER colore tes cases, 👁 MONTRE-MOI explique tout.</p><div class='atl-big sec' style='text-align:center' onclick='BAT.aide(false)'>J'AI COMPRIS</div>";
      $("batAide").classList.toggle("on",!!o);},
    /* bâtonnets */
    add:function(k){if(C.n+k>MAXB){C.msg="Ça fait beaucoup de bâtonnets ! Retires-en quelques-uns.";C.cls="ko";cpRendre(true);return;}
      snap();C.n+=k;C.aj+=k;jr("+",k);C.nouv=k;C.cls="";C.msg="";cpRendre(true);},
    ret:function(){if(C.n<=0)return;snap();C.n--;C.re++;jr("-",1);C.cls="";C.msg="";cpRendre(true);},
    annuler:function(){var s=C.h.pop();if(!s)return;C.n=s.n;C.aj=s.aj;C.re=s.re;C.jr=s.jr;C.cls="";C.msg="";cpRendre(true);},
    vider:function(){var e=C.exo;C=cpVide();C.exo=e;cpRendre();},
    defi:function(){C=cpVide();C.exo=cpExo();cpRendre();},
    libre:function(){C=cpVide();cpRendre();},
    indice:function(){if(mode==="cp"){C.ind=C.exo?C.exo.plan:"";cpRendre(true);}else{if(P.ph!=="pose")return;P.h=Math.min(P.h+1,P.M.steps.length);P.msg="";P.cls="";pzRendre(true);}},
    verif:function(){
      if(mode==="cp"){if(!C.exo)return;C.essais++;var n=C.n;
        if(n===C.exo.rep){C.fini=true;C.cls="ok";C.msg="🎉 Bravo ! "+C.exo.q+" = "+n+". Il reste bien "+n+" bâtonnet"+sg(n)+".";}
        else{C.cls="ko";C.msg="Il reste "+n+" bâtonnet"+sg(n)+", ce n'est pas ça. Recompte ce que tu as ajouté (+) et retiré (−)."+(C.essais>=2?" Aide : "+C.exo.plan:"");}
        cpRendre(true);return;}
      if(P.ph!=="pose")return;
      var v=PZ.verifier(P.M,P.vals);P.verif=v;
      if(v.ok){P.cls="ok";P.msg="🎉 Bravo ! "+P.M.A+" "+SIG[P.op]+" "+P.M.B+" = "+P.M.rep;}
      else{P.cls="ko";P.msg=v.mauvais.length+" case"+sg(v.mauvais.length)+" à revoir (en rouge)."+(v.vides?" Certaines sont encore vides.":"")+" Touche 💡 pour un indice.";}
      pzRendre(true);},
    /* opérations posées */
    op:function(o){P.op=o;P.A="";P.B="";P.sel="A";P.msg="";P.cls="";pzRendre();},
    sel:function(s){P.sel=s;pzRendre(true);},
    k:function(d){
      if(P.ph==="saisie"){var L=PZ.lim(P.op,niv),m=P.sel==="A"?L[0]:L[1],v=P[P.sel];
        if(v==="0")v="";if(v.length>=m){P.msg="Maximum "+m+" chiffre"+sg(m)+" ici.";P.cls="ko";pzRendre(true);return;}
        P[P.sel]=v+d;P.msg="";P.cls="";pzRendre(true);return;}
      if(!P.foc)return;P.vals[P.foc]=String(d);P.verif=null;P.msg="";P.cls="";
      if(P.M.att[P.foc])P.foc=suivantId(P.foc);pzRendre(true);},
    eff:function(){
      if(P.ph==="saisie"){P[P.sel]=P[P.sel].slice(0,-1);P.msg="";P.cls="";pzRendre(true);return;}
      if(!P.foc)return;
      if(P.vals[P.foc]){delete P.vals[P.foc];}else if(P.M.att[P.foc]){P.foc=precedentId(P.foc);delete P.vals[P.foc];}
      P.verif=null;pzRendre(true);},
    rep:function(){var er=PZ.valide(P.op,P.A,P.B);if(er){P.msg=er;P.cls="ko";pzRendre(true);return;}
      P.msg=PZ.reponse(P.op,+P.A,+P.B).texte;P.cls="ok";pzRendre(true);},
    exemple:function(){var e=PZ.exemple(P.op,niv);P.A=String(e[0]);P.B=String(e[1]);P.msg="";P.cls="";pzRendre(true);},
    poser:function(){var er=PZ.valide(P.op,P.A,P.B);if(er){P.msg=er;P.cls="ko";pzRendre(true);return;}
      P.M=PZ.construire(P.op,+P.A,+P.B);P.vals={};P.foc=P.M.ordre[0]||null;P.h=0;P.reveler=false;P.verif=null;P.msg="";P.cls="";P.ph="pose";pzRendre();},
    foc:function(id){P.foc=id;pzRendre(true);},
    montre:function(){P.reveler=true;P.verif=null;for(var id in P.M.att){var a=P.M.att[id];P.vals[id]=a.filter(function(x){return x!=="";})[0]||"";}
      P.verif=PZ.verifier(P.M,P.vals);P.cls="ok";P.msg="Voilà la correction, avec les étapes expliquées.";pzRendre(true);},
    nouvelle:function(){var op=P.op;P=pzVide(op);pzRendre();},
    _t:{PZ:PZ}
  };
})();
"""
