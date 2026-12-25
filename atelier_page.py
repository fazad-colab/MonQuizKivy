# -*- coding: utf-8 -*-
"""
atelier_page.py — Espace Défis & Atelier de calcul (page HTML/JS de la surcouche de Locky, mode « atl »).

Quatre blocs JavaScript, tous 100 % hors ligne :
 * MOTEUR   : analyseur, évaluateur, dérivation, comparaison de lignes (aucune bibliothèque) ;
 * CONTENU  : défis flash du jour (générés selon la date et le niveau), problèmes de la semaine, grands défis (30 jours),
              vérification des réponses, analyse de la logique d'un rapport rédigé, trophées ;
 * ATL      : partage des solutions, mur des solutions, journal de bord (série, défis en cours, trophées), suivi des étapes/indices/journal, clavier mathématique,
              atelier de calcul libre. L'état complet est envoyé à Python (événement a:'atl') qui le sauvegarde.
"""

CSS = r"""
#atl{display:none;position:absolute;inset:0}
body.m-atl #atl{display:block}
#atlCorps{padding:10px 12px 8px}
.atl-t{font-size:15px;font-weight:800;letter-spacing:.08em;color:var(--or);margin:2px 0 8px;text-shadow:0 0 8px rgba(255,176,0,.5)}
.atl-cons{padding:9px 10px;margin-bottom:10px;font-size:12.5px;line-height:1.5;color:#e0e2ff;border:1px solid rgba(0,240,255,.45);background:rgba(0,240,255,.06);border-radius:4px}
.atl-vide{padding:14px 10px;font-size:12.5px;line-height:1.55;color:var(--mut);border:1px dashed rgba(255,255,255,.18);border-radius:4px;margin-bottom:10px}
.atl-vide b{color:var(--cy)}
.atl-l{display:flex;gap:8px;align-items:flex-start;padding:8px;margin-bottom:6px;border:1px solid #3a2f63;background:#120f24;border-radius:4px}
.atl-l.ok{border-color:var(--ok);background:rgba(57,255,136,.07)}
.atl-l.ko{border-color:var(--ro);background:rgba(255,59,92,.09)}
.atl-l.cq{border-color:var(--or);background:rgba(255,176,0,.08)}
.atl-n{flex:none;width:22px;height:22px;display:grid;place-items:center;font-size:11px;font-weight:800;color:#06130b;background:var(--cy);border-radius:50%}
.atl-l.ok .atl-n{background:var(--ok)}.atl-l.ko .atl-n{background:var(--ro);color:#fff}.atl-l.cq .atl-n{background:var(--or)}
.atl-c{flex:1;min-width:0}
.atl-e{font-size:17px;font-weight:700;color:#fff;word-break:break-word;font-family:ui-monospace,Menlo,Consolas,monospace}
.atl-note{margin-top:4px;font-size:11.5px;color:var(--cy)}
.atl-m{margin-top:4px;font-size:11.5px;line-height:1.45;color:var(--mut)}
.atl-l.ko .atl-m{color:#ff8da0}.atl-l.ok .atl-m{color:#8dffb8}.atl-l.cq .atl-m{color:#ffd36a}
.atl-a{flex:none;display:flex;flex-direction:column;gap:6px}
.atl-a span{width:28px;height:28px;display:grid;place-items:center;font-size:13px;color:var(--mut);border:1px solid #3a2f63;border-radius:4px;touch-action:manipulation}
.atl-big{display:block;width:100%;margin:8px 0;padding:13px;font:800 13px ui-monospace,monospace;letter-spacing:.1em;color:#06130b;background:linear-gradient(135deg,#39ff88,#14c46a);border:1px solid var(--ok);border-radius:6px}
.atl-big.sec{color:var(--cy);background:rgba(0,240,255,.08);border-color:var(--cy)}
.atl-sec{margin:14px 0 6px;font-size:11px;letter-spacing:.22em;color:var(--mg);text-transform:uppercase}
.atl-sec::before{content:"> ";color:var(--cy)}
.atl-mod{display:flex;flex-direction:column;gap:2px;padding:10px;margin-bottom:6px;border:1px solid rgba(255,43,214,.35);background:#120f24;border-radius:4px;font-size:13px;color:#fff;touch-action:manipulation}
.atl-mod:active{background:rgba(255,43,214,.18)}
.atl-mod span{font-size:10.5px;color:var(--mut);letter-spacing:.06em}
#atlDock{flex:none;border-top:1px solid rgba(255,176,0,.45);background:linear-gradient(180deg,#0c0818,#07060f);padding:6px 8px 8px}
#atlDock.sans #atlKbd{display:none}
.atl-msg{display:none;margin-bottom:6px;padding:7px 9px;font-size:12px;line-height:1.45;color:#e0e2ff;border:1px solid #3a2f63;border-radius:4px;max-height:96px;overflow-y:auto;-webkit-user-select:text;user-select:text}
.atl-msg.ok{border-color:var(--ok);background:rgba(57,255,136,.08)}
.atl-msg.ko{border-color:var(--ro);background:rgba(255,59,92,.1);color:#ffb3c0}
.atl-msg.cq{border-color:var(--or);background:rgba(255,176,0,.09);color:#ffe0a0}
.atl-ins{display:inline-block;margin-left:6px;padding:2px 8px;font-size:11px;color:var(--cy);border:1px solid var(--cy);border-radius:10px}
.atl-row{display:flex;gap:6px;margin-bottom:6px}
#atlIn{flex:1;min-width:0;padding:11px 10px;font:700 17px ui-monospace,Menlo,Consolas,monospace;color:#fff;background:#0b0818;border:1px solid var(--cy);border-radius:6px;outline:none;-webkit-user-select:text;user-select:text}
#atlIn:focus{box-shadow:0 0 10px rgba(0,240,255,.5)}
.atl-add{flex:none;padding:0 14px;display:grid;place-items:center;font:800 13px ui-monospace,monospace;color:#06130b;background:linear-gradient(135deg,#39ff88,#14c46a);border:1px solid var(--ok);border-radius:6px;touch-action:manipulation}
.atl-add:active{transform:scale(.95)}
.atl-tools{display:flex;gap:5px;margin-bottom:6px}
.atl-tools div{flex:1;padding:8px 2px;text-align:center;font:700 11px ui-monospace,monospace;color:var(--or);border:1px solid rgba(255,176,0,.55);background:rgba(255,176,0,.07);border-radius:5px;touch-action:manipulation}
.atl-tools div:active{background:rgba(255,176,0,.3)}
.atl-tabs{display:flex;gap:4px;margin-bottom:5px}
.atl-tabs span{flex:1;padding:6px 0;text-align:center;font:700 11px ui-monospace,monospace;color:var(--mut);border:1px solid #3a2f63;border-radius:4px;touch-action:manipulation}
.atl-tabs span.on{color:var(--mg);border-color:var(--mg);background:rgba(255,43,214,.14)}
.atl-keys{display:grid;gap:4px;margin-bottom:4px}
.atl-keys.c6{grid-template-columns:repeat(6,1fr)}.atl-keys.c5{grid-template-columns:repeat(6,1fr)}.atl-keys.c4{grid-template-columns:repeat(4,1fr)}
.atl-k{height:36px;display:grid;place-items:center;font:700 13px ui-monospace,monospace;color:var(--cy);border:1px solid rgba(0,240,255,.5);background:rgba(0,240,255,.07);border-radius:5px;touch-action:manipulation;overflow:hidden;white-space:nowrap}
.atl-k.num{color:#fff;background:rgba(255,255,255,.07);border-color:rgba(255,255,255,.3)}
.atl-k.ko{color:var(--ro);border-color:var(--ro);background:rgba(255,59,92,.1)}
.atl-k:active{background:rgba(0,240,255,.35);transform:scale(.94)}
.atl-feuille{position:absolute;left:0;right:0;bottom:0;z-index:10;max-height:80%;overflow-y:auto;padding:14px;border-top:2px solid var(--cy);background:linear-gradient(180deg,#130a24,#07060f);transform:translateY(105%);transition:transform .28s;box-shadow:0 -10px 40px rgba(0,0,0,.6);font-size:12.5px;line-height:1.55;color:#e0e2ff}
.atl-feuille.on{transform:none}
.atl-feuille h4{margin:0 0 8px;font-size:12px;letter-spacing:.2em;color:var(--mg)}
.atl-feuille textarea{width:100%;min-height:80px;padding:9px;font:14px ui-monospace,monospace;color:#fff;background:#0b0818;border:1px solid var(--cy);border-radius:6px;-webkit-user-select:text;user-select:text}
.atl-feuille code{color:var(--or)}
/* ---------- v2 : journal de bord, défis, suivi ---------- */
.atl-jb{display:flex;gap:12px;align-items:center;padding:12px;margin-bottom:10px;border:1px solid var(--or);background:linear-gradient(135deg,rgba(255,176,0,.14),rgba(255,43,214,.07));border-radius:6px;box-shadow:0 0 14px rgba(255,176,0,.2)}
.atl-flam{flex:none;display:flex;flex-direction:column;align-items:center;min-width:64px;font-size:30px;line-height:1}
.atl-flam b{font-size:26px;color:var(--or);text-shadow:0 0 10px var(--or)}.atl-flam small{font-size:9px;color:var(--mut);letter-spacing:.06em;text-align:center}
.atl-jbr{flex:1;min-width:0}
.atl-pts{display:flex;gap:3px;margin-bottom:6px}
.atl-pts span{flex:1;height:14px;background:#201a38;border:1px solid #3a2f63;transform:skewX(-18deg)}
.atl-pts span.on{background:linear-gradient(90deg,var(--or),#ffd36a);border-color:var(--or);box-shadow:0 0 6px var(--or)}
.atl-pts span.auj{outline:1px solid var(--cy);outline-offset:1px}
.atl-chips{display:flex;gap:6px;margin-bottom:4px}
.atl-chips span{flex:1;padding:8px 2px;text-align:center;font:700 12px ui-monospace,monospace;color:var(--mut);border:1px solid #3a2f63;border-radius:5px;touch-action:manipulation}
.atl-chips span.on{color:var(--cy);border-color:var(--cy);background:rgba(0,240,255,.12);box-shadow:0 0 8px rgba(0,240,255,.35)}
.atl-card{display:flex;gap:10px;align-items:center;padding:10px;margin-bottom:7px;border:1px solid rgba(255,43,214,.4);background:#120f24;border-radius:6px;touch-action:manipulation;position:relative;overflow:hidden}
.atl-card:active{background:rgba(255,43,214,.16)}
.atl-card.fl{border-color:var(--cy)}.atl-card.fait{border-color:var(--ok);background:rgba(57,255,136,.07)}
.atl-ci{flex:none;width:40px;height:40px;display:grid;place-items:center;font-size:22px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.05);border-radius:8px}
.atl-cb{flex:1;min-width:0}.atl-cb b{display:block;font-size:13.5px;color:#fff;margin-bottom:2px}
.atl-cb small{display:block;font-size:11px;line-height:1.4;color:var(--mut)}.atl-cb small.ret{color:var(--or)}
.atl-tag{flex:none;padding:3px 7px;font:800 9.5px ui-monospace,monospace;letter-spacing:.1em;color:var(--or);border:1px solid var(--or);border-radius:10px;background:rgba(255,176,0,.1)}
.atl-bar{height:7px;margin:5px 0;background:#201a38;border:1px solid #3a2f63;border-radius:4px;overflow:hidden}
.atl-bar i{display:block;height:100%;background:linear-gradient(90deg,var(--cy),var(--mg));box-shadow:0 0 8px var(--mg);transition:width .4s}
.atl-bar.ok i{background:linear-gradient(90deg,#14c46a,var(--ok))}
.atl-bds{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:10px}
.atl-bd{padding:8px 4px;text-align:center;border:1px solid #3a2f63;background:#120f24;border-radius:6px;opacity:.55}
.atl-bd.on{opacity:1;border-color:var(--or);background:rgba(255,176,0,.1);box-shadow:0 0 10px rgba(255,176,0,.25)}
.atl-bd i{display:block;font-style:normal;font-size:22px;margin-bottom:2px}.atl-bd span{font-size:9.5px;line-height:1.2;color:var(--tx)}
.atl-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:8px}
.atl-stats div{padding:7px 2px;text-align:center;border:1px solid rgba(0,240,255,.3);background:rgba(0,240,255,.05);border-radius:4px}
.atl-stats b{display:block;font-size:17px;color:var(--cy)}.atl-stats span{font-size:8.5px;letter-spacing:.05em;color:var(--mut);text-transform:uppercase}
.atl-prog{display:flex;align-items:center;gap:8px;margin-bottom:10px;font-size:11px;color:var(--cy)}.atl-prog .atl-bar{flex:1;margin:0}
.atl-st{display:flex;gap:8px;align-items:flex-start;padding:9px;margin-bottom:6px;border:1px solid #3a2f63;background:#120f24;border-radius:4px}
.atl-st.verr{opacity:.4}.atl-st.cour{border-color:var(--cy);background:rgba(0,240,255,.07);box-shadow:0 0 12px rgba(0,240,255,.25)}
.atl-st.ok{border-color:var(--ok);background:rgba(57,255,136,.06)}
.atl-st.ok .atl-n{background:var(--ok)}
.atl-sh{display:flex;gap:6px;align-items:center;justify-content:space-between}.atl-sh b{font-size:13px;color:#fff}
.atl-sc{margin-top:4px;font-size:12px;line-height:1.5;color:#e0e2ff}
.atl-hint{margin-top:5px;padding:6px 8px;font-size:11.5px;line-height:1.45;color:#ffe0a0;border:1px dashed var(--or);border-radius:4px;background:rgba(255,176,0,.07)}
.atl-fin{padding:12px;margin:10px 0;text-align:center;font-size:13px;line-height:1.5;color:#8dffb8;border:1px solid var(--ok);background:rgba(57,255,136,.1);border-radius:6px}
.atl-jr{display:flex;gap:8px;padding:5px 0;font-size:11px;line-height:1.4;color:var(--mut);border-bottom:1px dashed rgba(255,255,255,.08)}.atl-jr span{flex:none;color:var(--cy)}
#atlNoteR{margin:8px 0;font-size:12px;line-height:1.6}
/* ---------- v3 : partage et mur des solutions ---------- */
.atl-part{padding:11px;margin:12px 0;border:1px solid var(--cy);background:rgba(0,240,255,.06);border-radius:6px}
.atl-part b{display:block;font-size:13px;color:var(--cy);margin-bottom:5px}.atl-part small{display:block;margin-top:5px;font-size:11.5px;line-height:1.45;color:var(--mut)}.atl-part small.ret{color:#ff8da0}
.atl-chip{display:inline-block;margin:2px 0;padding:5px 9px;font-size:11.5px;line-height:1.4;border:1px solid #3a2f63;border-radius:12px;color:#e0e2ff}
.atl-chip.soumis,.atl-chip.attente{border-color:var(--or);color:#ffd36a;background:rgba(255,176,0,.08)}
.atl-chip.verifie{border-color:var(--ok);color:#8dffb8;background:rgba(57,255,136,.08)}
.atl-chip.retenu{border-color:var(--mg);color:#ffb3f3;background:rgba(255,43,214,.12);box-shadow:0 0 8px rgba(255,43,214,.35)}
.atl-chip.refuse,.atl-chip.brouillon{border-color:var(--ro);color:#ffb3c0;background:rgba(255,59,92,.08)}
.atl-pars{margin-bottom:8px}
.atl-par{display:flex;align-items:center;gap:8px;padding:8px;margin-bottom:5px;border:1px solid #3a2f63;background:#120f24;border-radius:4px;touch-action:manipulation}
.atl-par span{flex:none;font-size:16px}.atl-par b{flex:1;min-width:0;font-size:12.5px;color:#fff}.atl-par small{flex:none;max-width:42%;font-size:10px;line-height:1.3;color:var(--mut)}
.atl-sol{padding:10px;margin-bottom:8px;border:1px solid rgba(255,43,214,.45);background:#120f24;border-radius:6px}
.atl-solt{margin:7px 0;font-size:12.5px;line-height:1.55;color:#e0e2ff;-webkit-user-select:text;user-select:text}
.atl-plus{color:var(--cy);font-size:11px}
.atl-vote{display:inline-block;padding:7px 12px;font:700 12px ui-monospace,monospace;color:var(--cy);border:1px solid var(--cy);border-radius:14px;touch-action:manipulation}
.atl-vote.on{color:#06130b;background:var(--cy)}
#atlToast{position:absolute;left:12px;right:12px;top:58px;z-index:20;padding:10px 12px;font-size:12.5px;line-height:1.5;color:#fff;border:1px solid var(--or);background:rgba(18,12,36,.97);border-radius:6px;box-shadow:0 0 18px rgba(255,176,0,.35);opacity:0;transform:translateY(-14px);pointer-events:none;transition:all .25s}
#atlToast.on{opacity:1;transform:none}
.atl-cl{margin:0 0 4px;font-size:11px;line-height:1.4;color:var(--mut)}.atl-cl b{color:var(--cy)}
.atl-bd small{display:block;margin-top:2px;font-size:9px;color:var(--or)}
.atl-more{margin:-4px 0 10px;padding:8px;text-align:center;font:700 11px ui-monospace,monospace;color:var(--cy);border:1px dashed var(--cy);border-radius:5px;touch-action:manipulation}
.atl-tag.atl-ok{color:var(--ok);border-color:var(--ok);background:rgba(57,255,136,.1)}
.atl-att{margin-top:4px;font-size:11.5px;color:#8dffb8}.atl-att b{color:#fff}
"""

