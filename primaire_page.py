# -*- coding: utf-8 -*-
"""
primaire_page.py — Maths du primaire (page HTML/JS de la surcouche de Locky, mode « prm »).

 * PRIM : 8 familles d'exercices d'algèbre générés hors ligne, de CP à CM2 (cases vides, balance, fruits mystères, suites,
          nombre mystère, histoires des Comores, formes, mesures) ; 16 000 questions testées automatiquement ;
 * PRM  : mission de 5 questions, pavé numérique géant (aucun clavier système), indices progressifs, étoiles, série de jours, trophées.
"""

CSS = r"""
#prm{display:none;position:absolute;inset:0}
body.m-prm #prm{display:block}
#prmCorps{padding:10px 12px 8px}
.prm-top{display:flex;gap:10px;margin-bottom:10px}
.prm-flam{flex:1;display:flex;flex-direction:column;align-items:center;padding:10px 4px;font-size:30px;line-height:1;border:1px solid var(--or);background:linear-gradient(135deg,rgba(255,176,0,.16),rgba(255,43,214,.08));border-radius:12px;box-shadow:0 0 14px rgba(255,176,0,.2)}
.prm-flam.e{border-color:var(--cy);background:linear-gradient(135deg,rgba(0,240,255,.14),rgba(57,255,136,.07));box-shadow:0 0 14px rgba(0,240,255,.2)}
.prm-flam b{font-size:28px;color:var(--or);text-shadow:0 0 10px var(--or)}.prm-flam.e b{color:var(--cy);text-shadow:0 0 10px var(--cy)}
.prm-flam small{font-size:9.5px;color:var(--mut);letter-spacing:.05em}
.prm-chips{display:flex;gap:5px;margin-bottom:10px}
.prm-chips span{flex:1;padding:9px 2px;text-align:center;font:800 13px ui-monospace,monospace;color:var(--mut);border:1px solid #3a2f63;border-radius:8px;touch-action:manipulation}
.prm-chips span.on{color:#06130b;background:linear-gradient(135deg,#39ff88,#00f0ff);border-color:var(--ok);box-shadow:0 0 10px rgba(57,255,136,.45)}
.prm-jour{display:flex;gap:12px;align-items:center;padding:14px;margin-bottom:6px;border:2px solid var(--mg);background:linear-gradient(135deg,rgba(255,43,214,.22),rgba(0,240,255,.12));border-radius:14px;touch-action:manipulation;box-shadow:0 0 18px rgba(255,43,214,.3)}
.prm-jour:active{transform:scale(.98)}
.prm-jour.fait{border-color:var(--ok);background:linear-gradient(135deg,rgba(57,255,136,.18),rgba(0,240,255,.08));box-shadow:0 0 14px rgba(57,255,136,.25)}
.prm-jg{flex:none;font-size:36px}.prm-jour b{display:block;font-size:16px;color:#fff;margin-bottom:3px}.prm-jour span{font-size:12px;line-height:1.4;color:#e0e2ff}
.prm-sec{margin:14px 0 8px;font-size:12px;letter-spacing:.2em;color:var(--mg);text-transform:uppercase}
.prm-grid{display:grid;grid-template-columns:1fr 1fr;gap:9px}
.prm-jeu{padding:14px 8px;text-align:center;border:2px solid var(--cj,#3a2f63);border-radius:14px;background:linear-gradient(160deg,var(--cf,#17122f),#0d0a1e);touch-action:manipulation;color:#fff}
.prm-jeu:active{transform:scale(.95)}.prm-jeu b{display:block;margin:6px 0 4px;font-size:13px}
.prm-ji{font-size:38px;line-height:1;filter:drop-shadow(0 0 8px var(--cj,#fff))}
.prm-et{display:inline-block;letter-spacing:2px}.prm-et i{font-style:normal;font-size:16px;color:#3a2f63}.prm-et i.on{color:#ffd400;text-shadow:0 0 8px #ffb000}
.t_case{--cj:#00f0ff;--cf:#06323a}.t_balance{--cj:#ff2bd6;--cf:#3a0a38}.t_dessin{--cj:#ff5c7a;--cf:#3a1018}.t_suite{--cj:#b388ff;--cf:#22123f}
.t_mystere{--cj:#39ff88;--cf:#0a3a22}.t_histoire{--cj:#ffb000;--cf:#3a2a06}.t_forme{--cj:#4dabff;--cf:#0b2440}.t_mesure{--cj:#ff8a3d;--cf:#3a1c08}
.prm-bds{display:grid;grid-template-columns:repeat(3,1fr);gap:7px}
.prm-bd{padding:9px 3px;text-align:center;border:1px solid #3a2f63;background:#120f24;border-radius:10px;opacity:.5}
.prm-bd.on{opacity:1;border-color:var(--or);background:rgba(255,176,0,.1);box-shadow:0 0 10px rgba(255,176,0,.25)}
.prm-bd i{display:block;font-style:normal;font-size:24px;margin-bottom:2px}.prm-bd span{font-size:10px;line-height:1.2;color:var(--tx)}
.prm-stat{margin:12px 0 4px;text-align:center;font-size:11px;color:var(--mut)}
.prm-coach{padding:18px 14px;margin-bottom:12px;text-align:center;border:2px solid var(--or);border-radius:14px;background:linear-gradient(160deg,rgba(255,176,0,.16),rgba(255,43,214,.08))}
.prm-cc{font-size:56px;line-height:1.1}.prm-coach b{display:block;margin:8px 0;font-size:17px;color:var(--or)}.prm-coach p{margin:0;font-size:14px;line-height:1.6;color:#fff}
.prm-dots{display:flex;gap:8px;justify-content:center;margin:2px 0 12px}
.prm-dots span{width:30px;height:9px;border-radius:5px;background:#2a2248}
.prm-dots span.cur{background:var(--cy);box-shadow:0 0 8px var(--cy)}.prm-dots span.ok{background:var(--ok)}.prm-dots span.ko{background:var(--ro)}
.prm-qc{padding:14px 12px;margin-bottom:8px;text-align:center;border:2px solid var(--cj,#3a2f63);border-radius:14px;background:linear-gradient(160deg,var(--cf,#17122f),#0d0a1e)}
.prm-qt{margin-bottom:10px;font-size:11px;letter-spacing:.1em;color:var(--cj,var(--mut))}
.prm-txt{font-size:17px;line-height:1.55;color:#fff;font-weight:700}
.prm-eq{margin:8px 0 2px;font:800 30px ui-monospace,Menlo,Consolas,monospace;color:#fff;letter-spacing:.04em}
.prm-case{display:inline-block;min-width:1.5em;padding:0 8px;margin:0 2px;color:#06130b;background:linear-gradient(135deg,#ffd400,#ffb000);border-radius:10px;box-shadow:0 0 14px rgba(255,212,0,.6)}
.prm-lignes{margin:6px 0;font-size:28px;line-height:1.7;color:#fff;font-weight:800}.prm-quest{margin-top:6px;font-size:22px;font-weight:800;color:#ffd400}
.prm-suite{display:flex;flex-wrap:wrap;gap:7px;justify-content:center;margin:12px 0}
.prm-suite span{min-width:46px;padding:10px 6px;font:800 22px ui-monospace,monospace;color:#fff;border:2px solid var(--cj);border-radius:12px;background:rgba(255,255,255,.07)}
.prm-suite span.trou{color:#06130b;background:linear-gradient(135deg,#ffd400,#ffb000);border-color:#ffd400}
.prm-bal{display:flex;align-items:flex-end;justify-content:center;gap:4px;margin:10px 0 4px}
.prm-pl{flex:1;min-width:0}.prm-tl{display:flex;flex-wrap:wrap;gap:5px;justify-content:center;align-items:flex-end;min-height:62px;padding-bottom:3px}
.prm-pan{height:8px;border-radius:0 0 40px 40px;background:linear-gradient(90deg,var(--mg),var(--cy));box-shadow:0 0 10px var(--mg)}
.prm-tuile{position:relative;min-width:44px;padding:11px 8px;font:800 20px ui-monospace,monospace;color:#fff;border:2px solid #fff;border-radius:10px;background:rgba(255,255,255,.1)}
.prm-tuile.sac{border-color:#ffd400;background:rgba(255,212,0,.14);font-size:26px;padding:6px 6px 14px}
.prm-tuile.sac em{position:absolute;left:0;right:0;bottom:1px;font:800 15px ui-monospace,monospace;color:#ffd400;font-style:normal}
.prm-tuile.tot{border-color:var(--ok);color:#8dffb8;background:rgba(57,255,136,.12)}
.prm-pivot{flex:none;display:flex;flex-direction:column;align-items:center;font-size:34px;line-height:1;padding-bottom:0}.prm-pivot small{font-size:18px;color:var(--ok)}
.prm-rect{width:min(100%,260px);height:auto;margin:6px auto 0;display:block}
.prm-rect rect{fill:rgba(77,171,255,.15);stroke:#4dabff;stroke-width:3}.prm-rect text{fill:#ffd400;font:800 15px ui-monospace,monospace}
.prm-hint{margin:6px 0;padding:8px 10px;font-size:13px;line-height:1.5;color:#ffe9a8;border:1px dashed var(--or);border-radius:10px;background:rgba(255,176,0,.08);text-align:left}
.prm-fb{min-height:0;margin:6px 0;font-size:14px;line-height:1.5;color:#e0e2ff;text-align:center}
.prm-fb:not(:empty){padding:10px;border:1px solid #3a2f63;border-radius:10px}
.prm-fb.ok{border-color:var(--ok);background:rgba(57,255,136,.1);color:#b8ffd2;font-weight:700}.prm-fb.ko{border-color:var(--ro);background:rgba(255,59,92,.1);color:#ffc0cb}.prm-fb.cq{border-color:var(--or);background:rgba(255,176,0,.1)}
.prm-fb small{display:block;margin-top:4px;font-weight:400;color:#e0e2ff}
#prmDock{flex:none;display:none;border-top:2px solid var(--mg);background:linear-gradient(180deg,#0c0818,#07060f);padding:8px 10px 10px}
#prmAns{margin:0 auto 8px;max-width:220px;padding:8px;text-align:center;font:800 34px ui-monospace,monospace;color:#fff;border:2px solid var(--cy);border-radius:12px;background:#0b0818;box-shadow:0 0 12px rgba(0,240,255,.35)}
#prmAns.vide{color:#4a4470}#prmAns.sec{animation:prmsec .35s}
@keyframes prmsec{0%,100%{transform:none}20%,60%{transform:translateX(-9px)}40%,80%{transform:translateX(9px)}}
.prm-act{display:flex;gap:7px;margin-bottom:7px}
.prm-act div{flex:1;padding:12px 4px;text-align:center;font:800 14px ui-monospace,monospace;border-radius:10px;touch-action:manipulation}
.prm-act .i{color:var(--or);border:1px solid var(--or);background:rgba(255,176,0,.09)}
.prm-act .v{flex:1.4;color:#06130b;background:linear-gradient(135deg,#39ff88,#14c46a);border:1px solid var(--ok)}
#prmPad{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}
#prmPad div{height:46px;display:grid;place-items:center;font:800 22px ui-monospace,monospace;color:#fff;border:1px solid rgba(0,240,255,.5);background:rgba(0,240,255,.08);border-radius:10px;touch-action:manipulation}
#prmPad div:active{background:rgba(0,240,255,.4);transform:scale(.94)}#prmPad div.eff{color:var(--ro);border-color:var(--ro);background:rgba(255,59,92,.1)}
#prmNext{display:none;padding:15px;text-align:center;font:800 15px ui-monospace,monospace;color:#06130b;background:linear-gradient(135deg,#ffd400,#ffb000);border-radius:12px;touch-action:manipulation;box-shadow:0 0 14px rgba(255,212,0,.5)}
.prm-fin{padding:6px 0;text-align:center}.prm-grand{font-size:64px;line-height:1.1}.prm-bigs .prm-et i{font-size:46px}
.prm-fin b{display:block;margin:8px 0;font-size:18px;color:#fff}.prm-fin p{margin:0 0 8px;font-size:14px;line-height:1.5;color:#e0e2ff}
.prm-gain{margin:6px 0 10px;font:800 15px ui-monospace,monospace;color:var(--cy)}
.prm-nv{margin-bottom:10px}.prm-nv span{display:block;margin:5px 0;padding:8px;font-size:13px;color:#ffe9a8;border:1px solid var(--or);border-radius:10px;background:rgba(255,176,0,.1)}
#prmToast{position:absolute;left:12px;right:12px;top:58px;z-index:20;padding:10px 12px;font-size:13px;line-height:1.5;color:#fff;border:1px solid var(--or);background:rgba(18,12,36,.97);border-radius:10px;opacity:0;transform:translateY(-14px);pointer-events:none;transition:all .25s}
#prmToast.on{opacity:1;transform:none}
"""

HTML = r"""
<div id="prm" class="cadre"><div class="int">
  <div class="tete"><div class="bt" onclick="PRM.retour()">‹</div><div class="t" id="prmTitre">MATHS DU PRIMAIRE</div><div class="bt" onclick="PRM.aide(true)">?</div></div>
  <div class="corps" id="prmCorps"></div>
  <div id="prmToast"></div>
  <div id="prmDock">
    <div id="prmAns" class="vide">?</div>
    <div class="prm-act" id="prmAct"><div class="i" id="prmIndB" onclick="PRM.ind()">💡 Indice</div><div class="v" onclick="PRM.val()">✔ Valider</div></div>
    <div id="prmPad"><div onclick="PRM.k(1)">1</div><div onclick="PRM.k(2)">2</div><div onclick="PRM.k(3)">3</div><div onclick="PRM.k(4)">4</div><div onclick="PRM.k(5)">5</div><div onclick="PRM.k(6)">6</div><div onclick="PRM.k(7)">7</div><div onclick="PRM.k(8)">8</div><div onclick="PRM.k(9)">9</div><div class="eff" onclick="PRM.eff()">⌫</div><div onclick="PRM.k(0)">0</div><div onclick="PRM.val()">✔</div></div>
    <div id="prmNext" onclick="PRM.suiv()">QUESTION SUIVANTE ▶</div>
  </div>
  <div id="batDock"></div>
  <div class="atl-feuille" id="batAide"></div>
  <div class="atl-feuille" id="prmAide"><h4>COMMENT JOUER</h4>
    <p>Dans chaque exercice, un nombre est caché : à toi de le trouver !</p>
    <p>🔲 <b>Cases vides</b> : trouve le nombre qui va dans la case jaune.<br>⚖️ <b>La balance</b> : les deux plateaux pèsent pareil.<br>🍎 <b>Fruits mystères</b> : chaque fruit cache un nombre.<br>🧩 <b>Les suites</b> : trouve la règle et le nombre manquant.<br>🕵️ <b>Nombre mystère</b> : refais le chemin à l'envers.</p>
    <p>⭐ Une étoile = réussi du premier coup, sans indice. 3 étoiles pour une mission sans faute. Joue chaque jour pour garder ta série 🔥</p>
    <div class="atl-big sec" style="text-align:center" onclick="PRM.aide(false)">J'AI COMPRIS</div></div>
</div></div>
"""