HTML = r"""
<div id="atl" class="cadre"><div class="int">
  <div class="tete"><div class="bt" onclick="ATL.retour()">‹</div><div class="t" id="atlTitre">JOURNAL DE BORD</div>
    <div class="bt" onclick="ATL.aide(true)">?</div></div>
  <div class="corps" id="atlCorps"></div>
  <div id="atlToast"></div>
  <div id="atlDock">
    <div id="atlMsg" class="atl-msg"></div>
    <div class="atl-row"><input id="atlIn" type="text" inputmode="none" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" placeholder="Ta ligne de calcul…"><div class="atl-add" id="atlAdd" onclick="ATL.ajouter()">＋ Ligne</div></div>
    <div class="atl-tools" id="atlTools"></div>
    <div id="atlKbd"></div>
  </div>
  <div class="atl-feuille" id="atlNote"><h4 id="atlNoteH">POURQUOI ?</h4><textarea id="atlNoteT" inputmode="text"></textarea><div id="atlNoteR"></div>
    <div class="atl-big" id="atlNoteB" style="text-align:center" onclick="ATL.noteOk()">ENREGISTRER</div><div class="atl-big sec" style="text-align:center" onclick="ATL.fermerNote()">FERMER (le brouillon est gardé)</div></div>
  <div class="atl-feuille" id="atlAide"><h4>COMMENT ÇA MARCHE</h4>
    <p><b>🔥 Série</b> : valide chaque jour au moins un défi flash, une étape ou 3 lignes dans l'atelier pour garder ta série.</p>
    <p><b>⏱️ Flash</b> : un petit problème de ton programme ; dès que tu le réussis, le suivant arrive. <b>🧩 Problème</b> : plusieurs étapes sur quelques jours. <b>🏔️ Grand défi</b> : 20 questions + un rapport sur 30 jours, selon ta classe et ton programme ; tu peux partir et revenir, tout est gardé.</p>
    <p><b>📚 Mes défis terminés</b> : relis à tout moment tes réponses, les solutions et les explications. <b>🏅 Trophées</b> : touche-en un pour voir comment le gagner.</p>
    <p><b>💡 Indices</b> : demande-les si tu bloques. Chacun réduit un peu la récompense, mais rien n'est bloqué.</p>
    <p><b>Écrire :</b> <code>2x</code> = 2×x · <code>x^2</code> = x² · <code>√(9)</code> · <code>1/2</code> · <code>int(x^2 ; x ; 0 ; 3)</code> = ∫ de 0 à 3 de x² dx. Les solutions multiples se séparent par « ; ».</p>
    <p>Tout est sauvegardé sur ton téléphone et fonctionne sans internet.</p>
    <div class="atl-big sec" style="text-align:center" onclick="ATL.aide(false)">J'AI COMPRIS</div></div>
</div></div>
"""

JS_MOTEUR = r"""
var MOTEUR=(function(){
  var FN={sin:Math.sin,cos:Math.cos,tan:Math.tan,asin:Math.asin,acos:Math.acos,atan:Math.atan,sinh:Math.sinh,cosh:Math.cosh,tanh:Math.tanh,
    exp:Math.exp,ln:Math.log,log:Math.log10,sqrt:Math.sqrt,cbrt:Math.cbrt,abs:Math.abs,floor:Math.floor,ceil:Math.ceil,round:Math.round,sign:Math.sign};
  var CST={pi:Math.PI,e:Math.E};
  var SPEC={int:1,sum:1};
  // `;` sépare les arguments (clavier) ; la virgule décimale française devient un point : on traite donc ; avant ,
  function lex(src){
    var s=String(src).replace(/[×·]/g,'*').replace(/[÷]/g,'/').replace(/[−–]/g,'-').replace(/π/g,' pi ').replace(/√/g,' sqrt ').replace(/²/g,'^2').replace(/³/g,'^3').replace(/ⁿ/g,'^n').replace(/∞/g,' 1e9 ').replace(/;/g,' , ');
    s=s.replace(/(\d),(\d)/g,'$1.$2');
    var t=[],i=0,m;
    while(i<s.length){
      var c=s[i];
      if(/\s/.test(c)){i++;continue;}
      if(m=/^(\d+\.?\d*|\.\d+)(e[+-]?\d+)?/i.exec(s.slice(i))){ if(m[2]&&/^e[+-]?$/i.test(m[2]))m=[m[1],m[1]]; t.push({k:'n',v:parseFloat(m[0])});i+=m[0].length;continue;}
      if(m=/^[a-zA-Z]+/.exec(s.slice(i))){
        var w=m[0],lw=w.toLowerCase();
        if(FN[lw]||SPEC[lw]||lw==='pi'||lw==='sum'||lw==='int'){t.push({k:'i',v:lw});}
        else if(lw==='e'){t.push({k:'i',v:'e'});}
        else{
          // mot inconnu : lettres séparées (xy = x·y) en repérant les fonctions/constantes à l'intérieur
          var j=0;
          while(j<w.length){var f=null;for(var L=4;L>=2;L--){var sub=w.substr(j,L).toLowerCase();if(FN[sub]||sub==='pi'){f=sub;break;}}
            if(f){t.push({k:'i',v:f});j+=f.length;}else{t.push({k:'i',v:w[j].toLowerCase()==='e'?'e':w[j]});j++;}}
        }
        i+=w.length;continue;
      }
      if('+-*/^()=,!|<>'.indexOf(c)>=0){t.push({k:'o',v:c});i++;continue;}
      throw new Error("Symbole inconnu : « "+c+" »");
    }
    return t;
  }
  function parse(src){
    var T=lex(src),p=0;
    function pk(){return T[p];}
    function op(v){var x=T[p];return x&&x.k==='o'&&x.v===v;}
    function eat(v){if(!op(v))throw new Error("Il manque « "+v+" » quelque part.");p++;}
    function expr(){var l=terme();while(op('+')||op('-')){var o=T[p++].v;l={t:'b',o:o,l:l,r:terme()};}return l;}
    function terme(){var l=unaire();while(true){
      if(op('*')||op('/')){var o=T[p++].v;l={t:'b',o:o,l:l,r:unaire()};}
      else if(debutFacteur()){l={t:'b',o:'*',l:l,r:puiss()};}   // multiplication implicite : 2x, 3(x+1), (a)(b)
      else break;}return l;}
    function debutFacteur(){var x=pk();return x&&(x.k==='n'||x.k==='i'||(x.k==='o'&&(x.v==='('||x.v==='|')));}
    function unaire(){if(op('-')){p++;return {t:'u',x:unaire()};}if(op('+')){p++;return unaire();}return puiss();}
    function puiss(){var b=fact();if(op('^')){p++;var e=op('-')?(p++,{t:'u',x:puissExp()}):puissExp();return {t:'b',o:'^',l:b,r:e};}return b;}
    function puissExp(){var b=fact();if(op('^')){p++;return {t:'b',o:'^',l:b,r:puissExp()};}return b;}
    function fact(){var a=primaire();while(op('!')){p++;a={t:'f',n:'fact',a:[a]};}return a;}
    function primaire(){
      var x=pk();if(!x)throw new Error("L'expression est incomplète.");
      if(x.k==='n'){p++;return {t:'c',v:x.v};}
      if(x.k==='i'){p++;
        if(SPEC[x.v]){eat('(');var a=[];a.push(expr());while(op(',')){p++;a.push(op(',')?null:expr());}eat(')');return {t:'s',n:x.v,a:a};}
        if(FN[x.v]){var arg;if(op('(')){p++;arg=expr();eat(')');}else{arg=puiss();}return {t:'f',n:x.v,a:[arg]};}
        if(CST[x.v]!==undefined)return {t:'c',v:CST[x.v],nom:x.v};
        return {t:'v',n:x.v};}
      if(x.k==='o'&&x.v==='('){p++;var e=expr();eat(')');return e;}
      if(x.k==='o'&&x.v==='|'){p++;var e2=expr();eat('|');return {t:'f',n:'abs',a:[e2]};}
      throw new Error("Symbole inattendu : « "+x.v+" »");
    }
    var A=expr();
    if(op('=')){p++;var B=expr();if(p<T.length)throw new Error("Une seule égalité par ligne.");return {t:'eq',l:A,r:B};}
    if(p<T.length)throw new Error("Je ne comprends pas la fin de la ligne.");
    return A;
  }
  function fact(n){if(n<0||n!==Math.floor(n)||n>170)return NaN;var r=1;for(var i=2;i<=n;i++)r*=i;return r;}
  function ev(a,env){
    switch(a.t){
      case 'c':return a.v;
      case 'v':if(env[a.n]===undefined)throw new Error("« "+a.n+" » n'a pas de valeur.");return env[a.n];
      case 'u':return -ev(a.x,env);
      case 'b':var l=ev(a.l,env),r=ev(a.r,env);
        switch(a.o){case '+':return l+r;case '-':return l-r;case '*':return l*r;case '/':return l/r;
          case '^':if(l<0&&r!==Math.floor(r)){var q=1/r;if(Math.abs(q-Math.round(q))<1e-9&&Math.round(q)%2!==0)return -Math.pow(-l,r);return NaN;}return Math.pow(l,r);}
      case 'f':if(a.n==='fact')return fact(ev(a.a[0],env));return FN[a.n](ev(a.a[0],env));
      case 's':return evSpec(a,env);
      case 'eq':return ev(a.l,env)-ev(a.r,env);
    }
  }
  function evSpec(a,env){
    var v=a.a[1]&&a.a[1].t==='v'?a.a[1].n:null;if(!v)throw new Error(a.n+"(expression ; variable ; début ; fin)");
    var lo=ev(a.a[2],env),hi=ev(a.a[3],env),e2=Object.assign({},env);
    if(a.n==='sum'){var s=0;for(var k=Math.round(lo);k<=Math.round(hi);k++){e2[v]=k;s+=ev(a.a[0],e2);if(k-lo>100000)break;}return s;}
    var N=2000,h=(hi-lo)/N,S=0;e2[v]=lo;var f0=ev(a.a[0],e2);e2[v]=hi;var fN=ev(a.a[0],e2);S=f0+fN;
    for(var i=1;i<N;i++){e2[v]=lo+i*h;S+=ev(a.a[0],e2)*(i%2?4:2);}return S*h/3;
  }
  function vars(a,o){o=o||{};switch(a.t){case 'v':o[a.n]=1;break;case 'u':vars(a.x,o);break;case 'b':vars(a.l,o);vars(a.r,o);break;case 'f':vars(a.a[0],o);break;
    case 's':var liee=a.a[1]&&a.a[1].n;a.a.forEach(function(x,i){if(x&&i!==1)vars(x,o);});if(liee)delete o[liee];break;case 'eq':vars(a.l,o);vars(a.r,o);}return o;}
  function listeVars(a){return Object.keys(vars(a)).sort();}
  // -------- affichage
  var PS={'+':1,'-':1,'*':2,'/':2,'^':4};
  function nombre(v){if(!isFinite(v))return v>0?'∞':v<0?'−∞':'indéfini';var r=Math.round(v*1e10)/1e10;var s=String(r);if(/e/.test(s))s=v.toPrecision(8);return s.replace('.',',').replace('-','−');}
  function aff(a,pp){pp=pp||0;var s,p;
    switch(a.t){
      case 'c':return a.nom==='pi'?'π':a.nom==='e'?'e':nombre(a.v);
      case 'v':return a.n;
      case 'u':s='−'+aff(a.x,3);return pp>2?'('+s+')':s;
      case 'b':p=PS[a.o];var o=a.o==='*'?'·':a.o==='-'?'−':a.o;
        if(a.o==='*'&&a.l.t==='c'&&(a.r.t==='v'||a.r.t==='f'||(a.r.t==='b'&&a.r.o==='^'&&a.r.l.t==='v')))s=aff(a.l,p)+aff(a.r,p+1);
        else if(a.o==='^')s=aff(a.l,p+1)+'^'+aff(a.r,p);
        else s=aff(a.l,p)+(a.o==='/'?'/':' '+o+' ')+aff(a.r,p+1);
        return p<pp?'('+s+')':s;
      case 'f':return (a.n==='fact'?'':a.n==='sqrt'?'√':a.n)+'('+aff(a.a[0],0)+')'+(a.n==='fact'?'!':'');
      case 's':return a.n+'('+a.a.map(function(x){return x?aff(x,0):'';}).join(' ; ')+')';
      case 'eq':return aff(a.l,0)+' = '+aff(a.r,0);
    }
  }
  // -------- simplification légère et dérivation formelle
  function C(v){return {t:'c',v:v};}
  function estC(a,v){return a.t==='c'&&(v===undefined||a.v===v);}
  function simp(a){
    switch(a.t){
      case 'u':var x=simp(a.x);if(estC(x))return C(-x.v);if(x.t==='u')return x.x;return {t:'u',x:x};
      case 'f':var ar=simp(a.a[0]);if(a.n==='ln'&&ar.t==='c'&&ar.nom==='e')return C(1);return {t:'f',n:a.n,a:[ar]};
      case 'b':var l=simp(a.l),r=simp(a.r),o=a.o;
        if(estC(l)&&estC(r)&&!l.nom&&!r.nom){var v=ev({t:'b',o:o,l:l,r:r},{});if(isFinite(v)&&Math.abs(v-Math.round(v*1e9)/1e9)<1e-12)return C(v);}
        if(o==='+'){if(estC(l,0))return r;if(estC(r,0))return l;}
        if(o==='-'){if(estC(r,0))return l;if(estC(l,0))return simp({t:'u',x:r});}
        if(o==='*'&&r.t==='b'&&r.o==='/'&&estC(r.l,1))return simp(B('/',l,r.r));
        if(o==='*'){if(estC(l,0)||estC(r,0))return C(0);if(estC(l,1))return r;if(estC(r,1))return l;
          if(estC(r)&&!estC(l))return simp({t:'b',o:'*',l:r,r:l});
          if(r.t==='u')return simp({t:'u',x:{t:'b',o:'*',l:l,r:r.x}});if(l.t==='u')return simp({t:'u',x:{t:'b',o:'*',l:l.x,r:r}});}
        if(o==='/'){if(estC(l,0))return C(0);if(estC(r,1))return l;}
        if(o==='^'){if(estC(r,1))return l;if(estC(r,0))return C(1);}
        return {t:'b',o:o,l:l,r:r};
    }return a;
  }
  function B(o,l,r){return {t:'b',o:o,l:l,r:r};}
  function F(n,x){return {t:'f',n:n,a:[x]};}
  function der(a,v){
    switch(a.t){
      case 'c':return C(0);
      case 'v':return C(a.n===v?1:0);
      case 'u':return {t:'u',x:der(a.x,v)};
      case 'b':var l=a.l,r=a.r,dl=der(l,v),dr=der(r,v);
        if(a.o==='+'||a.o==='-')return B(a.o,dl,dr);
        if(a.o==='*')return B('+',B('*',dl,r),B('*',l,dr));
        if(a.o==='/')return B('/',B('-',B('*',dl,r),B('*',l,dr)),B('^',r,C(2)));
        if(a.o==='^'){if(!vars(r)[v])return B('*',B('*',r,B('^',l,B('-',r,C(1)))),dl);
          return B('*',a,B('+',B('*',dr,F('ln',l)),B('/',B('*',r,dl),l)));}
      case 'f':var u=a.a[0],du=der(u,v),n=a.n,g;
        switch(n){case 'sin':g=F('cos',u);break;case 'cos':g={t:'u',x:F('sin',u)};break;case 'tan':g=B('+',C(1),B('^',F('tan',u),C(2)));break;
          case 'exp':g=a;break;case 'ln':g=B('/',C(1),u);break;case 'log':g=B('/',C(1),B('*',u,F('ln',C(10))));break;
          case 'sqrt':g=B('/',C(1),B('*',C(2),a));break;case 'cbrt':g=B('/',C(1),B('*',C(3),B('^',a,C(2))));break;
          case 'atan':g=B('/',C(1),B('+',C(1),B('^',u,C(2))));break;case 'asin':g=B('/',C(1),F('sqrt',B('-',C(1),B('^',u,C(2)))));break;
          case 'acos':g={t:'u',x:B('/',C(1),F('sqrt',B('-',C(1),B('^',u,C(2)))))};break;
          case 'sinh':g=F('cosh',u);break;case 'cosh':g=F('sinh',u);break;case 'tanh':g=B('-',C(1),B('^',F('tanh',u),C(2)));break;
          case 'abs':g=F('sign',u);break;case 'sign':case 'floor':case 'ceil':case 'round':g=C(0);break;default:throw new Error("Je ne sais pas dériver « "+n+" ».");}
        return B('*',g,du);
    }throw new Error("Dérivation impossible ici.");
  }
  function deriver(txt,v){var a=parse(txt);if(a.t==='eq')throw new Error("Écris une expression, pas une équation.");return aff(simp(simp(der(a,v||'x'))));}
  // -------- comparaison de deux lignes (équivalence par échantillonnage)
  var PTS=[0.37,-1.13,1.91,-2.41,0.83,2.77,-0.59,1.43,-1.87,3.11,0.19,-3.07,1.27,2.03];
  function vals(a,vs,k){var e={};vs.forEach(function(n,j){e[n]=PTS[(k+j*5)%PTS.length]+(j*0.173);if(n==='n'||n==='k')e[n]=Math.round(e[n]*3)+4;});return e;}
  function pr(x){return typeof x==='number'&&isFinite(x);}
  function comparer(t1,t2){
    var a=parse(t1),b=parse(t2),ea=a.t==='eq',eb=b.t==='eq';
    if(ea!==eb)return {ok:false,code:'type',msg:ea?"La ligne précédente est une équation, celle-ci n'en est pas une.":"Cette ligne est une équation alors que la précédente n'en est pas une."};
    var vs=listeVars({t:'b',o:'+',l:a,r:b}),ok=0,bad=null,rat=null,exacts=true;
    var fa=ea?a:{t:'eq',l:a,r:C(0)};
    for(var k=0;k<PTS.length&&ok<9;k++){
      var env=vals(a,vs,k),x,y;try{x=ev(a,env);y=ev(b,env);}catch(er){continue;}
      if(!pr(x)||!pr(y))continue;
      if(!ea){
        if(Math.abs(x-y)>1e-7*Math.max(1,Math.abs(x),Math.abs(y))){bad={env:env,x:x,y:y};break;}
      }else{
        if(Math.abs(x)<1e-9&&Math.abs(y)<1e-9){ok++;continue;}
        if(Math.abs(x)<1e-9||Math.abs(y)<1e-9){bad={env:env,x:x,y:y,eq:1};break;}
        var q=y/x;if(rat===null)rat=q;else if(Math.abs(q-rat)>1e-6*Math.max(1,Math.abs(rat))){bad={env:env,x:x,y:y,eq:1};break;}
      }
      ok++;
    }
    if(ok<3&&!bad)return {ok:null,code:'indet',msg:"Je n'ai pas pu comparer ces deux lignes (division par zéro ou domaine particulier)."};
    if(bad){
      var d=vs.length?(' pour '+vs.map(function(n){return n+' = '+nombre(bad.env[n]);}).join(', ')):'';
      if(ea){
        var impl=ea&&vs.length===1?consequence(a,b,vs[0]):null;
        if(impl)return {ok:'conseq',code:'conseq',msg:"Les solutions de la ligne précédente sont bien dans celle-ci, mais celle-ci en a peut-être en plus : vérifie-les à la fin (substitution)."};
        return {ok:false,code:'eq',msg:"Les deux équations n'ont pas les mêmes solutions"+d+". Regarde si tu as fait la même opération des deux côtés."};
      }
      return {ok:false,code:'val',msg:"Ces deux lignes ne sont pas égales"+d+" : la précédente vaut "+nombre(bad.x)+" et celle-ci "+nombre(bad.y)+".",x:bad.x,y:bad.y};
    }
    return {ok:true,code:'ok',msg:ea?"Les deux équations ont les mêmes solutions. ✔":"Cette ligne est bien égale à la précédente. ✔"};
  }
  function racines(a,v,lo,hi){
    var R=[],N=4000,h=(hi-lo)/N,f=function(x){var e={};e[v]=x;try{return ev(a,e);}catch(er){return NaN;}};
    var px=lo,py=f(lo);
    for(var i=1;i<=N;i++){var x=lo+i*h,y=f(x);
      if(pr(py)&&pr(y)){
        if(py===0){R.push(px);}
        else if(py*y<0){var u=px,w=x,fu=py;for(var k=0;k<80;k++){var m=(u+w)/2,fm=f(m);if(fu*fm<=0)w=m;else{u=m;fu=fm;}}
          var r=(u+w)/2;if(Math.abs(f(r))<1e-6*Math.max(1,Math.abs(py),Math.abs(y))*50)R.push(r);}
        else if(Math.abs(y)<1e-9&&Math.abs(py)>0&&Math.abs(f(x+h/2))>1e-12)R.push(x);
      }px=x;py=y;}
    var U=[];R.sort(function(p,q){return p-q;}).forEach(function(r){if(!U.length||Math.abs(r-U[U.length-1])>1e-5)U.push(r);});return U;
  }
  function consequence(a,b,v){try{var ra=racines(a,v,-50,50);if(!ra.length)return false;var sb=function(x){var e={};e[v]=x;return Math.abs(ev(b,e));};
    return ra.every(function(r){return sb(r)<1e-5*Math.max(1,Math.abs(r));});}catch(er){return false;}}
  function resoudre(txt){
    var a=parse(txt);if(a.t!=='eq')throw new Error("Écris une équation avec le signe =.");
    var vs=listeVars(a);if(vs.length!==1)throw new Error("Je résous les équations à une seule inconnue.");
    var r=racines(a,vs[0],-1000,1000);return {v:vs[0],r:r,txt:r.length?r.map(function(x){return vs[0]+' = '+fraction(x);}).join('   ou   '):"Aucune solution réelle trouvée (entre −1000 et 1000)."};
  }
  function fraction(v){
    if(!isFinite(v))return nombre(v);var n=Math.round(v);if(Math.abs(v-n)<1e-9)return nombre(n);
    for(var d=2;d<=1000;d++){var m=Math.round(v*d);if(Math.abs(v-m/d)<1e-9){var neg=m<0;m=Math.abs(m);return (neg?'−':'')+m+'/'+d+'  (≈ '+nombre(v)+')';}}
    return nombre(v);
  }
  function calculer(txt){
    var a=parse(txt);if(a.t==='eq')throw new Error("C'est une équation : utilise « Résoudre ».");
    var vs=listeVars(a);if(vs.length)throw new Error("Il reste des lettres ("+vs.join(', ')+") : donne-leur une valeur, ou utilise « Dériver »/« Résoudre ».");
    var v=ev(a,{});if(!pr(v))throw new Error(isNaN(v)?"Ce calcul n'est pas défini (division par zéro, racine d'un négatif…).":"Le résultat est infini.");
    return {v:v,txt:fraction(v)};
  }
  // -------- compilation : un arbre devient une vraie fonction JavaScript (rapide : le moteur du WebView la traduit en code machine)
  function puiss(l,r){if(l<0&&r!==Math.floor(r)){var q=1/r;if(Math.abs(q-Math.round(q))<1e-9&&Math.round(q)%2!==0)return -Math.pow(-l,r);return NaN;}return Math.pow(l,r);}
  var FNJS={sin:'Math.sin',cos:'Math.cos',tan:'Math.tan',asin:'Math.asin',acos:'Math.acos',atan:'Math.atan',sinh:'Math.sinh',cosh:'Math.cosh',tanh:'Math.tanh',
    exp:'Math.exp',ln:'Math.log',log:'Math.log10',sqrt:'Math.sqrt',cbrt:'Math.cbrt',abs:'Math.abs',floor:'Math.floor',ceil:'Math.ceil',round:'Math.round',sign:'Math.sign'};
  // compiler(arbre) -> function(x,y,t,p) ; p = objet des paramètres (a, b, c…). Une égalité devient « gauche − droite ».
  function compiler(a){
    var Q=[];
    function g(n){
      switch(n.t){
        case 'c':return isFinite(n.v)?'('+n.v+')':'NaN';
        case 'v':return (n.n==='x'||n.n==='y'||n.n==='t')?n.n:'p['+JSON.stringify(n.n)+']';
        case 'u':return '(-'+g(n.x)+')';
        case 'b':return n.o==='^'?'P('+g(n.l)+','+g(n.r)+')':'('+g(n.l)+n.o+g(n.r)+')';
        case 'f':return n.n==='fact'?'F('+g(n.a[0])+')':FNJS[n.n]+'('+g(n.a[0])+')';
        case 'eq':return '('+g(n.l)+'-'+g(n.r)+')';
        case 's':var i=Q.length;Q.push(n);return 'Q['+i+'](x,y,t,p)';
      }
      throw new Error('Expression non compilable.');
    }
    var code=g(a);
    var QF=Q.map(function(n){return function(x,y,t,p){var env=Object.assign({x:x,y:y,t:t},p||{});return ev(n,env);};});
    return new Function('P','F','Q','return function(x,y,t,p){return '+code+';}')(puiss,fact,QF);
  }
  return {derivAst:function(a,v){return simp(simp(der(a,v||'x')));},simpAst:simp,compiler:compiler,evaluer:ev,parse:parse,aff:aff,calculer:calculer,deriver:deriver,resoudre:resoudre,comparer:comparer,vars:listeVars,nombre:nombre,fraction:fraction};
})();

var CONTENU=(function(){
  var M=MOTEUR;
  function hash(s){var h=2166136261;for(var i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619);}return h>>>0;}
  function rng(seed){var a=seed>>>0;return function(){a=(a+0x6D2B79F5)|0;var t=Math.imul(a^(a>>>15),1|a);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296;};}
  function ent(r,a,b){return a+Math.floor(r()*(b-a+1));}
  function pick(r,t){return t[Math.floor(r()*t.length)];}
  function sg(n,p){return (n<0?'−':(p?'':'+'))+Math.abs(n);}   // signe collé
  function ter(c,v,premier){if(c===0)return '';var s=c<0?'−':(premier?'':'+');var a=Math.abs(c);return s+(a===1&&v?'':a)+(v||'');}
  var NIV={college:'Collège',lycee:'Lycée',univ:'Université'};
  // ---------------------------------------------------------------- défis flash (5 à 10 min), recalculés chaque jour
  var FLASH={
    college:[
      function(r){var a=ent(r,2,9),x=ent(r,-6,12),b=ent(r,-9,15),c=a*x+b;
        return {t:'Équation du jour',e:'Résous : '+a+'x '+(b<0?'−':'+')+' '+Math.abs(b)+' = '+c+'. Donne la valeur de x.',rep:{type:'num',val:x},
          ind:['Enlève '+b+' (ou ajoute '+(-b)+') des deux côtés pour isoler le terme en x.','Tu obtiens '+a+'x = '+(c-b)+'. Il reste à diviser par '+a+'.'],
          sol:String(x),expl:a+'x = '+c+' '+(b<0?'+':'−')+' '+Math.abs(b)+' = '+(c-b)+', donc x = '+(c-b)+' ÷ '+a+' = '+x+'.'};},
      function(r){var p=ent(r,10,90)*100,t=pick(r,[10,15,20,25,30,40]),n=p*(100-t)/100;
        return {t:'Soldes au marché',e:'Un sac coûte '+p+' KMF. Il est soldé à −'+t+' %. Quel est son nouveau prix, en KMF ?',rep:{type:'num',val:n},
          ind:[t+' % de '+p+' = '+p+' × '+t+' ÷ 100.','Soustrais cette remise du prix de départ.'],sol:String(n),
          expl:'Remise = '+(p*t/100)+' KMF. Nouveau prix = '+p+' − '+(p*t/100)+' = '+n+' KMF.'};},
      function(r){var a=ent(r,2,9),s=r()<0.5?1:-1,sol='x^2'+(s>0?'+':'-')+(2*a)+'x+'+(a*a);
        return {t:'Identité remarquable',e:'Développe et réduis : (x '+(s>0?'+':'−')+' '+a+')²',rep:{type:'expr',val:sol,sans:'('},
          ind:['(a '+(s>0?'+':'−')+' b)² = a² '+(s>0?'+':'−')+' 2ab + b².','Ici a = x et b = '+a+'.'],sol:sol,
          expl:'x² '+(s>0?'+':'−')+' 2×x×'+a+' + '+a+'² = x² '+(s>0?'+':'−')+' '+(2*a)+'x + '+(a*a)+'.'};},
      function(r){var f=[[1,2,1,3],[1,2,1,4],[2,3,1,6],[3,4,1,2],[1,3,1,6],[2,5,1,10],[3,5,1,10]],q=pick(r,f),v=q[0]/q[1]+q[2]/q[3];
        return {t:'Fractions',e:'Calcule '+q[0]+'/'+q[1]+' + '+q[2]+'/'+q[3]+'. Tu peux répondre par une fraction (ex. 5/6) ou un décimal.',rep:{type:'num',val:v,tol:0.0006},
          ind:['Mets les deux fractions sur le même dénominateur.','Le plus petit dénominateur commun de '+q[1]+' et '+q[3]+' est '+(q[1]*q[3]/gcd(q[1],q[3]))+'.'],sol:q[0]+'/'+q[1]+'+'+q[2]+'/'+q[3],
          expl:'Après mise au même dénominateur on additionne les numérateurs : le résultat vaut '+M.fraction(v)+'.'};},
      function(r){var L=ent(r,5,15),l=ent(r,3,L-1);
        return {t:'Aire et périmètre',e:'Un champ rectangulaire mesure '+L+' m sur '+l+' m. Quelle est son aire, en m² ?',rep:{type:'num',val:L*l},
          ind:['Aire du rectangle = longueur × largeur.'],sol:String(L*l),expl:'Aire = '+L+' × '+l+' = '+(L*l)+' m².'};}
    ],
    lycee:[
      function(r){var p=ent(r,-6,6),q=ent(r,-6,6);if(p===q)q=p+3;var S=p+q,P=p*q;
        return {t:'Équation du second degré',e:'Résous x² '+(S===0?'':(-S<0?'−':'+')+' '+(Math.abs(S)===1?'':Math.abs(S))+'x ')+(P<0?'−':'+')+' '+Math.abs(P)+' = 0. Donne les deux solutions séparées par « ; ».',
          rep:{type:'set',val:[p,q]},ind:['Cherche deux nombres de somme '+S+' et de produit '+P+', ou calcule Δ = b² − 4ac.','Δ = '+(S*S-4*P)+', donc les racines sont (−b ± √Δ) ÷ 2a.'],
          sol:p+';'+q,expl:'Somme '+S+' et produit '+P+' : les solutions sont '+Math.min(p,q)+' et '+Math.max(p,q)+'.'};},
      function(r){var a=ent(r,2,6),b=ent(r,2,9),sol=(3*a)+'x^2+'+b;
        return {t:'Dérivée',e:'Dérive f(x) = '+a+'x³ + '+b+'x. Écris f\'(x).',rep:{type:'expr',val:sol},
          ind:['(xⁿ)\' = n·xⁿ⁻¹ ; (x)\' = 1.','Dérive terme par terme : '+a+'x³ → '+(3*a)+'x²…'],sol:sol,expl:'f\'(x) = '+(3*a)+'x² + '+b+'.'};},
      function(r){var u0=ent(r,2,12),d=ent(r,2,7),n=ent(r,8,25);
        return {t:'Suite arithmétique',e:'Une suite arithmétique a u₀ = '+u0+' et pour raison '+d+'. Calcule u'+n+'.',rep:{type:'num',val:u0+n*d},
          ind:['Pour une suite arithmétique, uₙ = u₀ + n × raison.'],sol:String(u0+n*d),expl:'u'+n+' = '+u0+' + '+n+'×'+d+' = '+(u0+n*d)+'.'};},
      function(r){var a=ent(r,1,4),b=ent(r,-5,5),c=ent(r,-6,6),k=ent(r,-3,4),v=a*k*k+b*k+c;
        return {t:'Image par une fonction',e:'f(x) = '+a+'x² '+(b<0?'−':'+')+' '+Math.abs(b)+'x '+(c<0?'−':'+')+' '+Math.abs(c)+'. Calcule f('+k+').',rep:{type:'num',val:v},
          ind:['Remplace x par '+(k<0?'('+k+')':k)+' partout, attention aux signes.'],sol:String(v),expl:'f('+k+') = '+v+'.'};}
    ],
    univ:[
      function(r){var a=ent(r,1,6),k=ent(r,2,5),v=a*k*k*k/3;
        return {t:'Intégrale',e:'Calcule ∫ de 0 à '+k+' de '+(a===1?'':a)+'x² dx. (fraction ou décimal)',rep:{type:'num',val:v,tol:0.001},
          ind:['Une primitive de x² est x³/3.','Calcule F('+k+') − F(0).'],sol:'int('+a+'*x^2;x;0;'+k+')',expl:'F(x) = '+a+'x³/3 donc F('+k+') − F(0) = '+M.fraction(v)+'.'};},
      function(r){var a=ent(r,2,6),sol=(2*a)+'*x*cos('+a+'*x^2)';
        return {t:'Dérivée composée',e:'Dérive f(x) = sin('+a+'x²).',rep:{type:'expr',val:sol},
          ind:['(sin u)\' = u\'·cos u.','Ici u = '+a+'x² donc u\' = '+(2*a)+'x.'],sol:sol,expl:'f\'(x) = '+(2*a)+'x·cos('+a+'x²).'};},
      function(r){var q=pick(r,[2,3]),n=ent(r,4,8),v=(Math.pow(q,n+1)-1)/(q-1);
        return {t:'Somme géométrique',e:'Calcule la somme des '+q+'^k pour k allant de 0 à '+n+'.',rep:{type:'num',val:v},
          ind:['Somme géométrique : (1 − qⁿ⁺¹) ÷ (1 − q).'],sol:'sum('+q+'^k;k;0;'+n+')',expl:'(q^(n+1) − 1) ÷ (q − 1) = '+v+'.'};},
      function(r){var a=ent(r,2,9);
        return {t:'Limite classique',e:'Calcule la limite de sin('+a+'x) ÷ x quand x tend vers 0.',rep:{type:'num',val:a},
          ind:['sin(u) ÷ u tend vers 1 quand u tend vers 0.','Écris sin('+a+'x)/x = '+a+' × sin('+a+'x)/('+a+'x).'],sol:String(a),expl:'La limite vaut '+a+'.'};},
      function(r){var a=ent(r,1,6),b=ent(r,-4,5),c=ent(r,-4,5),d=ent(r,1,7),v=a*d-b*c;
        return {t:'Déterminant',e:'Calcule le déterminant de la matrice (('+a+' ; '+b+') ; ('+c+' ; '+d+')), c\'est-à-dire a×d − b×c.',rep:{type:'num',val:v},
          ind:['det = (ligne 1, colonne 1) × (ligne 2, colonne 2) − (ligne 1, colonne 2) × (ligne 2, colonne 1).'],sol:String(v),expl:a+'×'+d+' − ('+b+')×('+c+') = '+v+'.'};}
    ]
  };
  function gcd(a,b){return b?gcd(b,a%b):a;}
  function flashDuJour(niv,date,essai){var r=rng(hash(date+'|'+niv+'|'+(essai||0))),t=FLASH[niv]||FLASH.college,g=pick(r,t)(r);return g;}
  // ---------------------------------------------------------------- problèmes de la semaine et grands défis
  var BANQUE=[
    {id:'s_marche',type:'semaine',niv:'college',t:'Le marché de Moroni',jours:5,
      ctx:'Au marché, 3 mangues et 2 ananas coûtent 1300 KMF. 1 mangue et 4 ananas coûtent 1400 KMF. Quel est le prix d\'une mangue et celui d\'un ananas ?',
      etapes:[
        {t:'Exprimer m',c:'Dans la 2e situation (m + 4a = 1400), écris m en fonction de a. Écris une équation de la forme m = …',rep:{type:'eq',val:'m=1400-4a'},sol:'m=1400-4a',ind:['Passe 4a de l\'autre côté de l\'égalité.']},
        {t:'Remplacer',c:'Remplace m dans 3m + 2a = 1300 puis réduis pour obtenir une équation de la forme 10a = …',rep:{type:'eq',val:'10a=2900'},sol:'10a=2900',ind:['Écris 3(1400 − 4a) + 2a = 1300 puis développe.','4200 − 12a + 2a = 1300.']},
        {t:'Prix de l\'ananas',c:'Quel est le prix d\'un ananas (en KMF) ?',rep:{type:'num',val:290},sol:'290',ind:['Divise 2900 par 10.']},
        {t:'Prix de la mangue',c:'Quel est le prix d\'une mangue (en KMF) ?',rep:{type:'num',val:240},sol:'240',ind:['Utilise m = 1400 − 4a.']},
        {t:'Vérification',c:'Combien coûtent 2 mangues et 3 ananas (en KMF) ?',rep:{type:'num',val:1350},sol:'2*240+3*290',ind:['2 × 240 + 3 × 290.']}]},
    {id:'s_reservoir',type:'semaine',niv:'college',t:'Remplir le réservoir',jours:4,
      ctx:'Un réservoir cylindrique a un rayon de 1 m et une hauteur de 2 m. On le remplit avec un robinet qui débite 20 litres par minute. (1 m³ = 1000 L)',
      etapes:[
        {t:'Volume en m³',c:'Calcule le volume V = π × r² × h en m³ (tu peux utiliser π).',rep:{type:'num',val:2*Math.PI,tol:0.01},sol:'2pi',ind:['r = 1 donc r² = 1.','V = π × 1 × 2.']},
        {t:'Volume en litres',c:'Convertis ce volume en litres.',rep:{type:'num',val:2000*Math.PI,tol:1},sol:'2000pi',ind:['Multiplie le volume en m³ par 1000.']},
        {t:'Temps en minutes',c:'En combien de minutes le réservoir est-il plein ?',rep:{type:'num',val:100*Math.PI,tol:0.5},sol:'100pi',ind:['Temps = volume ÷ débit.']},
        {t:'Temps en heures',c:'Convertis en heures (valeur décimale).',rep:{type:'num',val:100*Math.PI/60,tol:0.02},sol:'100pi/60',ind:['Divise les minutes par 60.']}]},
    {id:'s_cloture',type:'semaine',niv:'lycee',t:'La clôture optimale',jours:5,
      ctx:'Un éleveur a 40 m de grillage pour clôturer un enclos rectangulaire adossé à un mur : seuls 3 côtés sont à grillager. On note x la largeur (les 2 côtés perpendiculaires au mur). Comment maximiser l\'aire ?',
      etapes:[
        {t:'Écrire l\'aire',c:'Écris l\'aire A(x) en fonction de x (la longueur parallèle au mur vaut 40 − 2x).',rep:{type:'expr',val:'x*(40-2x)'},sol:'x*(40-2x)',ind:['Aire = largeur × longueur.']},
        {t:'Dériver',c:'Calcule A\'(x) (forme réduite).',rep:{type:'expr',val:'-4x+40'},sol:'-4x+40',ind:['Développe d\'abord : A(x) = −2x² + 40x.']},
        {t:'Annuler la dérivée',c:'Pour quelle valeur de x a-t-on A\'(x) = 0 ?',rep:{type:'num',val:10},sol:'10',ind:['Résous −4x + 40 = 0.']},
        {t:'Aire maximale',c:'Quelle est l\'aire maximale (en m²) ?',rep:{type:'num',val:200},sol:'10*(40-20)',ind:['Calcule A(10).']}]},
    {id:'s_population',type:'semaine',niv:'lycee',t:'Croissance d\'une population',jours:6,
      ctx:'Un village compte 12 000 habitants. Sa population augmente de 3 % par an. On note u(n) la population après n années.',
      etapes:[
        {t:'Formule de u(n)',c:'Écris u(n) en fonction de n (suite géométrique de raison 1,03). Utilise ^ pour la puissance.',rep:{type:'expr',val:'12000*1.03^n'},sol:'12000*1.03^n',ind:['Augmenter de 3 % revient à multiplier par 1,03.']},
        {t:'Après 5 ans',c:'Calcule u(5) (arrondi à l\'unité près, ou plus précis).',rep:{type:'num',val:12000*Math.pow(1.03,5),tol:1},sol:'12000*1.03^5',ind:['Remplace n par 5 dans ta formule.']},
        {t:'Doublement',c:'Au bout de combien d\'années entières la population aura-t-elle dépassé 24 000 habitants ?',rep:{type:'num',val:24},sol:'24',ind:['Résous 1,03^n > 2 avec le logarithme : n > ln 2 ÷ ln 1,03.','ln 2 ÷ ln 1,03 ≈ 23,45 : prends l\'entier suivant.']}]},
    {id:'s_pluie',type:'semaine',niv:'univ',t:'Pluie cumulée par intégration',jours:6,
      ctx:'Pendant une averse de 6 heures, l\'intensité de pluie (en mm/h) est r(t) = t(6 − t)/3. La pluie totale est l\'intégrale de r sur [0 ; 6].',
      etapes:[
        {t:'Primitive',c:'Écris la primitive F(t) de r qui vaut 0 en t = 0.',rep:{type:'expr',val:'t^2-t^3/9'},sol:'t^2-t^3/9',ind:['r(t) = 2t − t²/3.','Primitive de 2t : t² ; de t²/3 : t³/9.']},
        {t:'Pluie totale',c:'Calcule la hauteur d\'eau tombée (en mm) : F(6) − F(0).',rep:{type:'num',val:12},sol:'int(t*(6-t)/3;t;0;6)',ind:['Calcule F(6) = 36 − 24.']},
        {t:'Intensité moyenne',c:'Quelle est l\'intensité moyenne (mm/h) sur ces 6 heures ?',rep:{type:'num',val:2},sol:'12/6',ind:['Moyenne = intégrale ÷ longueur de l\'intervalle.']},
        {t:'Instant du pic',c:'À quel instant t (en h) l\'intensité est-elle maximale ?',rep:{type:'num',val:3},sol:'3',ind:['Annule la dérivée r\'(t) = (6 − 2t)/3.']},
        {t:'Intensité maximale',c:'Quelle est l\'intensité maximale (mm/h) ?',rep:{type:'num',val:3},sol:'3*(6-3)/3',ind:['Calcule r(3).']}]},
    {id:'s_newton',type:'semaine',niv:'univ',t:'Le café qui refroidit',jours:6,
      ctx:'Loi de Newton : T(t) = 20 + 60·e^(−kt) (température en °C, t en minutes). Après 10 minutes, la température est 50 °C.',
      etapes:[
        {t:'Trouver k',c:'Détermine k (décimal, tu peux utiliser ln).',rep:{type:'num',val:Math.LN2/10,tol:0.0002},sol:'ln(2)/10',ind:['20 + 60e^(−10k) = 50 donne e^(−10k) = 1/2.']},
        {t:'Température à 30 min',c:'Quelle est T(30) en °C ?',rep:{type:'num',val:27.5,tol:0.05},sol:'27.5',ind:['e^(−30k) = (e^(−10k))³ = 1/8.']},
        {t:'Temps pour 25 °C',c:'Au bout de combien de minutes T = 25 °C ?',rep:{type:'num',val:10*Math.log(12)/Math.LN2,tol:0.05},sol:'10*ln(12)/ln(2)',ind:['60e^(−kt) = 5 donc e^(−kt) = 1/12.']},
        {t:'Vitesse initiale',c:'Quelle est T\'(0) en °C/min ?',rep:{type:'num',val:-60*Math.LN2/10,tol:0.002},sol:'-6*ln(2)',ind:['T\'(t) = −60k·e^(−kt).']}]},
    {id:'g_eau',type:'grand',niv:'college',t:'Eau pour mon quartier',jours:30,
      ctx:'Ton quartier compte 40 familles de 5 personnes. Chaque personne utilise 40 litres d\'eau par jour. Tu dois concevoir un plan pour 30 jours et le défendre dans un rapport.',
      etapes:[
        {t:'Besoin par jour',c:'Combien de litres le quartier consomme-t-il en 1 jour ?',rep:{type:'num',val:8000},sol:'40*5*40',ind:['Nombre de personnes × 40 L.']},
        {t:'Besoin sur 30 jours',c:'Combien de m³ faut-il pour 30 jours ?',rep:{type:'num',val:240},sol:'8000*30/1000',ind:['Convertis les litres en m³ à la fin.']},
        {t:'Citernes',c:'Une citerne contient 10 m³. De combien de citernes a-t-on besoin au minimum pour 30 jours ?',rep:{type:'num',val:24},sol:'24',ind:['Divise 240 par 10.']},
        {t:'Une pompe',c:'Une pompe fournit 500 L par heure. Combien d\'heures par jour doit-elle fonctionner pour couvrir le besoin quotidien ?',rep:{type:'num',val:16},sol:'8000/500',ind:['Heures = litres par jour ÷ débit.']},
        {t:'Rapport',c:'Rédige ton rapport : hypothèses, calculs, justification et conclusion.',rep:{type:'texte'},sol:'',ind:['Commence par « On suppose que… », donne les calculs, explique avec « car/donc », termine par « Conclusion : … ».']}]},
    {id:'g_pluie',type:'grand',niv:'lycee',t:'Prévoir la pluie du mois',jours:30,
      ctx:'Relevé de pluie (mm) sur 10 jours consécutifs, du jour 0 au jour 9 : 0 ; 2 ; 5 ; 12 ; 20 ; 14 ; 8 ; 3 ; 1 ; 0. Tu veux estimer la pluie totale et construire un modèle simple.',
      etapes:[
        {t:'Total et moyenne',c:'Quelle est la pluie moyenne par jour (mm) sur ces 10 jours ?',rep:{type:'num',val:6.5},sol:'65/10',ind:['Additionne les 10 valeurs puis divise par 10.']},
        {t:'Le jour du pic',c:'Quel jour (numéro de 0 à 9) a-t-il plu le plus ?',rep:{type:'num',val:4},sol:'4',ind:['Cherche la valeur maximale : 20 mm.']},
        {t:'Méthode des trapèzes',c:'Estime l\'aire sous la courbe entre le jour 0 et le jour 9 avec la méthode des trapèzes (somme des (a+b)/2).',rep:{type:'num',val:65},sol:'65',ind:['Additionne (0+2)/2, (2+5)/2, etc.']},
        {t:'Modèle parabole',c:'Une parabole passant par (0 ; 0) et (9 ; 0) s\'écrit f(t) = −k·t(t − 9). Avec k = 1, calcule f(4,5), le sommet.',rep:{type:'num',val:20.25,tol:0.01},sol:'-4.5*(4.5-9)',ind:['t(t − 9) = 4,5 × (−4,5).']},
        {t:'Rapport',c:'Compare ton modèle aux mesures et conclus : peut-on prévoir la pluie du mois ? Explique tes hypothèses.',rep:{type:'texte'},sol:'',ind:['Dis ce qui colle bien (le pic) et ce que le modèle ignore (le vent, les jours sans pluie…).']}]},
    {id:'g_temp',type:'grand',niv:'univ',t:'Modéliser la température d\'une journée',jours:30,
      ctx:'On modélise la température de Moroni par T(t) = 24 + 5·sin(π(t − 8)/12) (°C), t en heures de 0 à 24. Tu dois analyser le modèle et discuter ses limites.',
      etapes:[
        {t:'Dérivée',c:'Écris T\'(t).',rep:{type:'expr',val:'5*pi/12*cos(pi*(t-8)/12)'},sol:'5*pi/12*cos(pi*(t-8)/12)',ind:['(sin u)\' = u\'cos u avec u\' = π/12.']},
        {t:'Température maximale',c:'Quelle est la température maximale (°C) ?',rep:{type:'num',val:29},sol:'24+5',ind:['Le sinus vaut au maximum 1.']},
        {t:'Heure du maximum',c:'À quelle heure la température est-elle maximale ?',rep:{type:'num',val:14},sol:'14',ind:['π(t − 8)/12 = π/2.']},
        {t:'Moyenne sur 24 h',c:'Quelle est la température moyenne sur 24 h ?',rep:{type:'num',val:24},sol:'24',ind:['Le sinus a une moyenne nulle sur une période complète.']},
        {t:'Chaleur de 6 h à 18 h',c:'Calcule ∫ de 6 à 18 de T(t) dt (valeur décimale).',rep:{type:'num',val:321.08,tol:0.1},sol:'int(24+5*sin(pi*(t-8)/12);t;6;18)',ind:['L\'intégrale de 24 vaut 24 × 12 = 288.','Primitive de sin(π(t−8)/12) : −(12/π)cos(π(t−8)/12).']},
        {t:'Rapport',c:'Discute la validité du modèle (hypothèses, limites, comparaison avec la réalité) et conclus.',rep:{type:'texte'},sol:'',ind:['Un modèle est périodique et lisse : la vraie météo ne l\'est pas. Dis pourquoi c\'est utile quand même.']}]}
  ];
  // ---------------------------------------------------------------- vérification d'une réponse
  function nombreDe(txt){return M.calculer(txt).v;}
  function verifier(spec,txt){
    txt=String(txt||'').trim();if(!txt)return {ok:false,m:'Écris ta réponse avec le clavier.'};
    try{
      if(spec.type==='num'){
        var a=M.parse(txt);if(a.t==='eq'){var b=a.r;if(a.l.t==='v')txt=M.aff(b);else return {ok:false,m:'Donne uniquement le résultat (un nombre).'};}
        var v=nombreDe(txt),e=spec.val,tol=spec.tol||1e-6*Math.max(1,Math.abs(e));
        if(Math.abs(v-e)<=tol)return {ok:true,m:'Exact ! ✔'};
        var proche=Math.abs(v-e)<Math.abs(e)*0.15+0.5;
        return {ok:false,m:proche?'Tu es proche, mais ce n\'est pas tout à fait ça. Recompte étape par étape.':'Ce n\'est pas la bonne valeur. Reprends ton calcul ligne par ligne dans l\'Atelier, ou demande un indice.'};
      }
      if(spec.type==='expr'){
        if(spec.sans&&txt.indexOf(spec.sans)>=0)return {ok:false,m:'Ta réponse est peut-être juste, mais elle doit être développée et réduite (sans parenthèses).'};
        var c=M.comparer(spec.val,txt);
        if(c.ok===true)return {ok:true,m:'Exact ! ✔'};
        if(c.code==='type')return {ok:false,m:'Écris une expression, pas une équation.'};
        return {ok:false,m:'Ce n\'est pas équivalent à la bonne réponse. '+(c.msg||'').replace(/Ces deux lignes/,'Ta réponse et la bonne réponse')};
      }
      if(spec.type==='eq'){
        var p=M.parse(txt);if(p.t!=='eq')return {ok:false,m:'Écris une équation avec le signe =.'};
        var c2=M.comparer(spec.val,txt);
        if(c2.ok===true)return {ok:true,m:'Exact ! ✔'};
        return {ok:false,m:'Cette équation n\'est pas équivalente à celle attendue. Vérifie les signes et les opérations des deux côtés.'};
      }
      if(spec.type==='set'){
        var parts=txt.toLowerCase().replace(/\bou\b/g,';').replace(/[a-z]\s*=/g,'').split(';').map(function(s){return s.trim();}).filter(Boolean);
        var vals=parts.map(nombreDe).sort(function(x,y){return x-y;}),att=spec.val.slice().sort(function(x,y){return x-y;});
        if(vals.length===att.length&&vals.every(function(x,i){return Math.abs(x-att[i])<1e-6;}))return {ok:true,m:'Les deux solutions sont justes ! ✔'};
        if(vals.length<att.length)return {ok:false,m:'Il y a '+att.length+' solutions : sépare-les avec « ; ».'};
        return {ok:false,m:'Au moins une solution est fausse. Remplace-les dans l\'équation pour tester.'};
      }
    }catch(er){return {ok:false,m:'⚠ '+er.message};}
    return {ok:false,m:'Réponse non reconnue.'};
  }
  // ---------------------------------------------------------------- analyse de la logique d'une explication rédigée
  var CRIT=[
    ['hyp','Hypothèses','Dis ce que tu supposes ou ce que tu poses (« on suppose que… », « soit x… »).',/hypoth|on suppose|supposons|on pose|posons|soit |soient |on consid|on admet|on note/i],
    ['don','Données et unités','Reprends les données de l\'énoncé avec leurs unités (L, m, KMF, °C, mm, h…).',/\b(l|litres?|m|m²|m³|km|mm|kmf|fc|°c|h|heures?|min|minutes?|kg|s)\b|unit[ée]/i],
    ['met','Méthode ou théorème','Nomme la méthode, la formule ou le théorème utilisé (dérivée, intégrale, identité remarquable, moyenne…).',/th[ée]or[èe]me|formule|identit[ée]|d[ée]riv|int[ée]gr|primitive|syst[èe]me|propri[ée]t[ée]|moyenne|somme|produit|trap[èe]ze|m[ée]thode|mod[èe]le|suite|fonction/i],
    ['cal','Calculs montrés','Montre au moins un calcul avec des nombres et le signe =.',function(t){return /\d/.test(t)&&/=/.test(t);}],
    ['jus','Justification','Explique pourquoi (« car », « donc », « parce que », « ainsi »).',/\bcar\b|\bdonc\b|parce que|puisque|ainsi|d'o[ùu]|c'est pourquoi|alors/i],
    ['con','Conclusion','Termine par une phrase de conclusion qui répond à la question.',/conclu|en r[ée]sum[ée]|finalement|la r[ée]ponse|on en d[ée]duit|r[ée]sultat|au final/i]
  ];
  function analyserLogique(t){
    t=String(t||'');var ok=[],ko=[];
    CRIT.forEach(function(c){var r=typeof c[3]==='function'?c[3](t):c[3].test(t);(r?ok:ko).push(c);});
    var court=t.trim().length<120;
    return {score:ok.length,total:CRIT.length,ok:ok.map(function(c){return c[1];}),manque:ko.map(function(c){return [c[1],c[2]];}),court:court};
  }
  var BADGES=[
    ['premier','Premier pas','🌱','Valider ta première ligne ou étape'],
    ['serie3','Série de 3','🔥','3 jours de suite'],
    ['serie7','Série de 7','⚡','7 jours de suite'],
    ['serie14','Série de 14','🌟','14 jours de suite'],
    ['serie30','Série de 30','👑','30 jours de suite'],
    ['serie60','Série de 60','💎','60 jours de suite'],
    ['serie100','Série de 100','🏆','100 jours de suite'],
    ['flash10','10 flashs','⏱️','Réussir 10 défis flash'],
    ['flash25','25 flashs','🚀','Réussir 25 défis flash'],
    ['flash50','50 flashs','☄️','Réussir 50 défis flash'],
    ['flash100','100 flashs','🌠','Réussir 100 défis flash'],
    ['flashjour','Enchaîneur','🔁','Réussir 5 flashs le même jour'],
    ['parfait5','Sans faute','✨','Réussir 5 flashs du premier coup'],
    ['etapes25','25 étapes','📘','Valider 25 étapes de problèmes'],
    ['etapes100','100 étapes','📚','Valider 100 étapes de problèmes'],
    ['etapes250','250 étapes','🎓','Valider 250 étapes de problèmes'],
    ['semaine','Problème résolu','🧩','Terminer un problème de la semaine'],
    ['semaine3','Triple problème','🧮','Terminer 3 problèmes de la semaine'],
    ['semaine10','10 problèmes','🧠','Terminer 10 problèmes de la semaine'],
    ['grand','Grand défi','🏔️','Terminer un grand défi'],
    ['grand3','3 grands défis','⛰️','Terminer 3 grands défis'],
    ['marathon','Marathonien','🏃','Terminer un défi de 20 questions ou plus'],
    ['sansindice','Sans indice','🎯','Terminer un problème sans aucun indice'],
    ['sansind10','Autonome','🦅','Valider 10 étapes sans indice'],
    ['persev','Persévérant','🔄','Valider une étape après 3 essais ratés'],
    ['logique','Esprit Logique','🧠','Une explication presque parfaite (5/6)'],
    ['logique3','Logique ×3','🔬','3 explications à 5/6 ou plus'],
    ['logique6','Rapport parfait','💯','Une explication parfaite (6/6)'],
    ['chap5','5 chapitres','🗺️','Réussir des questions dans 5 chapitres du programme'],
    ['chap10','10 chapitres','🌍','Réussir des questions dans 10 chapitres du programme'],
    ['maitrise','Spécialiste','🎖️','10 bonnes réponses dans un même chapitre'],
    ['niveaux','Explorateur','🧭','Terminer un défi dans les 3 niveaux (collège, lycée, université)'],
    ['carnet','Carnettiste','📓','Créer un carnet dans l’atelier libre'],
    ['lignes50','50 lignes','✍️','Valider 50 lignes de calcul dans l’atelier'],
    ['murvu','Curieux','👀','Visiter le mur des solutions'],
    ['partage','Partageur','🤝','Partager une solution à la communauté'],
    ['partage3','Généreux','🤲','Partager 3 solutions à la communauté'],
    ['retenu','Solution retenue','⭐','Voir ta solution retenue sur le mur']
  ];
  return {NIV:NIV,flashDuJour:flashDuJour,BANQUE:BANQUE,verifier:verifier,analyserLogique:analyserLogique,CRIT:CRIT,BADGES:BADGES};
})();

"""