JS = r"""
var PRIM=(function(){
  var NIV=['CP','CE1','CE2','CM1','CM2'];
  var TYPES={case:['🔲','Cases vides'],balance:['⚖️','La balance'],dessin:['🍎','Fruits mystères'],suite:['🧩','Les suites'],mystere:['🕵️','Nombre mystère'],histoire:['🧺','Histoires des Comores'],forme:['📐','Les formes'],mesure:['📏','Mesures et temps']};
  var ORDRE=['case','balance','dessin','suite','mystere','histoire','forme','mesure'];
  function hash(s){var h=2166136261;for(var i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619);}return h>>>0;}
  function rng(seed){var a=seed>>>0;return function(){a=(a+0x6D2B79F5)|0;var t=Math.imul(a^(a>>>15),1|a);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296;};}
  function ent(r,a,b){return a+Math.floor(r()*(b-a+1));}
  function pick(r,t){return t[Math.floor(r()*t.length)];}
  var Q='▢';
  function inconnue(l){return l===4?'x':Q;}
  // ------------------------------------------------------------ 1. cases vides
  function gCase(r,l){
    var u=inconnue(l),a,b,c,x,f;
    if(l===0){f=ent(r,0,3);a=ent(r,1,9);x=ent(r,1,20-a);b=a+x;
      if(f===0)return q(a+' + '+u+' = '+b,x,function(v){return a+v===b;},['Combien faut-il ajouter à '+a+' pour arriver à '+b+' ?','Calcule '+b+' − '+a+'.'],a+' + '+x+' = '+b+', donc '+u+' = '+b+' − '+a+' = '+x+'.');
      if(f===1)return q(u+' + '+a+' = '+b,x,function(v){return v+a===b;},['Quel nombre, avec '+a+' de plus, fait '+b+' ?','Calcule '+b+' − '+a+'.'],u+' = '+b+' − '+a+' = '+x+'.');
      if(f===2){b=ent(r,5,20);x=ent(r,1,b-1);c=b-x;return q(b+' − '+u+' = '+c,x,function(v){return b-v===c;},['Combien faut-il enlever à '+b+' pour qu\'il reste '+c+' ?','Calcule '+b+' − '+c+'.'],u+' = '+b+' − '+c+' = '+x+'.');}
      a=ent(r,1,9);c=ent(r,1,20-a);x=a+c;return q(u+' − '+a+' = '+c,x,function(v){return v-a===c;},['Quel nombre, quand on lui enlève '+a+', donne '+c+' ?','Fais l\'inverse : '+c+' + '+a+'.'],u+' = '+c+' + '+a+' = '+x+'.');}
    if(l===1){f=ent(r,0,3);
      if(f===0){a=ent(r,10,60);x=ent(r,5,99-a);b=a+x;return q(a+' + '+u+' = '+b,x,function(v){return a+v===b;},['Cherche ce qu\'il faut ajouter à '+a+' pour obtenir '+b+'.','Calcule '+b+' − '+a+'.'],u+' = '+b+' − '+a+' = '+x+'.');}
      if(f===1){b=ent(r,30,100);x=ent(r,5,b-5);c=b-x;return q(b+' − '+u+' = '+c,x,function(v){return b-v===c;},['Combien faut-il enlever à '+b+' pour garder '+c+' ?','Calcule '+b+' − '+c+'.'],u+' = '+b+' − '+c+' = '+x+'.');}
      a=pick(r,[2,5,10]);x=ent(r,2,10);b=a*x;
      if(f===2)return q(a+' × '+u+' = '+b,x,function(v){return a*v===b;},['Combien de fois '+a+' dans '+b+' ?','Pense à la table de '+a+'.'],a+' × '+x+' = '+b+', donc '+u+' = '+x+'.');
      return q(u+' × '+a+' = '+b,x,function(v){return v*a===b;},['Dans la table de '+a+', quel résultat est '+b+' ?','Compte de '+a+' en '+a+' jusqu\'à '+b+'.'],x+' × '+a+' = '+b+'.');}
    if(l===2){f=ent(r,0,3);
      if(f===0){a=ent(r,2,9);x=ent(r,2,10);b=a*x;return q(a+' × '+u+' = '+b,x,function(v){return a*v===b;},['Cherche dans la table de '+a+' le résultat '+b+'.','Fais '+b+' ÷ '+a+'.'],b+' ÷ '+a+' = '+x+'.');}
      if(f===1){a=ent(r,2,9);c=ent(r,2,10);x=a*c;return q(u+' ÷ '+a+' = '+c,x,function(v){return v/a===c;},['Quel nombre partagé en '+a+' parts donne '+c+' dans chaque part ?','Fais '+c+' × '+a+'.'],u+' = '+c+' × '+a+' = '+x+'.');}
      if(f===2){c=ent(r,2,9);x=ent(r,2,10);b=c*x;return q(b+' ÷ '+u+' = '+c,x,function(v){return b/v===c;},['En combien de parts partage-t-on '+b+' pour avoir '+c+' dans chaque ?','Fais '+b+' ÷ '+c+'.'],u+' = '+b+' ÷ '+c+' = '+x+'.');}
      a=ent(r,20,120);x=ent(r,10,150);b=a+x;return q(a+' + '+u+' = '+b,x,function(v){return a+v===b;},['Cherche ce qu\'il manque à '+a+' pour faire '+b+'.','Calcule '+b+' − '+a+'.'],u+' = '+b+' − '+a+' = '+x+'.');}
    if(l===3){f=ent(r,0,3);
      if(f===0){a=ent(r,100,600);x=ent(r,50,999-a);b=a+x;return q(a+' + '+u+' = '+b,x,function(v){return a+v===b;},['Quel nombre faut-il ajouter à '+a+' pour obtenir '+b+' ?','Calcule '+b+' − '+a+'.'],u+' = '+b+' − '+a+' = '+x+'.');}
      if(f===1){a=ent(r,6,12);x=ent(r,2,12);b=a*x;return q(a+' × '+u+' = '+b,x,function(v){return a*v===b;},['Combien de fois '+a+' dans '+b+' ?','Fais '+b+' ÷ '+a+'.'],b+' ÷ '+a+' = '+x+'.');}
      if(f===2){a=ent(r,2,9);c=ent(r,4,25);x=a*c;return q(u+' ÷ '+a+' = '+c,x,function(v){return v/a===c;},['Pour retrouver le nombre de départ, fais l\'inverse d\'une division.','Fais '+c+' × '+a+'.'],u+' = '+c+' × '+a+' = '+x+'.');}
      b=ent(r,300,999);x=ent(r,50,b-50);c=b-x;return q(b+' − '+u+' = '+c,x,function(v){return b-v===c;},['Combien faut-il enlever à '+b+' pour garder '+c+' ?','Calcule '+b+' − '+c+'.'],u+' = '+b+' − '+c+' = '+x+'.');}
    // CM2 : la lettre x remplace le nombre caché
    f=ent(r,0,3);
    if(f===0){a=ent(r,10,200);x=ent(r,10,300);b=a+x;return q('x + '+a+' = '+b,x,function(v){return v+a===b;},['x est le nombre caché. Pour l\'isoler, enlève '+a+' des deux côtés.','x = '+b+' − '+a+'.'],'x = '+b+' − '+a+' = '+x+'.');}
    if(f===1){a=ent(r,2,15);x=ent(r,2,20);b=a*x;return q(a+' × x = '+b,x,function(v){return a*v===b;},['Pour isoler x, divise les deux côtés par '+a+'.','x = '+b+' ÷ '+a+'.'],'x = '+b+' ÷ '+a+' = '+x+'.');}
    if(f===2){a=ent(r,2,12);c=ent(r,3,30);x=a*c;return q('x ÷ '+a+' = '+c,x,function(v){return v/a===c;},['Fais l\'opération inverse : multiplie par '+a+'.','x = '+c+' × '+a+'.'],'x = '+c+' × '+a+' = '+x+'.');}
    a=ent(r,50,400);x=ent(r,10,a-10);c=a-x;return q(a+' − x = '+c,x,function(v){return a-v===c;},['Combien faut-il enlever à '+a+' pour garder '+c+' ?','x = '+a+' − '+c+'.'],'x = '+a+' − '+c+' = '+x+'.');
  }
  function q(eq,rep,ctrl,ind,expl,extra){var o={eq:eq,rep:rep,ctrl:ctrl,ind:ind,expl:expl};if(extra)for(var k in extra)o[k]=extra[k];return o;}
  // ------------------------------------------------------------ 2. la balance
  function gBalance(r,l){
    var a,b,x,k;
    if(l===0){a=ent(r,1,9);x=ent(r,1,20-a);b=a+x;k=1;}
    else if(l===1){a=ent(r,5,30);x=ent(r,3,60-a);b=a+x;k=1;}
    else if(l===2){a=0;x=ent(r,2,20);k=2;b=2*x;}
    else if(l===3){a=ent(r,3,25);x=ent(r,2,25);k=2;b=2*x+a;}
    else{a=ent(r,3,30);x=ent(r,2,20);k=3;b=3*x+a;}
    var gauche=[];for(var i=0;i<k;i++)gauche.push('?');if(a)gauche.push(String(a));
    var ind=a?['Enlève '+a+' sur chaque plateau : la balance reste équilibrée.',k>1?'Il reste '+(b-a)+' à partager en '+k+' parts égales.':'Calcule '+b+' − '+a+'.']:['Les '+k+' sacs mystères pèsent pareil : partage '+b+' en '+k+'.','Fais '+b+' ÷ '+k+'.'];
    var ex=a?(k>1?'On enlève '+a+' : '+k+' × ? = '+(b-a)+', donc ? = '+x+'.':'? = '+b+' − '+a+' = '+x+'.'):k+' × ? = '+b+', donc ? = '+b+' ÷ '+k+' = '+x+'.';
    return q(null,x,function(v){return k*v+a===b;},ind,ex,{vis:{kind:'bal',g:gauche,d:String(b)},txt:'La balance est équilibrée. Chaque ? est un sac du même poids. Quel est le poids d\'un sac ?'});
  }
  // ------------------------------------------------------------ 3. fruits mystères
  function gDessin(r,l){
    var P=['🍎','🍌','🥭','🍍','🥥','🍊'],i=ent(r,0,P.length-1),s=P[i],t=P[(i+1+ent(r,0,P.length-2))%P.length],x,y,a,b,L;
    if(l===0){x=ent(r,1,9);b=2*x;L=[s+' + '+s+' = '+b];return q(null,x,function(v){return 2*v===b;},['Deux '+s+' pèsent '+b+' ensemble.','Partage '+b+' en 2.'],s+' + '+s+' = '+b+', donc '+s+' = '+b+' ÷ 2 = '+x+'.',{lignes:L,quest:s+' = ?'});}
    if(l===1){x=ent(r,2,10);b=3*x;L=[s+' + '+s+' + '+s+' = '+b];return q(null,x,function(v){return 3*v===b;},['Il y a 3 '+s+' qui valent '+b+' en tout.','Fais '+b+' ÷ 3.'],b+' ÷ 3 = '+x+'.',{lignes:L,quest:s+' = ?'});}
    if(l===2){x=ent(r,2,15);a=ent(r,2,15);b=2*x+a;L=[s+' + '+s+' + '+a+' = '+b];return q(null,x,function(v){return 2*v+a===b;},['Enlève d\'abord '+a+' : il reste '+(b-a)+' pour les deux '+s+'.','Partage '+(b-a)+' en 2.'],'2 × '+s+' = '+b+' − '+a+' = '+(b-a)+', donc '+s+' = '+x+'.',{lignes:L,quest:s+' = ?'});}
    if(l===3){x=ent(r,3,20);a=ent(r,3,25);b=3*x+a;L=[s+' + '+s+' + '+s+' + '+a+' = '+b];return q(null,x,function(v){return 3*v+a===b;},['Retire '+a+' des deux côtés.','Il reste 3 '+s+' = '+(b-a)+'. Partage en 3.'],'3 × '+s+' = '+(b-a)+', donc '+s+' = '+x+'.',{lignes:L,quest:s+' = ?'});}
    x=ent(r,2,20);y=ent(r,2,20);var s1=2*x,s2=x+y;L=[s+' + '+s+' = '+s1,s+' + '+t+' = '+s2];
    return q(null,y,function(v){return 2*x===s1&&x+v===s2;},['Avec la 1re ligne, trouve d\'abord combien vaut '+s+'.',s+' = '+x+'. Que vaut '+t+' dans la 2e ligne ?'],s+' = '+s1+' ÷ 2 = '+x+' ; puis '+t+' = '+s2+' − '+x+' = '+y+'.',{lignes:L,quest:t+' = ?'});
  }
  // ------------------------------------------------------------ 4. suites
  function gSuite(r,l){
    var t=[],pas,d,reg,h=ent(r,2,4),n=5;
    if(l===0){pas=pick(r,[1,2,5,10]);d=ent(r,0,10);for(var i=0;i<n;i++)t.push(d+i*pas);reg='On avance de '+pas+' à chaque fois.';}
    else if(l===1){pas=ent(r,2,10);d=ent(r,0,30);for(var i1=0;i1<n;i1++)t.push(d+i1*pas);reg='On ajoute '+pas+' à chaque fois.';}
    else if(l===2){pas=ent(r,3,12);if(r()<0.4){d=ent(r,60,120);for(var i2=0;i2<n;i2++)t.push(d-i2*pas);reg='On enlève '+pas+' à chaque fois.';}else{d=ent(r,0,40);for(var i3=0;i3<n;i3++)t.push(d+i3*pas);reg='On ajoute '+pas+' à chaque fois.';}}
    else if(l===3){if(r()<0.5){d=ent(r,1,5);for(var i4=0;i4<n;i4++)t.push(d*Math.pow(2,i4));reg='On double à chaque fois (× 2).';}else{pas=ent(r,15,60);d=ent(r,0,100);for(var i5=0;i5<n;i5++)t.push(d+i5*pas);reg='On ajoute '+pas+' à chaque fois.';}}
    else{var m=r();if(m<0.35){d=ent(r,1,4);var rt=pick(r,[2,3]);for(var i6=0;i6<n;i6++)t.push(d*Math.pow(rt,i6));reg='On multiplie par '+rt+' à chaque fois.';}
      else if(m<0.7){for(var i7=1;i7<=n;i7++)t.push(i7*i7);reg='Ce sont les carrés : 1×1, 2×2, 3×3…';}
      else{pas=ent(r,25,90);d=ent(r,100,300);for(var i8=0;i8<n;i8++)t.push(d-i8*pas);reg='On enlève '+pas+' à chaque fois.';if(t[n-1]<0){t=[];for(var i9=0;i9<n;i9++)t.push(500+i9*pas);reg='On ajoute '+pas+' à chaque fois.';}}}
    var cache=ent(r,1,n-1),rep=t[cache],aff=t.map(function(v,i){return i===cache?Q:String(v);}).join(' ,  ');
    var dif=t[1]-t[0];
    return q(null,rep,function(v){var c=t.slice();c[cache]=v;return c.join()===t.join();},['Regarde de combien on passe d\'un nombre au suivant.',reg],reg+' Le nombre qui manque est '+rep+'.',{txt:'Complète la suite de nombres :',suiteTxt:aff});
  }
  // ------------------------------------------------------------ 5. nombre mystère
  function gMystere(r,l){
    var a,b,x,m,f;
    if(l===0){a=ent(r,1,9);x=ent(r,1,20-a);b=a+x;return q(null,x,function(v){return v+a===b;},['Refais le chemin à l\'envers : fais le contraire de « j\'ajoute '+a+' ».','Calcule '+b+' − '+a+'.'],x+' + '+a+' = '+b+'.',{txt:'Je pense à un nombre. Je lui ajoute '+a+'. J\'obtiens '+b+'. Quel est mon nombre ?'});}
    if(l===1){a=ent(r,5,30);c0:{var c=ent(r,5,70);x=a+c;}return q(null,x,function(v){return v-a===c;},['Pour revenir au départ, fais le contraire d\'enlever.','Calcule '+c+' + '+a+'.'],x+' − '+a+' = '+c+'.',{txt:'Je pense à un nombre. Je lui enlève '+a+'. J\'obtiens '+c+'. Quel est mon nombre ?'});}
    if(l===2){x=ent(r,3,25);if(r()<0.5){b=2*x;return q(null,x,function(v){return 2*v===b;},['Le double, c\'est × 2. Fais le contraire.','Fais '+b+' ÷ 2.'],'2 × '+x+' = '+b+'.',{txt:'Je pense à un nombre. Je calcule son double. J\'obtiens '+b+'. Quel est mon nombre ?'});}
      m=ent(r,3,5);b=m*x;return q(null,x,function(v){return m*v===b;},['Fais le contraire d\'une multiplication par '+m+'.','Fais '+b+' ÷ '+m+'.'],m+' × '+x+' = '+b+'.',{txt:'Je pense à un nombre. Je le multiplie par '+m+'. J\'obtiens '+b+'. Quel est mon nombre ?'});}
    if(l===3){x=ent(r,3,40);a=ent(r,2,20);b=2*x+a;return q(null,x,function(v){return 2*v+a===b;},['Défais les étapes en commençant par la dernière : enlève '+a+'.','Puis divise par 2 : '+(b-a)+' ÷ 2.'],'2 × '+x+' + '+a+' = '+b+'.',{txt:'Je pense à un nombre. Je le double, puis j\'ajoute '+a+'. J\'obtiens '+b+'. Quel est mon nombre ?'});}
    x=ent(r,3,30);m=ent(r,3,6);a=ent(r,2,20);
    if(r()<0.5){b=m*x+a;return q(null,x,function(v){return m*v+a===b;},['Défais les étapes à l\'envers : d\'abord enlève '+a+'.','Puis divise par '+m+' : '+(b-a)+' ÷ '+m+'.'],m+' × '+x+' + '+a+' = '+b+'.',{txt:'Je pense à un nombre. Je le multiplie par '+m+', puis j\'ajoute '+a+'. J\'obtiens '+b+'. Quel est mon nombre ?'});}
    x=ent(r,a+2,a+30);b=m*(x-a);return q(null,x,function(v){return m*(v-a)===b;},['Défais les étapes à l\'envers : d\'abord divise par '+m+'.','Ensuite ajoute '+a+'.'],m+' × ('+x+' − '+a+') = '+b+'.',{txt:'Je pense à un nombre. Je lui enlève '+a+', puis je multiplie le résultat par '+m+'. J\'obtiens '+b+'. Quel est mon nombre ?'});
  }
  // ------------------------------------------------------------ 6. histoires des Comores
  var PERS=[['Amina','F'],['Said','M'],['Fatima','F'],['Ali','M'],['Nadia','F'],['Ibrahim','M'],['Zaïnaba','F'],['Youssouf','M']];
  var OBJ=['mangues','noix de coco','bananes','ananas','mandarines','poissons'];
  function gHistoire(r,l){
    var p=pick(r,PERS),N=p[0],il=p[1]==='F'?'elle':'il',o=pick(r,OBJ),a,b,c,x,pr,t,k,s;
    if(l<=1){var big=l===1;
      if(r()<0.5){a=ent(r,2,big?30:9);x=ent(r,2,big?60:20-a);b=a+x;return q(null,x,function(v){return v+a===b;},['Au début, il y en avait moins qu\'à la fin.','Calcule '+b+' − '+a+'.'],'Au début : '+b+' − '+a+' = '+x+'.',{txt:N+' a des '+o+'. '+(il==='elle'?'Elle':'Il')+' en reçoit '+a+' de plus. Maintenant, '+il+' en a '+b+'. Combien en avait-'+il+' au début ?'});}
      a=ent(r,2,big?30:9);c=ent(r,2,big?60:20-a);x=a+c;return q(null,x,function(v){return v-a===c;},['Au début, il y en avait plus qu\'à la fin.','Calcule '+c+' + '+a+'.'],'Au début : '+c+' + '+a+' = '+x+'.',{txt:N+' a des '+o+'. '+(il==='elle'?'Elle':'Il')+' en donne '+a+' à son ami. Il lui en reste '+c+'. Combien en avait-'+il+' au début ?'});}
    if(l===2){k=ent(r,2,9);x=ent(r,2,10);t=k*x;return q(null,x,function(v){return k*v===t;},['Chaque panier contient '+k+' '+o+'.','Fais '+t+' ÷ '+k+'.'],t+' ÷ '+k+' = '+x+' paniers.',{txt:N+' a '+t+' '+o+'. '+(il==='elle'?'Elle':'Il')+' les range dans des paniers de '+k+'. Combien de paniers faut-il ?'});}
    if(l===3){pr=pick(r,[50,100,150,200,250]);x=ent(r,2,9);t=pr*x;return q(null,x,function(v){return pr*v===t;},['Combien de fois '+pr+' KMF dans '+t+' KMF ?','Fais '+t+' ÷ '+pr+'.'],t+' ÷ '+pr+' = '+x+' cahiers.',{txt:'Un cahier coûte '+pr+' KMF. '+N+' a payé '+t+' KMF. Combien de cahiers '+il+' a-t-'+il+' achetés ?'});}
    pr=pick(r,[100,150,200,250,300]);x=ent(r,2,8);s=pick(r,[50,100,150]);t=pr*x+s;
    return q(null,x,function(v){return pr*v+s===t;},['Enlève d\'abord le stylo ('+s+' KMF) de la somme payée.','Il reste '+(t-s)+' KMF pour les cahiers : divise par '+pr+'.'],'('+t+' − '+s+') ÷ '+pr+' = '+x+'.',{txt:N+' achète des cahiers à '+pr+' KMF et un stylo à '+s+' KMF. '+(il==='elle'?'Elle':'Il')+' paie '+t+' KMF en tout. Combien de cahiers a-t-'+il+' achetés ?'});
  }
  // ------------------------------------------------------------ 7. formes
  function gForme(r,l){
    var c,L,P,x;
    if(l===0){x=ent(r,2,6);return q(null,x,function(v){return 3*v===3*x;},['Un triangle a 3 côtés : compte de 3 en 3.','Fais '+(3*x)+' ÷ 3.'],x+' triangles ont '+(3*x)+' côtés.',{txt:'Un triangle a 3 côtés. Combien de triangles ont '+(3*x)+' côtés en tout ?'});}
    if(l===1){c=ent(r,2,10);P=4*c;return q(null,c,function(v){return 4*v===P;},['Un carré a 4 côtés égaux.','Fais '+P+' ÷ 4.'],P+' ÷ 4 = '+c+' cm.',{txt:'Le périmètre d\'un carré est '+P+' cm. Combien mesure un côté ?',vis:{kind:'rect',w:c,h:c,side:'?',top:'?'}});}
    if(l===2){L=ent(r,5,15);x=ent(r,2,L-1);P=2*(L+x);return q(null,x,function(v){return 2*(L+v)===P;},['Le périmètre c\'est 2 longueurs + 2 largeurs.','Calcule '+P+' ÷ 2 − '+L+'.'],P+' ÷ 2 = '+(P/2)+' ; '+(P/2)+' − '+L+' = '+x+'.',{txt:'Un rectangle a un périmètre de '+P+' cm et une longueur de '+L+' cm. Quelle est sa largeur (en cm) ?',vis:{kind:'rect',w:L,h:x,side:'?',top:L+' cm'}});}
    if(l===3){c=ent(r,3,15);P=3*c;return q(null,c,function(v){return 3*v===P;},['Un triangle équilatéral a 3 côtés égaux.','Fais '+P+' ÷ 3.'],P+' ÷ 3 = '+c+' cm.',{txt:'Un triangle équilatéral a un périmètre de '+P+' cm. Combien mesure chaque côté ?'});}
    L=ent(r,6,12);x=ent(r,3,L-1);var A=L*x;return q(null,x,function(v){return L*v===A;},['L\'aire d\'un rectangle = longueur × largeur.','Fais '+A+' ÷ '+L+'.'],A+' ÷ '+L+' = '+x+' cm.',{txt:'Un rectangle a une aire de '+A+' cm² et une longueur de '+L+' cm. Quelle est sa largeur (en cm) ?',vis:{kind:'rect',w:L,h:x,side:'?',top:L+' cm'}});
  }
  // ------------------------------------------------------------ 8. mesures et temps
  function gMesure(r,l){
    var x,a,h;
    if(l===0){x=ent(r,2,9);return q(null,x,function(v){return 7*v===7*x;},['Une semaine = 7 jours.','Compte de 7 en 7 jusqu\'à '+(7*x)+'.'],7+' × '+x+' = '+(7*x)+'.',{txt:'Il y a 7 jours dans une semaine. Combien de semaines y a-t-il dans '+(7*x)+' jours ?'});}
    if(l===1){x=ent(r,2,9);return q(null,100*x,function(v){return v===100*x;},['1 mètre = 100 centimètres.','Multiplie '+x+' par 100.'],x+' m = '+(100*x)+' cm.',{txt:x+' m = ▢ cm'});}
    if(l===2){if(r()<0.5){x=ent(r,2,6);return q(null,60*x,function(v){return v===60*x;},['1 heure = 60 minutes.','Multiplie '+x+' par 60.'],x+' h = '+(60*x)+' min.',{txt:x+' h = ▢ min'});}
      x=ent(r,2,9);return q(null,1000*x,function(v){return v===1000*x;},['1 kilomètre = 1000 mètres.','Multiplie '+x+' par 1000.'],x+' km = '+(1000*x)+' m.',{txt:x+' km = ▢ m'});}
    if(l===3){if(r()<0.5){x=ent(r,2,9);return q(null,x,function(v){return v===x;},['1 kilogramme = 1000 grammes.','Divise '+(1000*x)+' par 1000.'],(1000*x)+' g = '+x+' kg.',{txt:(1000*x)+' g = ▢ kg'});}
      h=ent(r,1,4);a=pick(r,[15,30,45]);return q(null,60*h+a,function(v){return v===60*h+a;},['Transforme les heures en minutes : '+h+' h = '+(60*h)+' min.','Ajoute les '+a+' minutes.'],h+' h '+a+' min = '+(60*h)+' + '+a+' = '+(60*h+a)+' min.',{txt:h+' h '+a+' min = ▢ min'});}
    if(r()<0.5){x=ent(r,2,9);return q(null,100*x,function(v){return v===100*x;},['1 litre = 100 centilitres.','Multiplie '+x+' par 100.'],x+' L = '+(100*x)+' cL.',{txt:x+' L = ▢ cL'});}
    h=ent(r,1,5);a=pick(r,[10,20,25,40,45,50]);return q(null,60*h+a,function(v){return v===60*h+a;},['Transforme '+h+' h en minutes.','Ajoute les '+a+' minutes.'],h+' h '+a+' min = '+(60*h+a)+' min.',{txt:h+' h '+a+' min = ▢ min'});
  }
  var GEN={case:gCase,balance:gBalance,dessin:gDessin,suite:gSuite,mystere:gMystere,histoire:gHistoire,forme:gForme,mesure:gMesure};
  function cle(o){return (o.eq||'')+'|'+(o.txt||'')+'|'+(o.lignes||[]).join('/')+'|'+(o.suiteTxt||'')+'|'+(o.vis?JSON.stringify(o.vis):'');}
  function question(type,l,r){return GEN[type](r,l);}
  // une mission = 5 questions toutes différentes ; « jour » mélange les familles adaptées au niveau
  function mission(type,l,graine){
    var r=rng(hash(graine)),out=[],vus={},essais=0,types=type==='jour'?['case','balance','dessin','mystere','histoire']:[type];
    if(type==='jour'&&l>=1)types[2]='suite';
    while(out.length<5&&essais<80){essais++;
      var t=type==='jour'?types[out.length%types.length]:type,o=question(t,l,r),k=cle(o);
      if(vus[k])continue;vus[k]=1;o.type=t;out.push(o);}
    return out;
  }
  var BADGES=[
    ['p1','Premier pas','🌱','Terminer ta première mission'],
    ['p3','3 jours de suite','🔥','Faire une mission 3 jours de suite'],
    ['p7','7 jours de suite','⚡','Faire une mission 7 jours de suite'],
    ['p10','10 missions','🎖️','Terminer 10 missions'],
    ['pstar','Sans faute','🌟','Gagner 3 étoiles'],
    ['pbal','Roi de la balance','⚖️','Sans faute à la balance'],
    ['pmys','Détective','🕵️','Sans faute au nombre mystère'],
    ['phis','Conteur','🧺','Sans faute aux histoires'],
    ['p50','50 étoiles','🏅','Gagner 50 étoiles en tout']
  ];
  var BANNIERES_TYPES=ORDRE;
  return {NIV:NIV,TYPES:TYPES,ORDRE:ORDRE,question:question,mission:mission,BADGES:BADGES,Q:Q,hash:hash};
})();

var PRM=(function(){
  var C=PRIM,D=vide(),vue='hub',m=null,ctx=null,ans='',net={},direct=false;
  var oAct=false;
  function oSet(v){if(oAct===v)return;oAct=v;try{LK.ev({a:'prm',k:'outil',v:v?1:0});}catch(e){}}
  function bd(){oSet(false);if(typeof BAT!=='undefined')BAT.cacher();}
  function outilCarte(){var cp=D.niv===0;return '<div class="prm-outil" onclick="PRM.outil()"><i>'+(cp?'🌈':'✏️')+'</i><div><b>'+(cp?'Mes bâtonnets':'Poser une opération')+'</b><span>'+(cp?'Ajoute et retire des bâtonnets colorés pour voir ce qui reste.':'Pose ton addition, ta soustraction, ta multiplication ou ta division et trouve la réponse.')+'</span></div></div>';}
  function vide(){return {v:1,etoiles:0,nmis:0,hist:{},badges:{},types:{},niv:2};}
  function $(i){return document.getElementById(i);}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function p2(n){return (n<10?'0':'')+n;}
  function iso(d){d=d||new Date();return d.getFullYear()+'-'+p2(d.getMonth()+1)+'-'+p2(d.getDate());}
  function dateDe(s){var a=s.split('-');return new Date(+a[0],+a[1]-1,+a[2],12);}
  function plus(s,n){var d=dateDe(s);d.setDate(d.getDate()+n);return iso(d);}
  function actif(j){return (D.hist[j]||0)>0;}
  function serie(){var j=iso(),n=0;if(!actif(j))j=plus(j,-1);while(actif(j)){n++;j=plus(j,-1);}return n;}
  function resume(){return {serie:serie(),etoiles:D.etoiles,fait:actif(iso()),niv:C.NIV[D.niv],maj:iso()};}
  function sauver(){try{LK.ev({a:'prm',k:'save',d:JSON.stringify(D),r:JSON.stringify(resume())});}catch(e){}}
  function toast(t){var b=$('prmToast');if(!b)return;b.innerHTML=t;b.classList.add('on');clearTimeout(toast.h);toast.h=setTimeout(function(){b.classList.remove('on');},3600);}
  function etoilesHtml(n,max){var s='';for(var i=0;i<(max||3);i++)s+='<i class="'+(i<n?'on':'')+'">★</i>';return '<span class="prm-et">'+s+'</span>';}
  // ================================================================= accueil des missions
  function hub(){
    bd();var j=iso(),se=serie(),fait=actif(j),h='';
    h+='<div class="prm-top"><div class="prm-flam">'+(se>0?'🔥':'🌙')+'<b>'+se+'</b><small>jour'+(se>1?'s':'')+' de suite</small></div>'+
       '<div class="prm-flam e">⭐<b>'+D.etoiles+'</b><small>étoile'+(D.etoiles>1?'s':'')+'</small></div></div>';
    h+='<div class="prm-chips">';C.NIV.forEach(function(n,i){h+='<span class="'+(D.niv===i?'on':'')+'" onclick="PRM.niveau('+i+')">'+n+'</span>';});h+='</div>';
    h+='<div class="prm-jour'+(fait?' fait':'')+'" onclick="PRM.jour()"><div class="prm-jg">'+(fait?'✅':'🚀')+'</div><div><b>Mission du jour</b><span>'+(fait?'Bravo ! Tu peux rejouer pour gagner plus d\'étoiles.':'5 questions pour t\'entraîner à trouver le nombre caché.')+'</span></div></div>';
    if(typeof RAP!=='undefined')h+='<div class="prm-rap" onclick="RAP.ouvrir()"><i>🔔</i><div><b>Notifications'+(RAP.actif()?' · activées ✔':'')+'</b><span>'+esc(RAP.resume())+'</span></div></div>';
    h+=outilCarte();
    h+='<div class="prm-sec">Choisis ton jeu</div><div class="prm-grid">';
    C.ORDRE.forEach(function(t){var T=C.TYPES[t],b=(D.types[t]||{}).best||0;
      h+='<div class="prm-jeu t_'+t+'" onclick="PRM.mission(\''+t+'\')"><div class="prm-ji">'+T[0]+'</div><b>'+esc(T[1])+'</b>'+etoilesHtml(b)+'</div>';});
    h+='</div><div class="prm-sec">Mes trophées · '+Object.keys(D.badges).length+'/'+C.BADGES.length+'</div><div class="prm-bds">';
    C.BADGES.forEach(function(b){var o=D.badges[b[0]];h+='<div class="prm-bd'+(o?' on':'')+'" title="'+esc(b[3])+'"><i>'+(o?b[2]:'🔒')+'</i><span>'+esc(b[1])+'</span></div>';});
    h+='</div><div class="prm-stat">'+D.nmis+' mission'+(D.nmis>1?'s':'')+' terminée'+(D.nmis>1?'s':'')+'</div>';
    $('prmCorps').innerHTML=h;$('prmCorps').scrollTop=0;$('prmTitre').textContent='MATHS DU PRIMAIRE';$('prmDock').style.display='none';
  }
  // ================================================================= astuce (venue d'une bannière)
  function coach(){
    bd();var h='<div class="prm-coach"><div class="prm-cc">'+esc(ctx.i||'💡')+'</div><b>'+esc(ctx.titre||'Astuce')+'</b><p>'+esc(ctx.astuce||'')+'</p></div>'+
      '<button class="atl-big" onclick="PRM.mission(\''+esc(ctx.mission)+'\')">C\'EST PARTI ! ▶</button>';
    $('prmCorps').innerHTML=h;$('prmDock').style.display='none';$('prmTitre').textContent='ASTUCE';
  }
  // ================================================================= mission
  function demarrer(type,graine){
    bd();var l=D.niv;m={type:type,l:l,q:C.mission(type,l,graine||(type==='jour'?iso()+'|'+C.NIV[l]+'|jour':type+'|'+Date.now())),i:0,ok:0,propres:0,essais:0,indices:0,etat:'q',res:[],types:{}};
    ctx=null;vue='mission';ans='';rendreQ();
  }
  function visuel(q){
    var v=q.vis,h='';
    if(v&&v.kind==='bal'){
      var g=v.g.map(function(t){return '<span class="prm-tuile'+(t==='?'?' sac':'')+'">'+(t==='?'?'👜':esc(t))+(t==='?'?'<em>?</em>':'')+'</span>';}).join('');
      h+='<div class="prm-bal"><div class="prm-pl"><div class="prm-tl">'+g+'</div><div class="prm-pan"></div></div><div class="prm-pivot">⚖️<small>=</small></div><div class="prm-pl"><div class="prm-tl"><span class="prm-tuile tot">'+esc(v.d)+'</span></div><div class="prm-pan"></div></div></div>';}
    if(v&&v.kind==='rect'){
      var W=Math.max(60,Math.min(160,v.w*10)),H=Math.max(40,Math.min(110,v.h*10));
      h+='<svg class="prm-rect" viewBox="0 0 230 150"><rect x="55" y="25" width="'+W+'" height="'+H+'" rx="6"/><text x="'+(55+W/2)+'" y="18" text-anchor="middle">'+esc(String(v.top))+'</text><text x="'+(55+W+8)+'" y="'+(25+H/2)+'" dominant-baseline="middle">'+esc(String(v.side))+'</text></svg>';}
    if(q.suiteTxt){h+='<div class="prm-suite">'+q.suiteTxt.split(' ,  ').map(function(t){return '<span class="'+(t==='▢'?'trou':'')+'">'+(t==='▢'?'?':esc(t))+'</span>';}).join('')+'</div>';}
    if(q.lignes){h+='<div class="prm-lignes">'+q.lignes.map(function(l){return '<div>'+esc(l)+'</div>';}).join('')+'</div><div class="prm-quest">'+esc(q.quest)+'</div>';}
    return h;
  }
  function rendreQ(){
    var q=m.q[m.i],T=C.TYPES[q.type],h='';
    h+='<div class="prm-dots">'+m.q.map(function(x,i){var r=m.res[i];return '<span class="'+(r==='ok'?'ok':r==='ko'?'ko':(i===m.i?'cur':''))+'"></span>';}).join('')+'</div>';
    h+='<div class="prm-qc t_'+q.type+'"><div class="prm-qt">'+T[0]+' '+esc(T[1])+' · question '+(m.i+1)+'/5</div>';
    if(q.txt)h+='<div class="prm-txt">'+esc(q.txt).replace(/▢/g,'<span class="prm-case" id="prmCase0">?</span>')+'</div>';
    h+=visuel(q);
    if(q.eq)h+='<div class="prm-eq">'+esc(q.eq).replace(/▢/g,'<span class="prm-case" id="prmCase">?</span>')+'</div>';
    h+='</div><div id="prmHints"></div><div id="prmFb" class="prm-fb"></div>';
    $('prmCorps').innerHTML=h;$('prmCorps').scrollTop=0;$('prmTitre').textContent='MISSION';
    $('prmDock').style.display='block';majPad();majRep();
  }
  function majRep(){
    var b=$('prmAns');if(b)b.textContent=ans||'?';b&&b.classList.toggle('vide',!ans);
    var c=$('prmCase');if(c)c.textContent=ans||'?';var c0=$('prmCase0');if(c0)c0.textContent=ans||'?';
  }
  function majPad(){
    var fini=m&&m.etat!=='q';
    $('prmPad').style.display=fini?'none':'grid';$('prmAct').style.display=fini?'none':'flex';$('prmNext').style.display=fini?'block':'none';
    if(fini)$('prmNext').textContent=m.i>=4?'VOIR MON RÉSULTAT ▶':'QUESTION SUIVANTE ▶';
    var q=m.q[m.i];    $('prmIndB').style.opacity=(m.hq||0)>=q.ind.length?'.4':'1';
  }
  function touche(n){if(!m||m.etat!=='q')return;if(ans.length<6)ans+=String(n);majRep();}
  function effacer(){if(!m||m.etat!=='q')return;ans=ans.slice(0,-1);majRep();}
  function fb(t,cl){var b=$('prmFb');b.className='prm-fb '+(cl||'');b.innerHTML=t;}
  var BRAVO=['Bravo !','Super !','Excellent !','Bien joué !','Tu es fort(e) !','Génial !'];
  function valider(){
    if(!m||m.etat!=='q')return;
    if(!ans){fb('Écris un nombre avec le pavé ci-dessous.','cq');return;}
    var q=m.q[m.i],v=parseInt(ans,10);
    if(v===q.rep){
      var propre=m.essais===0&&(m.hq||0)===0;
      m.ok++;if(propre)m.propres++;m.res[m.i]='ok';m.etat='fin';
      fb('🎉 '+BRAVO[(m.i+m.ok)%BRAVO.length]+(propre?' Étoile gagnée ⭐':'')+'<br><small>'+esc(q.expl)+'</small>','ok');
    }else{
      m.essais++;
      if(m.essais>=2){m.res[m.i]='ko';m.etat='fin';fb('Ce n\'est pas grave, on apprend ! La réponse est <b>'+q.rep+'</b>.<br><small>'+esc(q.expl)+'</small>','ko');}
      else{fb('Presque ! Essaie encore 💪 Tu peux demander un indice.','ko');ans='';majRep();var z=$('prmAns');if(z){z.classList.remove('sec');void z.offsetWidth;z.classList.add('sec');}}
    }
    rendrePointsEtPad();
  }
  function rendrePointsEtPad(){
    var d=document.querySelector('#prmCorps .prm-dots');if(d)d.innerHTML=m.q.map(function(x,i){var r=m.res[i];return '<span class="'+(r==='ok'?'ok':r==='ko'?'ko':(i===m.i?'cur':''))+'"></span>';}).join('');
    majPad();
  }
  function indice(){
    if(!m||m.etat!=='q')return;var q=m.q[m.i];
    m.hq=m.hq||0;if(m.hq>=q.ind.length){toast('Tu as déjà vu tous les indices de cette question. Tu peux le faire !');return;}
    var t=q.ind[m.hq];m.hq++;m.indices++;
    $('prmHints').innerHTML+='<div class="prm-hint">💡 '+esc(t)+'</div>';majPad();
  }
  function suivant(){
    if(!m||m.etat==='q')return;
    if(m.i>=4){fin();return;}
    m.i++;m.etat='q';m.essais=0;m.hq=0;ans='';rendreQ();
  }
  // ================================================================= fin de mission : étoiles, récompenses, trophées
  function badge(id){if(D.badges[id])return null;D.badges[id]=iso();var b=C.BADGES.filter(function(x){return x[0]===id;})[0];return b?b[2]+' '+b[1]:null;}
  function fin(){
    var p=m.propres,etoiles=p>=5?3:p>=4?2:p>=3?1:0,premiere=!actif(iso()),nv=[];
    D.etoiles+=etoiles;D.nmis++;D.hist[iso()]=(D.hist[iso()]||0)+1;
    if(m.type!=='jour'){var t=D.types[m.type]||{best:0,n:0};t.n++;if(etoiles>t.best)t.best=etoiles;D.types[m.type]=t;}
    var se=serie(),b;
    b=badge('p1');if(b)nv.push(b);
    if(se>=3&&(b=badge('p3')))nv.push(b);if(se>=7&&(b=badge('p7')))nv.push(b);
    if(D.nmis>=10&&(b=badge('p10')))nv.push(b);
    if(etoiles===3&&(b=badge('pstar')))nv.push(b);
    if(p===5){if(m.type==='balance'&&(b=badge('pbal')))nv.push(b);if(m.type==='mystere'&&(b=badge('pmys')))nv.push(b);if(m.type==='histoire'&&(b=badge('phis')))nv.push(b);}
    if(D.etoiles>=50&&(b=badge('p50')))nv.push(b);
    var rp=2*etoiles+(premiere?2:0)+nv.length*2,xp=3*etoiles;
    sauver();if(rp||xp){try{LK.ev({a:'prm',k:'rec',rp:rp,xp:xp});}catch(e){}}
    var msg=etoiles===3?'Sans faute ! Tu es un champion des nombres 🏆':etoiles===2?'Très bien ! Presque parfait 👏':etoiles===1?'Bien ! Continue, tu progresses 💪':'Tu as essayé, et c\'est comme ça qu\'on apprend ! Recommence 🌱';
    var h='<div class="prm-fin"><div class="prm-grand">'+(etoiles>=2?'🎉':'🌟')+'</div><div class="prm-bigs">'+etoilesHtml(etoiles)+'</div><b>'+m.ok+'/5 bonnes réponses</b><p>'+msg+'</p>'+
      '<div class="prm-gain">'+(rp?'+'+rp+' RP ':'')+(xp?'· +'+xp+' XP':'')+'</div>'+(nv.length?'<div class="prm-nv">'+nv.map(function(x){return '<span>🏅 Nouveau trophée : '+esc(x)+'</span>';}).join('')+'</div>':'')+
      '<button class="atl-big" onclick="PRM.mission(\''+m.type+'\')">↻ REJOUER</button><button class="atl-big sec" onclick="PRM.hub()">RETOUR AUX JEUX</button></div>';
    $('prmCorps').innerHTML=h;$('prmDock').style.display='none';$('prmTitre').textContent='RÉSULTAT';vue='fin';m=null;
  }
  function allerHub(){m=null;ctx=null;vue='hub';hub();}
  return {
    charger:function(d,cible,reseau){
      var neuf=!(d&&typeof d==='object'&&d.v===1);D=neuf?vide():d;
      if(!D.badges)D.badges={};if(!D.hist)D.hist={};if(!D.types)D.types={};
      var np=reseau&&typeof reseau.niv==='number'?reseau.niv:null;
      if(np!==null&&(neuf||!D.manuel))D.niv=np;                 // le niveau suit la classe du profil tant que l'enfant n'a pas choisi
      if(typeof D.niv!=='number'||D.niv<0||D.niv>4)D.niv=2;
      m=null;ans='';ctx=cible&&cible.mission?cible:null;
      direct=false;
      if(cible&&cible.outil){direct=true;vue='outil';oSet(true);BAT.ouvrir(typeof cible.niv==='number'?cible.niv:D.niv);return;}
      if(ctx){vue='coach';coach();}else{vue='hub';hub();}},
    afficher:function(){},
    fermer:function(){oSet(false);sauver();LK.fermer();},
    retour:function(){if(vue==='outil'){bd();if(direct)PRM.fermer();else allerHub();return;}if(vue==='hub')PRM.fermer();else allerHub();},
    outil:function(){direct=false;vue='outil';oSet(true);BAT.ouvrir(D.niv);},
    hub:allerHub,
    rafraichir:function(){if(vue==='hub'&&$('prmCorps'))hub();},
    niveau:function(i){D.niv=i;D.manuel=true;sauver();hub();},
    jour:function(){demarrer('jour');},
    mission:function(t){demarrer(t);},
    k:touche,eff:effacer,val:valider,ind:indice,suiv:suivant,
    aide:function(o){if(vue==='outil'){BAT.aide(o);return;}$('prmAide').classList.toggle('on',o);},
    _t:{D:function(){return D;},demarrer:demarrer,m:function(){return m;},serie:serie,fin:fin}
  };
})();
"""


# ---- outils de calcul du primaire (bâtonnets CP, opérations posées CE-CM) : ajoutés à cette page
import batons_page as _bp
CSS = CSS + _bp.CSS
JS = JS + _bp.JS