JS_ATL = r"""
var ATL=(function(){
  var M=MOTEUR,C=CONTENU,tab=0,clavier=true,vue='hub',defiId=null,cur=null,sheet='note',net={compte:false,co:false},mur={niveau:null,l:null,m:'',ouvert:null,charge:false};
  var PROFIL={cl:''},vuePrec='hub',histoF='tous',troOuv=false,NUAGE={etat:''};
  var SOUM={brouillon:['📝','Brouillon : pas encore envoyé'],attente:['⏳','En attente de connexion : envoi automatique dès que tu es en ligne'],soumis:['📤','Envoyé : l\'équipe va le relire'],verifie:['✅','Vérifié par l\'équipe'],retenu:['⭐','Retenu : visible sur le mur des solutions'],refuse:['✖','Refusé']};
  var D=etatVide();
  function suiviVide(){return {hist:{},badges:{},nflash:0,netapes:0,nindices:0,nexpl:0,nfin:0,nparfait:0,nsansind:0,nlog5:0,nlog6:0,npart:0,nlignes:0,chap:{},niv:{},persev:0,marathon:0,carnet:0,mur:0,hh:{}};}
  function etatVide(){return {v:2,carnets:[],cur:null,niveau:'college',defis:[],suivi:suiviVide(),xpj:{d:'',n:0},sid:Math.random().toString(36).slice(2,7),cpt:{semaine:0,grand:0},classeMem:''};}
  // complète un état enregistré par une version plus ancienne (rien n'est perdu)
  function completer(){var v=suiviVide(),k;if(!D.suivi)D.suivi={};for(k in v)if(D.suivi[k]===undefined)D.suivi[k]=v[k];
    if(!D.defis)D.defis=[];if(!D.niveau)D.niveau='college';if(!D.sid)D.sid=Math.random().toString(36).slice(2,7);if(!D.cpt)D.cpt={semaine:0,grand:0};if(D.classeMem===undefined)D.classeMem='';
    D.defis.forEach(function(d){if(!d.journal)d.journal=[];});}
  // classe utilisée pour générer les défis : celle du profil si elle appartient au niveau affiché, sinon une classe type du niveau
  function classeEff(){return (PROFIL.cl&&GEN.niveauDe(PROFIL.cl)===D.niveau)?PROFIL.cl:GEN.classeDefaut(D.niveau);}
  function $(i){return document.getElementById(i);}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function p2(n){return (n<10?'0':'')+n;}
  function iso(d){d=d||new Date();return d.getFullYear()+'-'+p2(d.getMonth()+1)+'-'+p2(d.getDate());}
  function dateDe(s){var a=s.split('-');return new Date(+a[0],+a[1]-1,+a[2],12);}
  function ecart(a,b){return Math.round((dateDe(b)-dateDe(a))/86400000);}
  function plus(s,n){var d=dateDe(s);d.setDate(d.getDate()+n);return iso(d);}
  var MODELES=[
    ['Développer (x+3)²','6ème–3ème','Développe avec l\'identité remarquable (a+b)² = a² + 2ab + b². Écris chaque étape sur une nouvelle ligne.','(x+3)^2'],
    ['Résoudre 2x + 3 = 11','5ème–3ème','Isole x : fais la même opération des deux côtés de l\'égalité, une étape à la fois.','2x+3=11'],
    ['Factoriser x² − 9','3ème–2nde','Reconnais l\'identité a² − b² = (a−b)(a+b) et factorise.','x^2-9'],
    ['Résoudre x² − 5x + 6 = 0','2nde–1ère','Factorise ou calcule le discriminant Δ = b² − 4ac, puis trouve les solutions.','x^2-5x+6=0'],
    ['Dériver x³ + 2x','1ère–Terminale','Dérive terme par terme avec (xⁿ)\' = n·xⁿ⁻¹. Vérifie avec « Dériver ».','x^3+2x']
  ];
  var K=[
    [['7','7'],['8','8'],['9','9'],['÷','/'],['(','('],[')',')'],['4','4'],['5','5'],['6','6'],['×','*'],['x','x'],['^','^'],
     ['1','1'],['2','2'],['3','3'],['−','-'],['√','√(',0],['=','='],['0','0'],[',',','],['π','π'],['+','+'],['x²','^2'],['a/b','/']],
    [['sin','sin('],['cos','cos('],['tan','tan('],['exp','exp('],['ln','ln('],['log','log('],['asin','asin('],['acos','acos('],['atan','atan('],['sinh','sinh('],['cosh','cosh('],['tanh','tanh('],
     ['√','√('],['∛','cbrt('],['|x|','abs('],['n!','!'],['⌊x⌋','floor('],['⌈x⌉','ceil('],['arrondi','round('],['signe','sign('],['π','π'],['e','e'],['∞','∞'],['xⁿ','^']],
    [['x','x'],['y','y'],['z','z'],['t','t'],['n','n'],['k','k'],['a','a'],['b','b'],['c','c'],['m','m'],['u','u'],['v','v'],
     ['π','π'],['e','e'],['∞','∞'],[' ; ',' ; '],['<','<'],['>','>'],['(','('],[')',')'],['|','|'],['!','!'],[',',','],['=','=']],
    [['∫','int(;x;0;1)',7],['Σ','sum(;k;1;10)',8],['x²','^2'],['x³','^3'],['√x','√('],['1/x','1/'],['eˣ','e^'],['ln x','ln('],['2x','2x'],['(a+b)²','(a+b)^2'],['a²−b²','a^2-b^2'],['a/b','/'],['10ⁿ','10^'],['( )','()',1]]
  ];
  var ONGLETS=['123','f(x)','abc','∫ Σ'];
  // ======================================================================= données / suivi
  function sauver(){
    var c=carnet();if(c)c.maj=Date.now();
    try{LK.ev({a:'atl',k:'save',d:JSON.stringify(D),r:JSON.stringify(resume())});}catch(e){}
  }
  function activite(k,n){var h=D.suivi.hist,j=iso();if(!h[j])h[j]={f:0,e:0,l:0};h[j][k]+=(n||1);var H=String(new Date().getHours());D.suivi.hh[H]=(D.suivi.hh[H]||0)+1;}   // hh : à quelle heure l'élève joue (pour proposer le bon moment)
  function actif(j){var h=D.suivi.hist[j];return !!h&&(h.f>0||h.e>0||h.l>=3);}
  function serie(){var j=iso(),n=0;if(!actif(j))j=plus(j,-1);while(actif(j)){n++;j=plus(j,-1);}return n;}
  function meilleureSerie(){var ks=Object.keys(D.suivi.hist).filter(actif).sort(),b=0,c=0,p=null;ks.forEach(function(k){c=(p&&ecart(p,k)===1)?c+1:1;if(c>b)b=c;p=k;});return b;}
  function defiParId(id){for(var i=0;i<D.defis.length;i++)if(D.defis[i].id===id)return D.defis[i];return null;}
  function etapeCourante(d){for(var i=0;i<d.etapes.length;i++)if(!d.etapes[i].ok)return i;return -1;}
  function nbOk(d){return d.etapes.filter(function(e){return e.ok;}).length;}
  function journal(d,k,m){d.journal.push({d:iso(),k:k,m:m});d.maj=Date.now();}
  function enCours(){return D.defis.filter(function(d){return d.type!=='flash'&&d.statut==='en_cours';}).sort(function(a,b){return b.maj-a.maj;});}
  // Flash : celui du jour (la mission quotidienne) est toujours prêt. Une fois réussi, un autre n'est généré QUE si l'élève le demande
  // (bouton « Veux-tu un autre flash ? » en fin de flash, ou carte « Demander un autre flash » du journal) ; il peut refuser puis redemander plus tard.
  function flashDuJourListe(){var j=iso(),base='f'+j+D.niveau,l=[],i=0,d;while((d=defiParId(i?base+'-'+i:base)))l.push(d),i++;return l;}
  function flashEnCours(){var l=flashDuJourListe();for(var i=0;i<l.length;i++)if(l[i].statut!=='termine')return l[i];return null;}
  function creerFlash(){
    var j=iso(),base='f'+j+D.niveau,i=flashDuJourListe().length,id=i?base+'-'+i:base,g;
    try{g=GEN.flash(D.niveau,classeEff(),j,i);}catch(e){g=C.flashDuJour(D.niveau,j,i);}
    var d={id:id,type:'flash',niv:D.niveau,t:g.t,ctx:'',debut:j,echeance:j,etapes:[{t:g.t,c:g.e,rep:g.rep,ind:g.ind,sol:g.sol,expl:g.expl,ch:g.ch||'',ok:false,iu:0,er:0}],statut:'en_cours',journal:[],maj:Date.now(),err:0};
    D.defis.push(d);
    var fl=D.defis.filter(function(x){return x.type==='flash';});
    if(fl.length>80){var vieux=fl.slice(0,fl.length-80).map(function(x){return x.id;});D.defis=D.defis.filter(function(x){return vieux.indexOf(x.id)<0;});}
    return d;
  }
  // le flash à afficher dans le journal : le flash en cours, ou la mission du jour si rien n'a encore été joué, ou rien (tout est réussi : on attend la demande)
  function flashDuJour(){var f=flashEnCours();if(f)return f;return flashDuJourListe().length?null:creerFlash();}
  function nouveauFlash(){var f=flashEnCours()||creerFlash();sauver();ouvrir(f.id);}
  function flashFaitsAuj(){var j=iso();return D.defis.filter(function(x){return x.type==='flash'&&x.statut==='termine'&&x.debut===j;}).length;}
  // défis générés : une proposition est toujours prête ; dès qu'on en commence une, de nouvelles sont calculées (graine = installation + compteur)
  function seedDe(type,k){return D.sid+':'+type+':'+((D.cpt[type]||0)+k);}
  function proposer(type,k){var sd=seedDe(type,k),niv=D.niveau,cl=classeEff(),g=type==='grand'?GEN.grand(niv,cl,sd,k):GEN.probleme(niv,cl,sd,k);g.src='g'+GEN.hash(sd).toString(36);return g;}
  function creerDefi(g){
    var j=iso(),d={id:'d'+Date.now()+Math.random().toString(36).slice(2,4),src:g.src,type:g.type,niv:g.niv,cl:g.cl||'',t:g.t,ctx:g.ctx,debut:j,echeance:plus(j,g.jours),statut:'en_cours',journal:[],maj:Date.now(),err:0,
      etapes:g.etapes.map(function(e){return {t:e.t,c:e.c,rep:e.rep,ind:e.ind,sol:e.sol,expl:e.expl||'',ch:e.ch||'',ok:false,iu:0,er:0};})};
    journal(d,'debut','Défi commencé : '+g.t);D.defis.push(d);return d;}
  function nouveauGen(type,k){
    var g=proposer(type,k||0);
    for(var i=0;i<D.defis.length;i++)if(D.defis[i].src===g.src&&D.defis[i].statut==='en_cours'){ouvrir(D.defis[i].id);return;}
    var d=creerDefi(g);D.cpt[type]=(D.cpt[type]||0)+(type==='grand'?1:2);sauver();ouvrir(d.id);}
  // « défi suivant » depuis un défi terminé : même type, même niveau, nouveau tirage
  function suivantDe(id){var d=defiParId(id);if(!d)return;if(d.niv&&d.niv!==D.niveau)D.niveau=d.niv;
    if(d.type==='flash')nouveauFlash();else nouveauGen(d.type,0);}
  function demarrer(src){
    for(var i=0;i<D.defis.length;i++)if(D.defis[i].src===src&&D.defis[i].statut==='en_cours'){ouvrir(D.defis[i].id);return;}
    var p=C.BANQUE.filter(function(x){return x.id===src;})[0];if(!p)return;
    var j=iso(),d={id:'d'+Date.now(),src:src,type:p.type,niv:p.niv,t:p.t,ctx:p.ctx,debut:j,echeance:plus(j,p.jours),statut:'en_cours',journal:[],maj:Date.now(),
      etapes:p.etapes.map(function(e){return {t:e.t,c:e.c,rep:e.rep,ind:e.ind,sol:e.sol,ok:false,iu:0};})};
    journal(d,'debut','Défi commencé : '+p.t);D.defis.push(d);sauver();ouvrir(d.id);
  }
  function badge(id){if(D.suivi.badges[id])return false;D.suivi.badges[id]=iso();var b=C.BADGES.filter(function(x){return x[0]===id;})[0];recompense(5,0);return b?('🏅 Nouveau trophée : '+b[2]+' '+b[1]):false;}
  function nbType(t){return D.defis.filter(function(d){return d.type===t&&d.statut==='termine';}).length;}
  function chapMax(){var m=0,c=D.suivi.chap||{};for(var k in c)if(c[k]>m)m=c[k];return m;}
  // [valeur actuelle, objectif] des trophées à compter (affiché sous un trophée verrouillé)
  function progres(id){
    var s=D.suivi,se=Math.max(serie(),0),h=s.hist[iso()]||{f:0},T={serie3:[se,3],serie7:[se,7],serie14:[se,14],serie30:[se,30],serie60:[se,60],serie100:[se,100],flash10:[s.nflash,10],flash25:[s.nflash,25],flash50:[s.nflash,50],flash100:[s.nflash,100],
      flashjour:[h.f,5],parfait5:[s.nparfait,5],etapes25:[s.netapes,25],etapes100:[s.netapes,100],etapes250:[s.netapes,250],semaine3:[nbType('semaine'),3],semaine10:[nbType('semaine'),10],grand3:[nbType('grand'),3],
      sansind10:[s.nsansind,10],logique3:[s.nlog5,3],chap5:[Object.keys(s.chap).length,5],chap10:[Object.keys(s.chap).length,10],maitrise:[chapMax(),10],niveaux:[Object.keys(s.niv).length,3],lignes50:[s.nlignes,50],partage3:[s.npart,3]},p=T[id];
    return p?[Math.min(p[0],p[1]),p[1]]:null;}
  function verifBadges(){
    var s=D.suivi,out=[],se=serie(),h=s.hist[iso()]||{f:0};
    var ok={premier:s.netapes+s.nflash>0||Object.keys(s.hist).some(actif),serie3:se>=3,serie7:se>=7,serie14:se>=14,serie30:se>=30,serie60:se>=60,serie100:se>=100,
      flash10:s.nflash>=10,flash25:s.nflash>=25,flash50:s.nflash>=50,flash100:s.nflash>=100,flashjour:h.f>=5,parfait5:s.nparfait>=5,
      etapes25:s.netapes>=25,etapes100:s.netapes>=100,etapes250:s.netapes>=250,semaine3:nbType('semaine')>=3,semaine10:nbType('semaine')>=10,grand3:nbType('grand')>=3,
      marathon:!!s.marathon,sansind10:s.nsansind>=10,persev:!!s.persev,logique3:s.nlog5>=3,logique6:s.nlog6>=1,chap5:Object.keys(s.chap).length>=5,chap10:Object.keys(s.chap).length>=10,maitrise:chapMax()>=10,
      niveaux:Object.keys(s.niv).length>=3,carnet:!!s.carnet,lignes50:s.nlignes>=50,murvu:!!s.mur,partage3:s.npart>=3};
    C.BADGES.forEach(function(b){if(ok[b[0]]){var m=badge(b[0]);if(m)out.push(m);}});
    return out;
  }
  var gainEnCours={rp:0,xp:0};
  function recompense(rp,xp){gainEnCours.rp+=rp;gainEnCours.xp+=xp;}
  function envoyerGain(){if(gainEnCours.rp||gainEnCours.xp){try{LK.ev({a:'atl',k:'rec',rp:gainEnCours.rp,xp:gainEnCours.xp});}catch(e){}gainEnCours={rp:0,xp:0};}}
  // ---------------------------------------------------------------- fusion avec le serveur (même algorithme que suivi_fusion.py : la progression ne recule jamais)
  var COMPT=['nflash','netapes','nindices','nexpl','nfin','nparfait','nsansind','nlog5','nlog6','npart','nlignes','persev','marathon','carnet','mur'],RANG={'':0,brouillon:1,attente:2,soumis:3,refuse:4,verifie:5,retenu:6};
  function nn(x){x=Number(x);return isFinite(x)?x:0;}
  function ni(x){return Math.trunc(nn(x));}
  function isO(x){return !!x&&typeof x==='object'&&!Array.isArray(x);}
  function ob(x){return isO(x)?x:{};}
  function li(x){return Array.isArray(x)?x:[];}
  function cp(x){return JSON.parse(JSON.stringify(x));}
  function canon(x){if(Array.isArray(x))return '['+x.map(canon).join(',')+']';if(isO(x))return '{'+Object.keys(x).sort().map(function(k){return JSON.stringify(k)+':'+canon(x[k]);}).join(',')+'}';return JSON.stringify(x);}
  function nbOkD(d){return li(ob(d).etapes).filter(function(e){return isO(e)&&e.ok;}).length;}
  function cleD(d){var q={};Object.keys(d).forEach(function(k){if(k!=='soum')q[k]=d[k];});return [d.statut==='termine'?1:0,nbOkD(d),nn(d.maj),canon(q)];}
  function cmpC(x,y){for(var i=0;i<x.length;i++){if(x[i]<y[i])return -1;if(x[i]>y[i])return 1;}return 0;}
  function fusionDefi(a,b){
    var gagne=cmpC(cleD(a),cleD(b))>=0,w=gagne?a:b,o=gagne?b:a,r=cp(w);
    if(!r.soum&&o.soum)r.soum=cp(o.soum);
    else if(r.soum&&o.soum&&(RANG[o.soum.statut||'']||0)>(RANG[r.soum.statut||'']||0)&&o.soum.sid)r.soum=cp(o.soum);
    var ea=li(r.etapes),eb=li(o.etapes);
    if(ea.length===eb.length){for(var i=0;i<ea.length;i++)if(isO(ea[i])&&!ea[i].ok&&isO(eb[i])&&eb[i].ok)ea[i]=cp(eb[i]);
      if(ea.length&&ea.every(function(e){return isO(e)&&e.ok;}))r.statut='termine';}
    return r;}
  function fusion(a,b){
    a=cp(ob(a));b=cp(ob(b));var out={v:2},sa=ob(a.suivi),sb=ob(b.suivi),s={},k,i;
    Object.keys(sa).concat(Object.keys(sb)).forEach(function(k){if(COMPT.indexOf(k)<0&&['hist','badges','chap','niv','hh'].indexOf(k)<0){var x=sa[k],y=sb[k],num=function(v){return typeof v==='number';};s[k]=((k in sa)&&(k in sb)&&num(x)&&num(y))?Math.max(x,y):((k in sa)?x:y);}});
    COMPT.forEach(function(k){s[k]=Math.max(ni(sa[k]),ni(sb[k]));});
    var hist={};[ob(sa.hist),ob(sb.hist)].forEach(function(src){Object.keys(src).forEach(function(j){var h=ob(src[j]),c=hist[j]||(hist[j]={f:0,e:0,l:0});['f','e','l'].forEach(function(k){c[k]=Math.max(c[k],ni(h[k]));});});});s.hist=hist;
    var bd={};[ob(sa.badges),ob(sb.badges)].forEach(function(src){Object.keys(src).forEach(function(k){var dt=String(src[k]);bd[k]=(k in bd)?(dt<bd[k]?dt:bd[k]):dt;});});s.badges=bd;
    ['chap','hh'].forEach(function(nom){var cu={};[ob(sa[nom]),ob(sb[nom])].forEach(function(src){Object.keys(src).forEach(function(k){cu[k]=Math.max(cu[k]||0,ni(src[k]));});});s[nom]=cu;});
    var nv={};[ob(sa.niv),ob(sb.niv)].forEach(function(src){Object.keys(src).forEach(function(k){nv[k]=1;});});s.niv=nv;
    out.suivi=s;
    var par={};li(a.defis).concat(li(b.defis)).forEach(function(d){if(!isO(d)||!d.id)return;var id=String(d.id);par[id]=(id in par)?fusionDefi(par[id],d):d;});
    var defis=Object.keys(par).map(function(k){return par[k];}).sort(function(x,y){var p=String(x.debut||''),q=String(y.debut||'');if(p!==q)return p<q?-1:1;p=String(x.id);q=String(y.id);return p<q?-1:(p>q?1:0);});
    var fl=defis.filter(function(d){return d.type==='flash';});
    if(fl.length>80){var vieux=fl.slice(0,fl.length-80);defis=defis.filter(function(d){return vieux.indexOf(d)<0;});}
    out.defis=defis;
    var car={};li(a.carnets).concat(li(b.carnets)).forEach(function(c){if(!isO(c)||!c.id)return;var id=String(c.id);if(!(id in car)||cmpC([nn(c.maj),canon(c)],[nn(car[id].maj),canon(car[id])])>0)car[id]=c;});
    out.carnets=Object.keys(car).map(function(k){return car[k];}).sort(function(x,y){var d=nn(y.maj)-nn(x.maj);if(d)return d;var p=String(x.id),q=String(y.id);return p<q?-1:(p>q?1:0);});
    var ids=out.carnets.map(function(c){return String(c.id);});
    out.cur=ids.indexOf(a.cur)>=0?a.cur:(ids.indexOf(b.cur)>=0?b.cur:null);
    out.niveau=a.niveau||b.niveau||'college';
    out.classeMem=('classeMem' in a)?a.classeMem:(b.classeMem||'');
    out.sid=a.sid||b.sid||'';
    var cpt={};[ob(a.cpt),ob(b.cpt)].forEach(function(src){Object.keys(src).forEach(function(k){cpt[k]=Math.max(cpt[k]||0,ni(src[k]));});});out.cpt=cpt;
    var xa=ob(a.xpj),xb=ob(b.xpj),ka=[String(xa.d||''),ni(xa.n)],kb=[String(xb.d||''),ni(xb.n)];out.xpj=cmpC(ka,kb)>=0?xa:xb;
    return out;}
  // l'état fusionné venu du serveur (autre appareil, ou restauration) est intégré à l'état vivant sans rien perdre de ce qui vient d'être fait ici
  function synchro(e){
    if(!isO(e))return false;
    var avant=canon(D),m=fusion(D,e);
    if(canon(m)===canon(fusion(D,D)))return false;                       // le serveur n'apporte rien de nouveau
    D=m;completer();
    if(vue==='defi'&&!defiParId(defiId))vue='hub';
    sauver();if(vue==='hub'||vue==='histo')rendre();
    return true;}
  // ---------------------------------------------------------------- « bon moment » : un trophée ou une récompense est à portée de main
  var UNITE={flash:['flash','flashs'],etapes:['étape','étapes'],semaine:['problème','problèmes'],grand:['grand défi','grands défis'],sansind:['étape sans indice','étapes sans indice'],logique:['explication','explications'],chap:['chapitre','chapitres'],maitrise:['bonne réponse','bonnes réponses'],niveaux:['niveau','niveaux'],lignes:['ligne','lignes'],partage:['solution partagée','solutions partagées'],parfait:['flash du premier coup','flashs du premier coup'],flashjour:['flash aujourd\'hui','flashs aujourd\'hui']};
  function opportunite(){
    var s=D.suivi,se=serie(),fait=actif(iso()),best=null;
    function nomB(id){var b=C.BADGES.filter(function(y){return y[0]===id;})[0];return b?b[2]+' « '+b[1]+' »':id;}
    function cand(reste,id,t,solo){if(!best||reste<best.reste)best={reste:reste,id:id+':'+reste,t:t,solo:!!solo};}
    [3,7,14,30,60,100].forEach(function(n){var id='serie'+n;if(s.badges[id]||se<1)return;var r=n-se;
      if(fait&&r>=1&&r<=2)cand(r,id,'Encore '+r+' jour'+(r>1?'s':'')+' de série pour le trophée '+nomB(id)+' ! Reviens demain 🔥');
      if(!fait&&r>=1&&r<=2)cand(r,id,'Valide un défi aujourd\'hui : plus que '+r+' jour'+(r>1?'s':'')+' pour le trophée '+nomB(id)+' 🔥',true);});
    C.BADGES.forEach(function(b){var id=b[0];if(s.badges[id]||id.indexOf('serie')===0)return;var pg=progres(id);if(!pg)return;var reste=pg[1]-pg[0];if(reste<1)return;
      if(reste<=3||pg[0]/pg[1]>=0.8){var u=UNITE[id.replace(/\d+$/,'')]||['étape','étapes'];cand(reste,id,'Plus que '+reste+' '+(reste>1?u[1]:u[0])+' pour le trophée '+nomB(id)+' ! +5 RP à gagner 🏅');}});
    var a=enCours()[0];if(a&&nbOk(a)>=1){var r=a.etapes.length-nbOk(a);if(r>=1&&r<=2)cand(r,'defi'+a.id,'Plus que '+r+' étape'+(r>1?'s':'')+' pour terminer « '+a.t+' » et gagner ton bonus 🎁');}
    return best?{id:best.id,t:best.t,solo:best.solo}:null;}
  function meilleureHeure(){var hh=D.suivi.hh||{},b=-1,n=0;Object.keys(hh).forEach(function(h){if(hh[h]>n){n=hh[h];b=+h;}});return (b>=8&&b<=21&&n>=3)?b:17;}
  function resume(){
    var a=enCours()[0],r={serie:serie(),fait:actif(iso()),flash:flashFaitsAuj()>0,maj:iso()};
    if(a){var i=etapeCourante(a);r.titre=a.t;r.etape=nbOk(a);r.total=a.etapes.length;r.prochaine=i>=0?a.etapes[i].t:'';r.restants=ecart(iso(),a.echeance);r.type=a.type;}
    try{var o=opportunite();if(o)r.opp=o;r.hh=meilleureHeure();}catch(e){}
    return r;
  }
  // ======================================================================= vues
  function barre(p,cl){return '<div class="atl-bar '+(cl||'')+'"><i style="width:'+Math.max(0,Math.min(100,p))+'%"></i></div>';}
  function majEntete(t,retour){$('atlTitre').innerHTML=esc(t);}
  function rendre(){
    if(vue==='hub')hub();else if(vue==='histo')vueHisto();else if(vue==='defi')vueDefi();else if(vue==='atelier')vueAtelier();else if(vue==='carnet')vueCarnet();else if(vue==='mur')vueMur();
    majDock();
  }
  function dateFr(j){var a=(j||'').split('-');return a.length===3?a[2]+'/'+a[1]+'/'+a[0]:'';}
  function nuageHtml(){var n=NUAGE.etat,t={ok:['☁️','Progression sauvegardée sur ton compte'+(NUAGE.t?' · '+NUAGE.t:'')],attente:['⏳','Progression à envoyer dès que tu es en ligne'],nocompte:['🔒','Connecte-toi à ton compte (menu Compte) pour sauvegarder ta progression en ligne et la retrouver sur un autre téléphone'],en_cours:['🔄','Synchronisation…']}[n];
    return t?'<div class="atl-cl atl-nuage">'+t[0]+' '+esc(t[1])+'</div>':'';}
  function libClasse(){return (PROFIL.cl&&GEN.niveauDe(PROFIL.cl)===D.niveau)?PROFIL.cl:C.NIV[D.niveau];}
  function hub(){
    var j=iso(),se=serie(),h='';
    var pts='';for(var i=13;i>=0;i--){var jj=plus(j,-i);pts+='<span class="'+(actif(jj)?'on':'')+(i===0?' auj':'')+'" title="'+jj+'"></span>';}
    h+='<div class="atl-jb"><div class="atl-flam">'+(se>0?'🔥':'🌑')+'<b>'+se+'</b><small>jour'+(se>1?'s':'')+' de suite</small></div>'+
       '<div class="atl-jbr"><div class="atl-pts">'+pts+'</div><div class="mut">Meilleure série : '+Math.max(meilleureSerie(),se)+' jour(s)</div>'+
       '<div class="mut">'+(actif(j)?'✔ Série sauvée pour aujourd\'hui':'⏳ Valide un défi aujourd\'hui pour '+(se>0?'garder ta série':'lancer ta série'))+'</div></div></div>';
    h+='<div class="atl-chips">';['college','lycee','univ'].forEach(function(n){h+='<span class="'+(D.niveau===n?'on':'')+'" onclick="ATL.niveau(\''+n+'\')">'+C.NIV[n]+'</span>';});h+='</div>';
    h+='<div class="atl-cl">'+(PROFIL.cl?(GEN.niveauDe(PROFIL.cl)===D.niveau?'🎓 Défis adaptés au programme de <b>'+esc(PROFIL.cl)+'</b>':'🎓 Aperçu du niveau : programme de <b>'+esc(classeEff())+'</b> (ta classe : '+esc(PROFIL.cl)+')'):'🎓 Classe non renseignée : défis du programme de <b>'+esc(classeEff())+'</b>. Ajoute ta classe dans Mon compte.')+'</div>';
    h+=nuageHtml();
    var nf=flashFaitsAuj(),f=flashDuJour();
    h+='<div class="atl-sec">Défi flash du jour · 5 à 10 min</div>';
    if(f)h+='<div class="atl-card fl" onclick="ATL.ouvrir(\''+f.id+'\')"><div class="atl-ci">⏱️</div><div class="atl-cb"><b>'+esc(f.t)+'</b><small>'+(nf?'Flash n°'+(nf+1)+' du jour · '+nf+' réussi'+(nf>1?'s':'')+' aujourd\'hui.':'Un petit problème adapté à ta classe. Garde ta série !')+'</small></div><span class="atl-tag">+3 RP</span></div>';
    else h+='<div class="atl-card fl" onclick="ATL.nouveauFlash()"><div class="atl-ci">➕</div><div class="atl-cb"><b>Demander un autre flash</b><small>✔ '+nf+' flash'+(nf>1?'s':'')+' réussi'+(nf>1?'s':'')+' aujourd\'hui. Envie d\'un autre ? Touche ici, quand tu veux.</small></div><span class="atl-tag">+3 RP</span></div>';
    var ec=enCours();
    if(ec.length){h+='<div class="atl-sec">Mes défis en cours</div>';
      ec.forEach(function(d){var i=etapeCourante(d),r=ecart(iso(),d.echeance),p=Math.round(100*nbOk(d)/d.etapes.length);
        h+='<div class="atl-card" onclick="ATL.ouvrir(\''+d.id+'\')"><div class="atl-ci">'+(d.type==='grand'?'🏔️':'🧩')+'</div><div class="atl-cb"><b>'+esc(d.t)+'</b>'+
          '<small>Étape '+nbOk(d)+'/'+d.etapes.length+' validée'+(nbOk(d)>1?'s':'')+(i>=0?' · prochaine : '+esc(d.etapes[i].t):'')+'</small>'+barre(p)+
          '<small class="'+(r<0?'ret':'')+'">'+(r<0?'Délai conseillé dépassé de '+(-r)+' j : continue, rien n\'est perdu.':r===0?'Dernier jour conseillé':r+' jour'+(r>1?'s':'')+' conseillé'+(r>1?'s':''))+'</small></div><span class="atl-tag">'+p+'%</span></div>';});}
    // propositions : toujours de nouveaux défis prêts (problèmes de la semaine, grand défi de 20 questions)
    h+='<div class="atl-sec">Choisir un défi · '+esc(libClasse())+'</div>';
    [['semaine',0],['semaine',1],['grand',0]].forEach(function(x){var g=proposer(x[0],x[1]),gr=x[0]==='grand';
      h+='<div class="atl-card" onclick="ATL.nouveauGen(\''+x[0]+'\','+x[1]+')"><div class="atl-ci">'+(gr?'🏔️':'🧩')+'</div><div class="atl-cb"><b>'+esc(g.t)+'</b><small>'+
        (gr?'Grand défi · jusqu\'à 30 jours · 20 questions + rapport<br>Programme : '+esc(g.chapitres.join(' · ')):'Problème de la semaine · '+g.jours+' jours · '+g.etapes.length+' étapes')+'</small></div><span class="atl-tag">'+(gr?'GRAND':'SEMAINE')+'</span></div>';});
    var fin=D.defis.filter(function(d){return d.statut==='termine';}).length;
    h+='<div class="atl-card" onclick="ATL.histo()"><div class="atl-ci">📚</div><div class="atl-cb"><b>Mes défis terminés</b><small>Relis tes réponses, les solutions et les explications de chaque défi réussi.</small></div><span class="atl-tag">'+fin+'</span></div>';
    h+='<div class="atl-sec">Mon atelier</div><div class="atl-card" onclick="ATL.versAtelier()"><div class="atl-ci">✍️</div><div class="atl-cb"><b>Atelier de calcul libre</b><small>Fais tes calculs ligne par ligne : chaque étape est vérifiée. '+D.carnets.length+' carnet(s).</small></div><span class="atl-tag">LIBRE</span></div>';
    h+='<div class="atl-card" onclick="ATL.versMur()"><div class="atl-ci">🧱</div><div class="atl-cb"><b>Mur des solutions</b><small>Les meilleures solutions retenues par l\'équipe. Lis, apprends, vote 👍.</small></div><span class="atl-tag">COMMUNAUTÉ</span></div>';
    var par=D.defis.filter(function(x){return x.soum;});
    if(par.length){h+='<div class="atl-sec">Mes solutions partagées</div><div class="atl-pars">';
      par.slice().sort(function(a,b){return b.maj-a.maj;}).forEach(function(x){var st=SOUM[x.soum.statut]||SOUM.soumis;h+='<div class="atl-par" onclick="ATL.ouvrir(\''+x.id+'\')"><span>'+st[0]+'</span><b>'+esc(x.t)+'</b><small>'+esc(st[1])+'</small></div>';});
      h+='</div>';}
    if(typeof RAP!=='undefined')h+='<div class="atl-card" onclick="RAP.ouvrir()"><div class="atl-ci">🔔</div><div class="atl-cb"><b>Notifications</b><small>'+esc(RAP.resume())+'</small></div><span class="atl-tag">'+(RAP.actif()?'ACTIF':'OPTION')+'</span></div>';
    var s=D.suivi,bd='',vus=0,tot=C.BADGES.length,gag=Object.keys(s.badges).length;
    C.BADGES.forEach(function(b){var o=s.badges[b[0]];if(!troOuv&&!o&&vus>=6)return;if(!o)vus++;var pg=o?null:progres(b[0]);
      bd+='<div class="atl-bd'+(o?' on':'')+'" onclick="ATL.badgeInfo(\''+b[0]+'\')"><i>'+(o?b[2]:'🔒')+'</i><span>'+esc(b[1])+'</span>'+(pg?'<small>'+pg[0]+'/'+pg[1]+'</small>':'')+'</div>';});
    h+='<div class="atl-sec">Trophées · '+gag+'/'+tot+'</div><div class="atl-bds">'+bd+'</div>';
    if(gag<tot||troOuv)h+='<div class="atl-more" onclick="ATL.trophees()">'+(troOuv?'▲ Réduire la liste':'▼ Voir les '+tot+' trophées')+'</div>';
    h+='<div class="atl-stats"><div><b>'+s.nflash+'</b><span>flashs réussis</span></div><div><b>'+s.netapes+'</b><span>étapes validées</span></div><div><b>'+s.nfin+'</b><span>défis terminés</span></div><div><b>'+s.nindices+'</b><span>indices utilisés</span></div></div>';
    $('atlCorps').innerHTML=h;$('atlCorps').scrollTop=0;majEntete('JOURNAL DE BORD');
  }
  // ---------------------------------------------------------------- défis terminés : liste consultable
  function finDe(d){for(var i=d.journal.length-1;i>=0;i--)if(d.journal[i].k==='fin')return d.journal[i].d;return d.debut||'';}
  function termines(){return D.defis.filter(function(d){return d.statut==='termine';}).sort(function(a,b){var x=finDe(a),y=finDe(b);return x===y?(b.maj||0)-(a.maj||0):(x<y?1:-1);});}
  function vueHisto(){
    var tous=termines(),l=tous.filter(function(d){return histoF==='tous'||(histoF==='flash'?d.type==='flash':histoF==='grand'?d.type==='grand':d.type==='semaine');}),h='<div class="atl-t">Mes défis terminés</div>';
    h+='<div class="atl-vide">Touche un défi pour <b>relire tes réponses</b>, les solutions et les explications. Tu y as '+tous.length+' défi'+(tous.length>1?'s':'')+' terminé'+(tous.length>1?'s':'')+'.</div><div class="atl-chips">';
    [['tous','Tous'],['flash','⏱️ Flash'],['semaine','🧩 Semaine'],['grand','🏔️ Grands']].forEach(function(f){h+='<span class="'+(histoF===f[0]?'on':'')+'" onclick="ATL.histoFiltre(\''+f[0]+'\')">'+f[1]+'</span>';});h+='</div>';
    if(!l.length)h+='<div class="atl-vide">Aucun défi terminé dans cette catégorie pour l\'instant. Termine-en un : il apparaîtra ici.</div>';
    l.slice(0,120).forEach(function(d){var iu=d.etapes.reduce(function(a,x){return a+(x.iu||0);},0);
      h+='<div class="atl-card" onclick="ATL.ouvrir(\''+d.id+'\')"><div class="atl-ci">'+(d.type==='flash'?'⏱️':d.type==='grand'?'🏔️':'🧩')+'</div><div class="atl-cb"><b>'+esc(d.t)+'</b><small>Terminé le '+dateFr(finDe(d))+' · '+nbOk(d)+'/'+d.etapes.length+' étape'+(d.etapes.length>1?'s':'')+(iu?' · '+iu+' indice'+(iu>1?'s':''):' · sans indice')+(d.cl?' · '+esc(d.cl):'')+'</small></div><span class="atl-tag atl-ok">✔</span></div>';});
    $('atlCorps').innerHTML=h;$('atlCorps').scrollTop=0;majEntete('DÉFIS TERMINÉS');
  }
  function attendu(rep){try{if(rep.type==='num')return M.nombre(rep.val);if(rep.type==='set')return rep.val.map(M.nombre).join(' et ');if(rep.type==='expr'||rep.type==='eq')return joli(rep.val);}catch(e){}return '';}
  function vueDefi(){
    var d=defiParId(defiId);if(!d){vue='hub';rendre();return;}
    var cu=etapeCourante(d),h='<div class="atl-t">'+esc(d.t)+'</div>';
    if(d.ctx)h+='<div class="atl-cons"><b>🎯 Énoncé</b><br>'+esc(d.ctx)+'</div>';
    var p=Math.round(100*nbOk(d)/d.etapes.length);
    if(d.type!=='flash'){var r=ecart(iso(),d.echeance);h+='<div class="atl-prog"><span>'+nbOk(d)+'/'+d.etapes.length+' étapes</span>'+barre(p,d.statut==='termine'?'ok':'')+'<span class="mut">'+(d.statut==='termine'?'Terminé ✔':(r>=0?r+' j conseillés restants':'Délai dépassé, continue'))+'</span></div>';}
    d.etapes.forEach(function(e,i){
      var etat=e.ok?'ok':(i===cu?'cour':'verr');
      h+='<div class="atl-st '+etat+'"><div class="atl-n">'+(e.ok?'✔':(i+1))+'</div><div class="atl-c"><div class="atl-sh"><b>'+esc(e.t)+'</b>'+(e.iu?'<span class="atl-tag">'+e.iu+' indice'+(e.iu>1?'s':'')+'</span>':'')+'</div>';
      if(etat!=='verr')h+='<div class="atl-sc">'+esc(e.c)+'</div>';
      if(e.ok){var at=e.rep&&e.rep.type!=='texte'?attendu(e.rep):'';
        h+=(e.ans?'<div class="atl-e">'+esc(joli(e.ans))+'</div>':'')+(at?'<div class="atl-att">Réponse attendue : <b>'+esc(at)+'</b></div>':'')+(e.expl?'<div class="atl-m">'+esc(e.expl)+'</div>':'');
        if(e.rapport)h+='<div class="atl-note">'+esc(d.statut==='termine'?e.rapport:e.rapport.slice(0,160)+(e.rapport.length>160?'…':''))+'</div>';}
      if(i===cu){for(var k=0;k<e.iu;k++)h+='<div class="atl-hint">💡 '+esc(e.ind[k])+'</div>';if(e.note)h+='<div class="atl-note">💬 '+esc(e.note)+'</div>';}
      h+='</div></div>';
    });
    if(d.statut==='termine'){
      var iu=d.etapes.reduce(function(a,x){return a+(x.iu||0);},0);
      h+='<div class="atl-fin">🎉 <b>Défi terminé !</b>'+(finDe(d)?' le '+dateFr(finDe(d)):'')+'<br>'+nbOk(d)+'/'+d.etapes.length+' étape'+(d.etapes.length>1?'s':'')+' · '+(iu?iu+' indice'+(iu>1?'s':''):'sans indice')+' · '+(d.err||0)+' essai'+((d.err||0)>1?'s':'')+' raté'+((d.err||0)>1?'s':'')+'<br><span class="mut">Relis tes réponses et les solutions ci-dessous.</span></div>';
      if(d.type==='flash')h+='<div class="atl-fin" style="margin-top:8px"><b>Veux-tu un autre flash ?</b><br><span class="mut">Tu peux dire non : tu pourras toujours en demander un depuis le journal.</span></div><button class="atl-big" onclick="ATL.suivantDe(\''+d.id+'\')">⏱️ OUI, UN AUTRE FLASH</button><button class="atl-big sec" onclick="ATL.retour()">NON, PAS MAINTENANT</button>';
      else h+='<button class="atl-big" onclick="ATL.suivantDe(\''+d.id+'\')">'+(d.type==='grand'?'🏔️ NOUVEAU GRAND DÉFI':'🧩 NOUVEAU PROBLÈME')+'</button>';}
    if(d.statut==='termine'&&d.type!=='flash'){
      var so=d.soum,st=so?(SOUM[so.statut]||SOUM.soumis):null,peut=!so||so.statut==='brouillon'||so.statut==='refuse';
      h+='<div class="atl-part"><b>🤝 Partage ta solution</b>'+
        (st?'<div class="atl-chip '+so.statut+'">'+st[0]+' '+esc(st[1])+'</div>':'<small>Explique ta démarche avec tes mots : si elle est retenue, elle apparaît sur le mur des solutions et te rapporte +45 RP.</small>')+
        (so&&so.note?'<small class="'+(so.statut==='refuse'?'ret':'')+'">'+esc(so.note)+'</small>':'')+
        (peut?'<button class="atl-big" onclick="ATL.partager()">'+(so&&so.statut==='refuse'?'✎ Corriger et renvoyer':'📤 Partager ma solution')+'</button>':'')+'</div>';}
    if(d.journal.length){h+='<div class="atl-sec">Journal du défi</div>';d.journal.slice(-12).reverse().forEach(function(j){h+='<div class="atl-jr"><span>'+j.d.slice(5).split('-').reverse().join('/')+'</span>'+esc(j.m)+'</div>';});}
    if(d.statut==='termine'&&d.type!=='flash')h+='<button class="atl-big sec" onclick="ATL.retour()">↩ '+(vuePrec==='histo'?'RETOUR À MES DÉFIS TERMINÉS':'RETOUR AU JOURNAL')+'</button>';
    $('atlCorps').innerHTML=h;
    var cs=document.querySelector('#atlCorps .atl-st.cour');if(cs)cs.scrollIntoView({block:'center'});
    else if(d.statut==='termine')$('atlCorps').scrollTop=0;
    majEntete(d.type==='flash'?'DÉFI FLASH':d.type==='grand'?'GRAND DÉFI':'PROBLÈME');
  }
  function vueAtelier(){
    var h='<div class="atl-t">Atelier de calcul libre</div><div class="atl-vide">Ici tu fais <b>tes propres calculs</b>, ligne par ligne. Le moteur vérifie chaque étape, sans internet.</div>'+
      '<button class="atl-big" onclick="ATL.nouveau()">✍️ Nouveau carnet libre</button><div class="atl-sec">Exercices guidés</div>';
    MODELES.forEach(function(m,i){h+='<div class="atl-mod" onclick="ATL.modele('+i+')"><b>'+esc(m[0])+'</b><span>'+esc(m[1])+'</span></div>';});
    if(D.carnets.length){h+='<div class="atl-sec">Mes carnets</div>';D.carnets.forEach(function(c){h+='<div class="atl-mod" onclick="ATL.ouvrirCarnet(\''+c.id+'\')"><b>'+esc(c.titre)+'</b><span>'+c.lignes.length+' ligne(s) · '+new Date(c.maj).toLocaleDateString('fr-FR')+' <i onclick="event.stopPropagation();ATL.supprCarnet(\''+c.id+'\')">🗑</i></span></div>';});}
    $('atlCorps').innerHTML=h;majEntete('ATELIER LIBRE');
  }
  function joli(e){try{return M.aff(M.parse(e));}catch(er){return e;}}
  function carnet(){for(var i=0;i<D.carnets.length;i++)if(D.carnets[i].id===D.cur)return D.carnets[i];return null;}
  function vueCarnet(){
    var c=carnet();if(!c){vue='atelier';rendre();return;}
    var h='<div class="atl-t">'+esc(c.titre)+'</div>';
    if(c.consigne)h+='<div class="atl-cons"><b>🎯 Consigne</b><br>'+esc(c.consigne)+'</div>';
    if(!c.lignes.length)h+='<div class="atl-vide">Écris ta <b>première ligne</b> avec le clavier puis appuie sur <b>＋ Ligne</b>. À chaque nouvelle ligne, je vérifie qu\'elle est bien égale à la précédente.</div>';
    c.lignes.forEach(function(l,i){
      var cl=l.v==='ok'?'ok':l.v==='ko'?'ko':(l.v==='conseq'||l.v==='indet')?'cq':'';
      h+='<div class="atl-l '+cl+'"><div class="atl-n">'+(i+1)+'</div><div class="atl-c"><div class="atl-e">'+esc(joli(l.e))+'</div>'+(l.n?'<div class="atl-note">💬 '+esc(l.n)+'</div>':'')+(l.m?'<div class="atl-m">'+esc(l.m)+'</div>':'')+
        '</div><div class="atl-a"><span onclick="ATL.editer('+i+')">✎</span><span onclick="ATL.suppr('+i+')">✕</span></div></div>';});
    $('atlCorps').innerHTML=h;$('atlCorps').scrollTop=$('atlCorps').scrollHeight;majEntete('CARNET');
  }
  function msg(t,cl,extra){var b=$('atlMsg');b.className='atl-msg '+(cl||'');b.innerHTML=t+(extra||'');b.style.display=t?'block':'none';}
  function majDock(){
    var dk=$('atlDock'),isD=vue==='defi',isC=vue==='carnet',d=isD?defiParId(defiId):null,texte=false,fini=false;
    if(d){var i=etapeCourante(d);fini=i<0;texte=!fini&&d.etapes[i].rep.type==='texte';}
    dk.style.display=(isC||(isD&&!fini))?'block':'none';
    if(!(isC||isD))return;
    $('atlIn').placeholder=texte?'Étape rédigée : ouvre « Rapport »':isD?'Ta réponse…':'Ta ligne de calcul…';
    $('atlAdd').textContent=texte?'✍ Rapport':isD?'✔ Valider':'＋ Ligne';
    $('atlTools').innerHTML=isD?
      '<div onclick="ATL.indice()">💡 Indice</div><div onclick="ATL.outil(\'calc\')">= Calculer</div><div onclick="ATL.outil(\'res\')">x=? Résoudre</div><div onclick="ATL.note(true)">💬 Note</div><div id="atlKbT" onclick="ATL.kbd()">'+(clavier?'⌨ Masquer':'⌨ Clavier')+'</div>':
      '<div onclick="ATL.outil(\'calc\')">= Calculer</div><div onclick="ATL.outil(\'der\')">d/dx Dériver</div><div onclick="ATL.outil(\'res\')">x=? Résoudre</div><div onclick="ATL.note(true)">💬 Note</div><div id="atlKbT" onclick="ATL.kbd()">'+(clavier?'⌨ Masquer':'⌨ Clavier')+'</div>';
    dk.classList.toggle('sans',!clavier||texte);
  }
  // ======================================================================= défi : valider, indices, rapport
  function valider(){
    var d=defiParId(defiId);if(!d||d.statut==='termine')return;
    var i=etapeCourante(d),e=d.etapes[i];
    if(e.rep.type==='texte'){note(true,'rapport');return;}
    var txt=$('atlIn').value.trim(),r=C.verifier(e.rep,txt);
    if(!r.ok){d.err=(d.err||0)+1;e.er=(e.er||0)+1;msg('✖ '+r.m,'ko');journal(d,'essai','Essai raté à « '+e.t+' »');sauver();return;}
    etapeOk(d,e,txt);
  }
  function etapeOk(d,e,txt,rapport){
    e.ok=true;e.ans=txt||'';e.date=iso();if(rapport)e.rapport=rapport;
    var rp,xp,flash=d.type==='flash',S=D.suivi;
    if(e.ch)S.chap[e.ch]=(S.chap[e.ch]||0)+1;
    if(!e.iu)S.nsansind++;if((e.er||0)>=3)S.persev=1;
    if(flash){rp=3;xp=5;S.nflash++;activite('f');if(!d.err)S.nparfait++;}
    else{rp=Math.max(1,(d.type==='grand'?6:4)-Math.min(e.iu,3));xp=8;S.netapes++;activite('e');}
    recompense(rp,xp);journal(d,'etape','Étape validée : '+e.t+(e.iu?' ('+e.iu+' indice'+(e.iu>1?'s':'')+')':''));
    var out=['✔ Étape validée ! +'+rp+' RP'],fini=false;
    if(nbOk(d)===d.etapes.length){
      fini=true;d.statut='termine';S.nfin++;S.niv[d.niv||D.niveau]=1;if(d.etapes.length>=20)S.marathon=1;journal(d,'fin','Défi terminé');
      var tot=d.etapes.reduce(function(a,x){return a+x.iu;},0);
      if(!flash){var bonus=d.type==='grand'?25:10;recompense(bonus,15);out.push('🎉 Défi terminé ! Bonus +'+bonus+' RP');
        var b=badge(d.type==='grand'?'grand':'semaine');if(b)out.push(b);if(tot===0){b=badge('sansindice');if(b)out.push(b);}}
      else out.push('🎉 Flash réussi ! Tu peux en demander un autre.');
    }
    verifBadges().forEach(function(x){out.push(x);});
    $('atlIn').value='';sauver();envoyerGain();
    rendre();
    if(fini)toast(out.join('<br>'));else msg(out.join('<br>'),'ok');
    if(!fini&&out.length>1)toast(out.slice(1).join('<br>'));
  }
  function indice(){
    var d=defiParId(defiId);if(!d)return;var i=etapeCourante(d);if(i<0)return;var e=d.etapes[i];
    if(e.iu>=e.ind.length){msg('Tu as déjà utilisé tous les indices de cette étape. Utilise l\'Atelier pour poser les calculs, tu y es presque.','cq');return;}
    e.iu++;D.suivi.nindices++;journal(d,'indice','Indice utilisé à « '+e.t+' »');sauver();rendre();
    msg('💡 Indice '+e.iu+'/'+e.ind.length+' : '+esc(e.ind[e.iu-1])+'<br><span class="mut">Chaque indice réduit un peu la récompense de l\'étape.</span>','cq');
  }
  // feuille : note libre ou rapport rédigé
  function note(o,mode){
    sheet=mode||'note';
    $('atlNote').classList.toggle('on',o);
    if(!o)return;
    var d=vue==='defi'?defiParId(defiId):null;
    $('atlNoteH').textContent=sheet==='partage'?'PARTAGER MA SOLUTION':sheet==='rapport'?'MON RAPPORT':'POURQUOI ?';
    $('atlNoteT').placeholder=(sheet==='rapport'||sheet==='partage')?'Hypothèses, calculs, justification (car, donc…) et conclusion. Écris avec tes mots, sans lien ni numéro de téléphone.':'J\'explique avec mes mots (ex. : j\'applique l\'identité remarquable…)';
    $('atlNoteB').textContent=sheet==='partage'?'ANALYSER ET ENVOYER':sheet==='rapport'?'ANALYSER MON RAPPORT':'ENREGISTRER LA NOTE';
    $('atlNoteR').innerHTML='';
    var v='';
    if(sheet==='partage'&&d){v=(d.soum&&d.soum.texte)||'';if(!v){d.etapes.forEach(function(e){if(e.rapport)v=e.rapport;});}}
    else if(sheet==='rapport'&&d){var i=etapeCourante(d);v=(d.brouillon&&d.brouillon[i])||'';}
    else if(d){var j=etapeCourante(d);v=j>=0?(d.etapes[j].note||''):'';}
    else{var c=carnet();var l=c&&c.lignes[c.lignes.length-1];v=l?l.n||'':'';}
    $('atlNoteT').value=v;
  }
  function noteOk(){
    var t=$('atlNoteT').value.trim(),d=vue==='defi'?defiParId(defiId):null;
    if(sheet==='partage'&&d){
      if(t.length<120){$('atlNoteR').innerHTML='⚠ Ton explication est un peu courte : développe-la (au moins 120 caractères).';d.soum=d.soum||{statut:'brouillon'};d.soum.texte=t;if(d.soum.statut!=='attente')d.soum.statut='brouillon';sauver();return;}
      var ap=C.analyserLogique(t);
      if(ap.score<4){var hp='<b>Analyse : '+ap.score+'/'+ap.total+'</b><br>';ap.manque.forEach(function(x){hp+='✖ <b>'+esc(x[0])+'</b> : '+esc(x[1])+'<br>';});
        $('atlNoteR').innerHTML=hp+'<span class="mut">Il faut au moins 4/6 pour partager. Ton brouillon est gardé.</span>';d.soum={statut:'brouillon',texte:t,note:''};sauver();return;}
      $('atlNote').classList.remove('on');envoyer(d,t);return;
    }
    if(sheet==='rapport'&&d){
      var i=etapeCourante(d);if(!d.brouillon)d.brouillon={};d.brouillon[i]=t;           // le brouillon est gardé même si on quitte
      var a=C.analyserLogique(t),h='<b>Analyse de ta démarche : '+a.score+'/'+a.total+'</b><br>';
      a.ok.forEach(function(x){h+='✔ '+esc(x)+'<br>';});a.manque.forEach(function(x){h+='✖ <b>'+esc(x[0])+'</b> : '+esc(x[1])+'<br>';});
      if(a.court)h+='⚠ Ton rapport est un peu court : développe tes explications.<br>';
      if(a.score>=4&&!a.court){
        D.suivi.nexpl++;recompense(5,5);var out=[];if(a.score>=5){D.suivi.nlog5++;if(a.score>=6)D.suivi.nlog6++;var b=badge('logique');if(b)out.push(b);}
        $('atlNote').classList.remove('on');etapeOk(d,d.etapes[i],'',t);if(out.length)msg($('atlMsg').innerHTML+'<br>'+out.join('<br>'),'ok');
        return;
      }
      h+='<span class="mut">Il faut au moins 4/6 et un rapport assez complet pour valider. Complète puis réanalyse : ton brouillon est gardé.</span>';
      $('atlNoteR').innerHTML=h;sauver();return;
    }
    if(d){var j=etapeCourante(d);if(j>=0)d.etapes[j].note=t;journal(d,'note','Note ajoutée');}
    else{var c=carnet();if(c&&c.lignes.length)c.lignes[c.lignes.length-1].n=t;}
    sauver();$('atlNote').classList.remove('on');rendre();
  }
  // ======================================================================= partage, mur des solutions
  function toast(t){var b=$('atlToast');if(!b)return;b.innerHTML=t;b.classList.add('on');clearTimeout(toast.h);toast.h=setTimeout(function(){b.classList.remove('on');},4200);}
  function partager(){
    var d=defiParId(defiId);if(!d||d.statut!=='termine')return;
    if(!net.compte){toast('Connecte-toi à ton compte (menu Compte) pour partager ta solution.');return;}
    note(true,'partage');
  }
  function envoyer(d,txt){
    var cid='s'+Date.now().toString(36)+Math.random().toString(36).slice(2,6);
    d.soum={cid:cid,statut:'attente',texte:txt,note:'',maj:Date.now()};journal(d,'partage','Solution envoyée à la communauté');
    sauver();rendre();
    try{LK.ev({a:'atl',k:'soum',d:JSON.stringify({cid:cid,src:d.src,titre:d.t,niveau:d.niv,texte:txt,etapes:d.etapes.map(function(e){return {t:e.t,ans:e.ans||'',iu:e.iu};})})});}catch(e){}
  }
  function parCid(cid){for(var i=0;i<D.defis.length;i++)if(D.defis[i].soum&&D.defis[i].soum.cid===cid)return D.defis[i];return null;}
  function soumRes(cid,r){
    var d=parCid(cid);if(!d)return;
    if(r.ok&&r.attente){d.soum.statut='attente';toast('⏳ Pas de connexion : ta solution sera envoyée automatiquement dès que tu seras en ligne.');}
    else if(r.ok){d.soum.statut=r.statut||'soumis';d.soum.sid=r.id;d.soum.note='';journal(d,'partage','Solution reçue par le serveur');D.suivi.npart++;var b=badge('partage'),bb=verifBadges();toast('📤 Solution envoyée ! L\'équipe va la relire.'+(b?'<br>'+b:'')+(bb.length?'<br>'+bb.join('<br>'):''));envoyerGain();}
    else{d.soum.statut='brouillon';d.soum.note=r.m||'Envoi impossible.';toast('✖ '+esc(d.soum.note));}
    sauver();if(vue==='defi'||vue==='hub')rendre();
  }
  function soumSync(liste){
    var chg=false;
    liste.forEach(function(it){
      var d=parCid(it.cid);
      if(!d){if(it.a_reclamer){try{LK.ev({a:'atl',k:'reclamer',id:it.id});}catch(e){}}return;}   /* solution envoyée depuis un autre appareil / données effacées : la récompense est quand même due */
      var so=d.soum,av=so.statut;
      so.sid=it.id;so.votes=it.votes||0;so.note=it.note||'';
      if(it.statut!==av&&!(av==='attente'&&it.statut==='soumis')){
        so.statut=it.statut;chg=true;
        if(it.statut==='verifie'){journal(d,'partage','Solution vérifiée par l\'équipe');toast('✅ Ta solution « '+esc(d.t)+' » a été vérifiée !');}
        else if(it.statut==='retenu'){journal(d,'partage','Solution retenue sur le mur');var b=badge('retenu');toast('⭐ Ta solution « '+esc(d.t)+' » est sur le mur !'+(b?'<br>'+b:''));}
        else if(it.statut==='refuse'){journal(d,'partage','Solution refusée');toast('Ta solution « '+esc(d.t)+' » n\'a pas été retenue : lis le motif.');}
      }else if(av==='attente'){so.statut='soumis';chg=true;}
      if(it.a_reclamer){try{LK.ev({a:'atl',k:'reclamer',id:it.id});}catch(e){}}
    });
    if(chg){sauver();envoyerGain();if(vue==='defi'||vue==='hub')rendre();}
  }
  function reclamRes(id,rp){if(rp>0){toast('🎉 +'+rp+' RP pour ta solution validée !');try{LK.ev({a:'son',k:'recompense'});}catch(e){}}}
  function versMur(){mur.niveau=mur.niveau||D.niveau;mur.l=null;mur.m='';mur.ouvert=null;mur.charge=true;vue='mur';msg('','');D.suivi.mur=1;var bm=verifBadges();if(bm.length){toast(bm.join('<br>'));envoyerGain();}sauver();rendre();
    try{LK.ev({a:'atl',k:'mur',niveau:mur.niveau});}catch(e){}}
  function vueMur(){
    var h='<div class="atl-t">Mur des solutions</div><div class="atl-vide">Les solutions <b>retenues</b> par l\'équipe. Lis comment d\'autres ont raisonné, et vote 👍 pour celles qui t\'ont aidé.</div><div class="atl-chips">';
    ['college','lycee','univ'].forEach(function(n){h+='<span class="'+(mur.niveau===n?'on':'')+'" onclick="ATL.murNiveau(\''+n+'\')">'+C.NIV[n]+'</span>';});h+='</div>';
    if(mur.hors)h+='<div class="atl-vide">📴 Hors ligne : solutions enregistrées le '+esc(mur.hors)+'. Elles se mettent à jour dès que tu te reconnectes.</div>';
    if(mur.charge)h+='<div class="atl-vide">Chargement…</div>';
    else if(mur.m)h+='<div class="atl-vide">'+esc(mur.m)+'</div>';
    else if(!mur.l||!mur.l.length)h+='<div class="atl-vide">Aucune solution retenue pour ce niveau pour l\'instant. Termine un problème et partage la tienne : elle sera peut-être la première !</div>';
    else mur.l.forEach(function(s){var ou=mur.ouvert===s.id,tx=ou?s.texte:(s.texte.length>200?s.texte.slice(0,200)+'…':s.texte);
      h+='<div class="atl-sol"><div class="atl-sh"><b>'+esc(s.titre)+'</b><span class="atl-tag">'+C.NIV[s.niveau]+'</span></div><small class="mut">par '+esc(s.auteur)+(s.mien?' (toi)':'')+'</small>'+
        '<div class="atl-solt" onclick="ATL.murOuvrir('+s.id+')">'+esc(tx).replace(/\n/g,'<br>')+(s.texte.length>200?'<span class="atl-plus">'+(ou?' ▲ réduire':' ▼ tout lire')+'</span>':'')+'</div>'+
        '<div class="atl-vote'+(s.moi?' on':'')+'" onclick="ATL.voter('+s.id+')">👍 '+s.votes+(s.mien?'':(s.moi?' · tu as voté':' · utile ?'))+'</div></div>';});
    $('atlCorps').innerHTML=h;majEntete('MUR DES SOLUTIONS');
  }
  function murRes(r){mur.charge=false;mur.hors=r.ok&&r.hors?(r.t||'enregistré'):'';if(r.ok){mur.l=r.l;mur.m='';}else{mur.l=null;mur.m=r.m||'Impossible de charger le mur.';}if(vue==='mur')rendre();}
  function voteRes(id,r){if(!r.ok){toast('✖ '+esc(r.m||'Vote impossible.'));return;}(mur.l||[]).forEach(function(s){if(s.id===id){s.votes=r.votes;s.moi=r.moi;}});if(vue==='mur')rendre();}
  // ======================================================================= atelier libre (carnet)
  function nouveau(titre,consigne,premiere){
    var c={id:'c'+Date.now(),titre:titre||'Mon carnet',consigne:consigne||'',lignes:[],maj:Date.now()};
    D.carnets.unshift(c);D.cur=c.id;vue='carnet';D.suivi.carnet=1;var bc=verifBadges();if(premiere)$('atlIn').value=premiere;sauver();rendre();msg('','');if(bc.length){toast(bc.join('<br>'));envoyerGain();}
  }
  function verdict(prev,cur){var r=M.comparer(prev,cur);return {v:r.ok===true?'ok':r.ok==='conseq'?'conseq':r.ok===false?'ko':'indet',m:r.msg};}
  function recalc(c){for(var i=0;i<c.lignes.length;i++){var l=c.lignes[i];if(i===0){l.v='';l.m='';continue;}try{var r=verdict(c.lignes[i-1].e,l.e);l.v=r.v;l.m=r.m;}catch(er){l.v='indet';l.m=er.message;}}}
  function subst(a,env){if(a.t==='v'&&env[a.n]!==undefined)return {t:'c',v:env[a.n]};var o={};for(var k in a)o[k]=a[k];if(a.l)o.l=subst(a.l,env);if(a.r)o.r=subst(a.r,env);if(a.x)o.x=subst(a.x,env);if(a.a)o.a=a.a.map(function(x){return x&&subst(x,env);});return o;}
  function substitution(c,l){
    try{var a=M.parse(c.lignes[0].e),b=M.parse(l.e);if(a.t!=='eq'||b.t!=='eq'||b.l.t!=='v'||M.vars(b.r).length)return '';
      var v=b.l.n,val=M.calculer(M.aff(b.r)).v,env={};env[v]=val;
      var gl=M.calculer(M.aff(subst(a.l,env))).v,dr=M.calculer(M.aff(subst(a.r,env))).v;
      if(Math.abs(gl-dr)<1e-7*Math.max(1,Math.abs(gl)))return ' 🎉 Vérification : avec '+v+' = '+M.nombre(val)+', les deux côtés valent '+M.nombre(gl)+'.';
      return ' ⚠ Vérification : avec '+v+' = '+M.nombre(val)+', le côté gauche vaut '+M.nombre(gl)+' et le droit '+M.nombre(dr)+'.';
    }catch(er){return '';}
  }
  function ajouter(){
    if(vue==='defi'){valider();return;}
    var c=carnet();if(!c){nouveau('Mon carnet');c=carnet();}
    var e=$('atlIn').value.trim();if(!e){msg('Écris d\'abord une ligne avec le clavier.','ko');return;}
    try{M.parse(e);}catch(er){msg('⚠ '+er.message,'ko');return;}
    var l={e:e,n:'',v:'',m:''};
    if(c.lignes.length){try{var r=verdict(c.lignes[c.lignes.length-1].e,e);l.v=r.v;l.m=r.m;}catch(er2){msg('⚠ '+er2.message,'ko');return;}}
    c.lignes.push(l);var bonus=substitution(c,l);$('atlIn').value='';
    if(l.v==='ok'){activite('l');D.suivi.nlignes++;msg('Bravo ! Ligne '+c.lignes.length+' validée. ✔'+bonus,'ok');var bb=verifBadges();if(bb.length)msg($('atlMsg').innerHTML+'<br>'+bb.join('<br>'),'ok');envoyerGain();}
    else if(l.v==='ko')msg('Hum… '+l.m,'ko');else if(l.v==='conseq'||l.v==='indet')msg(l.m,'cq');else msg('Première ligne enregistrée. Continue avec la suivante !','ok');
    sauver();rendre();
  }
  function suppr(i){var c=carnet();if(!c)return;c.lignes.splice(i,1);recalc(c);sauver();msg('','');rendre();}
  function editer(i){var c=carnet();if(!c)return;$('atlIn').value=c.lignes[i].e;c.lignes.splice(i,1);recalc(c);sauver();rendre();$('atlIn').focus();}
  function outil(k){
    var e=$('atlIn').value.trim();
    if(!e&&vue==='carnet'){var c=carnet();if(c&&c.lignes.length)e=c.lignes[c.lignes.length-1].e;}
    if(!e){msg('Écris d\'abord une expression dans le champ.','ko');return;}
    try{
      if(k==='calc'){var r=M.calculer(e);msg('<b>Résultat :</b> '+esc(r.txt),'ok');}
      else if(k==='der'){var vs=M.vars(M.parse(e)),v=vs.indexOf('x')>=0?'x':(vs[0]||'x');msg('<b>Dérivée par rapport à '+v+' :</b><br>'+esc(M.deriver(e,v)),'ok');}
      else if(k==='res'){var s=M.resoudre(e);msg('<b>Solutions :</b><br>'+esc(s.txt),'ok');}
    }catch(er){msg('⚠ '+er.message,'ko');}
  }
  // ======================================================================= clavier
  function ins(txt,back){var i=$('atlIn'),s=i.selectionStart==null?i.value.length:i.selectionStart,f=i.selectionEnd==null?s:i.selectionEnd;
    i.value=i.value.slice(0,s)+txt+i.value.slice(f);var p=s+txt.length-(back||0);i.focus();try{i.setSelectionRange(p,p);}catch(e){}}
  function touche(a,b){var k=K[a][b];ins(k[1],k[2]);}
  function bouger(d){var i=$('atlIn'),p=Math.max(0,Math.min(i.value.length,(i.selectionStart||0)+d));i.focus();try{i.setSelectionRange(p,p);}catch(e){}}
  function effacer(){var i=$('atlIn'),s=i.selectionStart||0,f=i.selectionEnd||0;if(s===f&&s>0){i.value=i.value.slice(0,s-1)+i.value.slice(f);s--;}else i.value=i.value.slice(0,s)+i.value.slice(f);i.focus();try{i.setSelectionRange(s,s);}catch(e){}}
  function kbd(){
    var h='<div class="atl-tabs">';ONGLETS.forEach(function(t,i){h+='<span class="'+(i===tab?'on':'')+'" onclick="ATL.onglet('+i+')">'+t+'</span>';});
    h+='</div><div class="atl-keys c6">';
    K[tab].forEach(function(k,j){h+='<div class="atl-k'+(/^[0-9]$/.test(k[0])?' num':'')+'" onclick="ATL.touche('+tab+','+j+')">'+esc(k[0])+'</div>';});
    h+='</div><div class="atl-keys c4"><div class="atl-k" onclick="ATL.bouger(-1)">◀</div><div class="atl-k" onclick="ATL.bouger(1)">▶</div><div class="atl-k" onclick="ATL.effacer()">⌫</div><div class="atl-k ko" onclick="ATL.vider()">C</div></div>';
    $('atlKbd').innerHTML=h;
  }
  function init(){kbd();var i=$('atlIn');if(i)i.addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();ajouter();}});}
  document.addEventListener('DOMContentLoaded',init);
  function ouvrir(id){vuePrec=(vue==='histo')?'histo':'hub';aller('defi',id);}
  function aller(v,id){vue=v;if(id)defiId=id;msg('','');$('atlIn').value='';rendre();}
  return {
    rafraichir:function(){if(vue==='hub'&&$('atlCorps'))hub();},
    charger:function(d,cible,reseau,profil){if(reseau)net=reseau;PROFIL={cl:GEN.classeNorm(profil&&profil.classe)};try{D=(d&&d.v===2)?d:migrer(d);}catch(e){D=etatVide();}
      completer();
      if(PROFIL.cl&&D.classeMem!==PROFIL.cl){D.classeMem=PROFIL.cl;D.niveau=GEN.niveauDe(PROFIL.cl);}      // la classe du profil choisit le niveau affiché
      tab=0;kbd();gainEnCours={rp:0,xp:0};
      if(cible==='atelier')vue='atelier';else vue='hub';
      msg('','');rendre();},
    afficher:function(){if(!$('atlKbd').innerHTML)kbd();},
    fermer:function(){sauver();LK.fermer();},
    retour:function(){if(vue==='hub')ATL.fermer();else if(vue==='carnet')aller('atelier');else if(vue==='defi'&&vuePrec==='histo')aller('histo');else aller('hub');},
    niveau:function(n){D.niveau=n;sauver();rendre();},
    ouvrir:ouvrir,demarrer:demarrer,nouveauGen:nouveauGen,nouveauFlash:nouveauFlash,suivantDe:suivantDe,versAtelier:function(){aller('atelier');},
    synchro:synchro,nuage:function(o){NUAGE=o||{etat:''};if(vue==='hub')rendre();},histo:function(){aller('histo');},histoFiltre:function(f){histoF=f;rendre();},trophees:function(){troOuv=!troOuv;rendre();},
    badgeInfo:function(id){var b=C.BADGES.filter(function(x){return x[0]===id;})[0];if(!b)return;var o=D.suivi.badges[id],pg=o?null:progres(id);
      toast(b[2]+' <b>'+esc(b[1])+'</b><br>'+esc(b[3])+(o?'<br>✔ Obtenu le '+dateFr(o):(pg?'<br>Progression : '+pg[0]+'/'+pg[1]:'')));},
    nouveau:nouveau,modele:function(i){var m=MODELES[i];nouveau(m[0],m[2],m[3]);},
    ouvrirCarnet:function(id){D.cur=id;aller('carnet');},
    supprCarnet:function(id){D.carnets=D.carnets.filter(function(c){return c.id!==id;});if(D.cur===id)D.cur=null;sauver();rendre();},
    ajouter:ajouter,suppr:suppr,editer:editer,outil:outil,indice:indice,
    touche:touche,bouger:bouger,effacer:effacer,vider:function(){$('atlIn').value='';msg('','');},onglet:function(n){tab=n;kbd();},
    kbd:function(){clavier=!clavier;majDock();},
    aide:function(o){$('atlAide').classList.toggle('on',o);},
    partager:partager,versMur:versMur,murNiveau:function(n){mur.niveau=n;mur.l=null;mur.m='';mur.charge=true;rendre();try{LK.ev({a:'atl',k:'mur',niveau:n});}catch(e){}},
    murOuvrir:function(id){mur.ouvert=mur.ouvert===id?null:id;rendre();},voter:function(id){try{LK.ev({a:'atl',k:'vote',id:id});}catch(e){}},
    soumRes:soumRes,soumSync:soumSync,reclamRes:reclamRes,murRes:murRes,voteRes:voteRes,
    note:note,noteOk:noteOk,fermerNote:function(){$('atlNote').classList.remove('on');},
    _t:{D:function(){return D;},net:function(n){net=n;},envoyer:envoyer,serie:serie,flash:flashDuJour,nouveauFlash:nouveauFlash,fusion:fusion,etapeOk:etapeOk,resume:resume,demarrer:demarrer,verifBadges:verifBadges,proposer:proposer,defi:function(){return defiParId(defiId);},vue:function(){return vue;}}
  };
  function migrer(d){var n=etatVide();if(d&&d.carnets){n.carnets=d.carnets;n.cur=d.cur||null;n.xpj=d.xpj||n.xpj;}return n;}
})();
"""

from defis_generateur import JS_GEN          # générateur illimité de défis (par classe et par chapitre du programme)
JS = JS_MOTEUR + JS_GEN + JS_ATL
