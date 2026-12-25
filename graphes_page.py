# -*- coding: utf-8 -*-
"""
graphes_page.py — Traceur de graphes (page HTML/JS de la surcouche de Locky, mode « gra »), 100 % hors ligne.

 * GRC : cœur du traceur. Détecte le type de saisie (y = f(x), équation implicite, polaire, paramétrique, inégalité), trace
        sur un canvas 2D, et calcule les points remarquables (racines, extremums, intersections) par méthodes numériques.
        Les formules sont COMPILÉES en fonctions JavaScript (MOTEUR.compiler) : ~30 ns par évaluation, sans code natif à compiler.
 * GRA : écran (glisser, pincer, double tape, trace, curseurs de paramètres, tableau de valeurs, clavier mathématique).
Dépend de MOTEUR (atelier_page.py) : ce module doit être placé APRÈS atelier_page dans l'assemblage de locky_page.py.
"""

CSS = r"""
#gra{display:none;position:absolute;inset:0}
body.m-gra #gra{display:block}
#graZone{flex:1;min-height:0;position:relative;overflow:hidden;background:#07060f;touch-action:none}
#graCv{display:block;touch-action:none}
#graInfo{display:none;position:absolute;left:8px;top:8px;max-width:62%;padding:6px 9px;font:12px/1.45 ui-monospace,monospace;color:#fff;border:1px solid rgba(0,240,255,.55);border-radius:6px;background:rgba(10,8,24,.88);pointer-events:none;-webkit-user-select:none;user-select:none}
#graBtns{position:absolute;right:8px;top:8px;display:flex;flex-direction:column;gap:6px}
#graBtns div{width:38px;height:38px;display:grid;place-items:center;font:700 20px ui-monospace,monospace;color:var(--cy);border:1px solid rgba(0,240,255,.55);border-radius:8px;background:rgba(10,8,24,.88);touch-action:manipulation}
#graBtns div:active{background:rgba(0,240,255,.3)}
#graDock{flex:none;max-height:62%;overflow-y:auto;border-top:1px solid rgba(255,176,0,.45);background:linear-gradient(180deg,#0c0818,#07060f);padding:6px 8px 8px}
#graMsg{display:none;margin-bottom:5px;padding:6px 9px;font-size:12px;line-height:1.4;color:#ffc0cb;border:1px solid var(--ro);border-radius:5px;background:rgba(255,59,92,.1)}
#graList{max-height:104px;overflow-y:auto;margin-bottom:5px}
.gra-r{display:flex;align-items:center;gap:8px;padding:5px 6px;margin-bottom:4px;border:1px solid #3a2f63;border-radius:6px;background:#120f24}
.gra-r.sel{border-color:var(--cy);background:rgba(0,240,255,.08)}.gra-r.off{opacity:.45}
.gra-r i{flex:none;width:20px;height:20px;border-radius:50%;box-shadow:0 0 8px currentColor;touch-action:manipulation}
.gra-r span{flex:1;min-width:0;font:13px ui-monospace,monospace;color:#fff;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;touch-action:manipulation}
.gra-r span em{font-style:normal;font-size:11px;color:var(--ro)}
.gra-r b{flex:none;width:28px;height:26px;display:grid;place-items:center;font-size:13px;color:var(--mut);border:1px solid #3a2f63;border-radius:4px;touch-action:manipulation}
.gra-ex{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:5px;font-size:11px;color:var(--mut);align-items:center}
.gra-ex span{padding:5px 8px;font:11px ui-monospace,monospace;color:var(--cy);border:1px solid rgba(0,240,255,.45);border-radius:12px;touch-action:manipulation}
#graSliders{display:none;margin-bottom:5px}
.gra-sl{display:flex;align-items:center;gap:8px;padding:2px 4px}
.gra-sl b{flex:none;width:18px;font:700 14px ui-monospace,monospace;color:var(--or)}.gra-sl input{flex:1;min-width:0;accent-color:#ffb000}.gra-sl span{flex:none;width:46px;text-align:right;font:12px ui-monospace,monospace;color:#fff}
#graIn{flex:1;min-width:0;padding:10px;font:700 16px ui-monospace,Menlo,Consolas,monospace;color:#fff;background:#0b0818;border:1px solid var(--cy);border-radius:6px;outline:none;-webkit-user-select:text;user-select:text}
#graTools div.on{color:#06130b;background:var(--or);border-color:var(--or)}
#graKbd{display:none}
.gra-tab{display:grid;grid-template-columns:1fr 1fr;gap:3px;margin:6px 0;font:13px ui-monospace,monospace;color:#fff}
.gra-tab span{padding:5px 8px;border:1px solid #3a2f63;border-radius:4px;background:#120f24;text-align:center}
.gra-tab span:nth-child(-n+2){color:var(--or);font-weight:700}
#graFeuille,#graAide{position:absolute;left:0;right:0;bottom:0;z-index:10;max-height:80%;overflow-y:auto;padding:14px;border-top:2px solid var(--cy);background:linear-gradient(180deg,#130a24,#07060f);transform:translateY(105%);transition:transform .28s;box-shadow:0 -10px 40px rgba(0,0,0,.6);font-size:12.5px;line-height:1.55;color:#e0e2ff}
#graFeuille.on,#graAide.on{transform:none}
#graFeuille h4,#graAide h4{margin:0 0 8px;font-size:12px;letter-spacing:.2em;color:var(--mg)}
#graAide code{color:var(--or)}
"""

HTML = r"""
<div id="gra" class="cadre"><div class="int">
  <div class="tete"><div class="bt" onclick="GRA.fermer()">‹</div><div class="t">GRAPHES</div><div class="bt" onclick="GRA.aide(true)">?</div></div>
  <div id="graZone"><canvas id="graCv"></canvas><div id="graInfo"></div>
    <div id="graBtns"><div onclick="GRA.zoom(1.5)">＋</div><div onclick="GRA.zoom(0.6667)">−</div></div></div>
  <div id="graDock">
    <div id="graMsg"></div><div id="graList"></div><div id="graSliders"></div>
    <div class="atl-row"><input id="graIn" type="text" inputmode="none" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" placeholder="y = x^2, x^2+y^2=25, r = 2sin(3θ)…"><div class="atl-add" onclick="GRA.ajouter()">＋</div></div>
    <div class="atl-tools" id="graTools"></div><div id="graKbd"></div>
  </div>
  <div id="graFeuille"></div>
  <div id="graAide"><h4>COMMENT TRACER</h4>
    <p><b>Fonction</b> : <code>y = x^2 - 2</code> ou juste <code>sin(x)</code>.<br><b>Équation</b> (cercle, ellipse…) : <code>x^2 + y^2 = 25</code>.<br><b>Polaire</b> : <code>r = 2sin(3θ)</code>.<br><b>Paramétrique</b> : <code>(cos(t) ; sin(2t))</code>.<br><b>Inégalité</b> (zone colorée) : <code>y &gt; x^2 - 1</code>.</p>
    <p><b>Domaine de définition</b> : ajoute-le après une virgule. <code>y = x^2 , x ∈ [-2 ; 3]</code> · <code>y = √(x) , x &gt;= 0</code> · <code>y = 1/x , x ≠ 0</code> · <code>-1 &lt; x &lt;= 4</code>. La courbe s'arrête exactement à ses bornes (rond plein = borne incluse, rond creux = exclue) et ne se prolonge jamais, même en zoomant ou en te déplaçant.</p>
    <p><b>Curseurs</b> : écris <code>y = a*x + b</code>, des curseurs a et b apparaissent : bouge-les et la courbe suit en direct.</p>
    <p><b>Doigts</b> : glisse pour déplacer, pince pour zoomer, double tape pour zoomer, tape une courbe pour lire x et y. <b>◉ Points</b> : racines, maximums, minimums et intersections. <b>⟿ Trace</b> : suis la courbe avec le doigt. <b>▦ Table</b> : tableau de valeurs.</p>
    <p>Tout est calculé sur ton téléphone, sans internet.</p>
    <div class="atl-big sec" style="text-align:center" onclick="GRA.aide(false)">J'AI COMPRIS</div></div>
</div></div>
"""

JS = r"""
var GRC=(function(){
  var M=MOTEUR,TAU=2*Math.PI;
  var COUL=['#00f0ff','#ff2bd6','#39ff88','#ffb000','#b388ff','#ff5c7a','#4dabff','#ffd400'];
  var EXEMPLES=['y = x^2 - 2','y = sin(x)','x^2 + y^2 = 25','r = 2sin(3θ)','(cos(t) ; sin(2t))','y > x^2 - 1','y = a*x + b','y = x^2 , x ∈ [-2 ; 3]','y = 1/x , x ≠ 0','y = ln(x) , x ∈ ]0 ; 5]'];
  // ---------------------------------------------------------------- lecture d'une saisie
  function prep(t){return String(t).replace(/θ|theta/gi,'t').replace(/≤/g,'<=').replace(/≥/g,'>=').replace(/\s+/g,' ').trim();}
  function fermante(s,i){var d=0;for(var k=i;k<s.length;k++){if(s[k]==='(')d++;else if(s[k]===')'){d--;if(d===0)return k;}}return -1;}
  function niveau0(s,test){var d=0;for(var i=0;i<s.length;i++){var c=s[i];if(c==='(')d++;else if(c===')')d--;else if(d===0){var r=test(s,i);if(r)return r;}}return null;}
  function listeVars(a){return M.vars(a);}
  function sans(l,exc){return l.filter(function(v){return exc.indexOf(v)<0;});}
  function comp(texte){var a=M.parse(texte);return {a:a,f:M.compiler(a),v:listeVars(a)};}
  // retourne {kind:'expl'|'impl'|'ineg'|'pol'|'par', f, g?, op?, params:[...], texte} ou {err:'message'}
  function analyserBase(texte){
    var s=prep(texte);if(!s)return {err:'Écris une équation ou une fonction.'};
    try{
      if(s[0]==='('&&fermante(s,0)===s.length-1){
        var inner=s.slice(1,-1),k=niveau0(inner,function(q,i){return q[i]===';'?{i:i}:null;});
        if(k){var X=comp(inner.slice(0,k.i)),Y=comp(inner.slice(k.i+1));
          return {kind:'par',f:X.f,g:Y.f,params:sans(X.v.concat(Y.v),['t']).filter(function(v,i,l){return l.indexOf(v)===i;}).sort(),texte:s};}
      }
      var rel=niveau0(s,function(q,i){var c=q[i],n=q[i+1];if(c==='<'||c==='>')return {i:i,op:c+(n==='='?'=':''),len:n==='='?2:1};return null;});
      if(rel){var l=s.slice(0,rel.i).trim(),r=s.slice(rel.i+rel.len).trim();if(!l||!r)return {err:'Il manque un côté de l\'inégalité.'};
        var C=comp('('+l+')-('+r+')');return {kind:'ineg',f:C.f,op:rel.op,params:sans(C.v,['x','y']),texte:s};}
      var m;
      if(m=/^r\s*=(.+)$/i.exec(s)){var P=comp(m[1]);return {kind:'pol',f:P.f,params:sans(P.v,['t']),texte:s};}
      if(m=/^(?:y|[a-z]\(\s*x\s*\))\s*=(.+)$/i.exec(s)){var E=comp(m[1]);
        if(E.v.indexOf('y')<0)return {kind:'expl',f:E.f,params:sans(E.v,['x']),texte:s};}
      var T=comp(s);
      if(T.a.t==='eq')return {kind:'impl',f:T.f,params:sans(T.v,['x','y']),texte:s};
      if(T.v.indexOf('y')>=0)return {err:'Il manque un signe = ou < > (ex. : x^2 + y^2 = 25).'};
      return {kind:'expl',f:T.f,params:sans(T.v,['x']),texte:s};
    }catch(e){return {err:e.message||'Expression illisible.'};}
  }

  // ---------------------------------------------------------------- DOMAINE DE DÉFINITION (saisi par l'élève)
  //   y = x^2 , x ∈ [-2 ; 3]      y = √(x) , x >= 0      y = 1/x { x ≠ 0 }      y = ln(x) sur ]0 ; 5]      (cos(t) ; sin(t)) , t ∈ [0 ; π]
  //   -2 <= x <= 3      x > 1 et x ≠ 4      x ∈ ]-∞ ; 0[ ∪ ]2 ; +∞[
  // La courbe est ALORS un objet fixe : elle ne dépasse jamais ses bornes, quel que soit le zoom ou le déplacement.
  var RE_REL=/(<=|>=|≤|≥|<|>|≠|!=|∈|\bin\b)/;
  function extraireDomaine(s){
    s=String(s||'');var d=0,pos=-1,clause='',m;
    for(var i=0;i<s.length&&pos<0;i++){var c=s[i];
      if(c==='(')d++;else if(c===')')d--;
      else if(d===0){
        if(c==='{'){pos=i;clause=s.slice(i+1).replace(/\}\s*$/,'');}
        else if((c===','||c===';')&&!(c===','&&/\d/.test(s[i-1]||'')&&/\d/.test(s[i+1]||''))&&RE_REL.test(s.slice(i+1))&&/[xyt]|θ/.test(s.slice(i+1))){pos=i;clause=s.slice(i+1);}
        else if(c==='∈'){var j=i-1;while(j>=0&&s[j]===' ')j--;if(j>=0&&/[xyt]/.test(s[j])){pos=j;clause=s.slice(j);}}
        else if(c===' '&&(m=/^ (?:sur|pour|si|avec|for|on)\s+/i.exec(s.slice(i)))){pos=i;clause=s.slice(i+m[0].length);}
      }}
    if(pos<0)return null;
    var reste=s.slice(0,pos).replace(/[\s,;]+$/,'').replace(/\s+(?:sur|pour|si|avec|for|on)$/i,'');
    clause=clause.trim();if(!reste||!clause)return null;
    return {reste:reste,clause:clause};
  }
  function borne(txt){
    var u=String(txt).trim().replace(/θ|theta/gi,'t');
    if(/^\+?\s*(∞|inf|infini|infinity)$/i.test(u))return Infinity;
    if(/^[-−–]\s*(∞|inf|infini|infinity)$/i.test(u))return -Infinity;
    u=u.replace(/(\d),(\d)/g,'$1.$2');
    var v;try{v=comp(u).f(0,0,0,{});}catch(e){throw new Error('Borne illisible : « '+txt.trim()+' ».');}
    if(typeof v!=='number'||isNaN(v))throw new Error('Borne illisible : « '+txt.trim()+' ».');
    return v;
  }
  function inter(A,B){var out=[];A.forEach(function(a){B.forEach(function(b){
    var lo=a.a,lc=a.ac,hi=a.b,hc=a.bc;
    if(b.a>lo||(b.a===lo&&!b.ac)){lo=b.a;lc=b.ac&&(b.a!==a.a||a.ac);}
    if(b.b<hi||(b.b===hi&&!b.bc)){hi=b.b;hc=b.bc&&(b.b!==a.b||a.bc);}
    if(lo<hi||(lo===hi&&lc&&hc))out.push({a:lo,b:hi,ac:lc&&isFinite(lo),bc:hc&&isFinite(hi)});});});return out;}
  function unionTri(L){L.sort(function(a,b){return a.a-b.a;});var o=[];L.forEach(function(q){var d=o[o.length-1];
    if(d&&(q.a<d.b||(q.a===d.b&&(q.ac||d.bc)))){if(q.b>d.b||(q.b===d.b&&q.bc)){d.b=q.b;d.bc=q.bc;}}else o.push({a:q.a,b:q.b,ac:q.ac,bc:q.bc});});return o;}
  function morceau(c,v,ex){                      // un morceau (sans « et » ni « ∪ ») -> liste d'intervalles ; remplit ex pour « ≠ »
    c=c.trim();var m;
    if(m=/^[xyt]\s*(?:∈|\bin\b)\s*(.+)$/i.exec(c))c=m[1].trim();
    if(/^[\[\]]/.test(c)&&/[\[\]]$/.test(c)){
      var ouv=c[0]===']'?false:true,fer=c[c.length-1]==='['?false:true,corps=c.slice(1,-1),k=corps.indexOf(';');
      if(k<0){var vi=[],q=-1;for(var z=0;z<corps.length;z++)if(corps[z]===',')vi.push(z);if(vi.length===1)k=vi[0];}
      if(k<0)throw new Error('Intervalle illisible : écris [a ; b].');
      var a=borne(corps.slice(0,k)),b=borne(corps.slice(k+1));
      if(a>b)throw new Error('Intervalle vide : la borne de gauche dépasse celle de droite.');
      return [{a:a,b:b,ac:ouv&&isFinite(a),bc:fer&&isFinite(b)}];
    }
    if(/ℝ|\\mathbb/.test(c)){var r=[{a:-Infinity,b:Infinity,ac:false,bc:false}];if(/\*/.test(c))ex.push(0);return r;}
    if(m=/^[xyt]\s*(?:≠|!=)\s*(.+)$/.exec(c)){ex.push(borne(m[1]));return [{a:-Infinity,b:Infinity,ac:false,bc:false}];}
    var parts=c.replace(/\s+/g,'').split(/(<=|>=|≤|≥|<|>|=)/);          // chaîne : a < x <= b ; x > a ; a <= x
    if(parts.length<3)throw new Error('Domaine illisible : « '+c+' ».');
    var iv={a:-Infinity,b:Infinity,ac:false,bc:false},vu=false;
    for(var i=1;i<parts.length;i+=2){
      var L=parts[i-1],op=parts[i].replace('≤','<=').replace('≥','>='),Rr=parts[i+1],isL=(L===v),isR=(Rr===v);
      if(!isL&&!isR)throw new Error('Le domaine doit parler de '+v+' (ex. : '+v+' ≥ 0).');
      vu=true;var val=borne(isL?Rr:L);if(!isL)op=({'<':'>','>':'<','<=':'>=','>=':'<=','=':'='})[op];
      if(op==='>'||op==='>='){if(val>iv.a||(val===iv.a&&op==='>')){iv.a=val;iv.ac=(op==='>=')&&isFinite(val);}}
      else if(op==='<'||op==='<='){if(val<iv.b||(val===iv.b&&op==='<')){iv.b=val;iv.bc=(op==='<=')&&isFinite(val);}}
      else{iv.a=val;iv.b=val;iv.ac=iv.bc=true;}
    }
    if(!vu||iv.a>iv.b||(iv.a===iv.b&&!(iv.ac&&iv.bc)))throw new Error('Ce domaine est vide.');
    return [iv];
  }
  function parserDomaine(clause,v){
    clause=clause.replace(/θ|theta/gi,'t').replace(/\bU\b/g,'∪');
    var ex=[],tout=[{a:-Infinity,b:Infinity,ac:false,bc:false}];
    clause.split(/\s+(?:et|and)\s+|&|∧/).forEach(function(cl){
      var u=[];cl.split(/∪|\s+ou\s+|\s+or\s+/).forEach(function(p){u=u.concat(morceau(p,v,ex));});
      tout=inter(tout,unionTri(u));});
    if(!tout.length)throw new Error('Ce domaine est vide.');
    var dom={ivs:tout,ex:ex,v:v,texte:clause.trim()};
    dom.dans=function(x){if(!(x===x))return false;for(var i=0;i<dom.ivs.length;i++){var q=dom.ivs[i];
      if((x>q.a||(x===q.a&&q.ac))&&(x<q.b||(x===q.b&&q.bc))){for(var j=0;j<dom.ex.length;j++)if(Math.abs(x-dom.ex[j])<=1e-12*Math.max(1,Math.abs(dom.ex[j])))return false;return true;}}return false;};
    return dom;
  }
  function analyser(texte){
    var brut=String(texte==null?'':texte),dm=null,dom=null,res;
    try{dm=extraireDomaine(brut);}catch(e){dm=null;}
    if(!dm)return analyserBase(brut);
    res=analyserBase(dm.reste);if(res.err)return res;
    try{
      var attendu=(res.kind==='pol'||res.kind==='par')?'t':'x',v0=/\b([xyt])\b/.exec(dm.clause.replace(/θ|theta/gi,'t')),v=v0?v0[1]:attendu;
      if(res.kind==='impl'||res.kind==='ineg'){if(v!=='x'&&v!=='y')throw new Error('Pour cette courbe, écris le domaine avec x ou y.');}
      else if(v!==attendu)throw new Error(attendu==='x'?'Pour y = f(x), écris le domaine avec x (ex. : x ∈ [-2 ; 3]).':'Pour une courbe en t ou θ, écris le domaine avec t (ex. : t ∈ [0 ; π]).');
      dom=parserDomaine(dm.clause,v);
    }catch(e){return {err:e.message||'Domaine illisible.'};}
    res.dom=dom;res.base=dm.reste;res.domTxt=dom.texte;res.f0=res.f;
    var f=res.f,g=res.g;
    if(res.kind==='expl'){res.f=function(x,y,t,p){return dom.dans(x)?f(x,y,t,p):NaN;};}
    else if(res.kind==='pol'||res.kind==='par'){
      res.f=function(x,y,t,p){return dom.dans(t)?f(x,y,t,p):NaN;};
      if(g)res.g=function(x,y,t,p){return dom.dans(t)?g(x,y,t,p):NaN;};
      var lo=dom.ivs[0].a,hi=dom.ivs[dom.ivs.length-1].b;
      res.t0=isFinite(lo)?lo:(res.kind==='pol'?0:-10);res.t1=isFinite(hi)?hi:(res.kind==='pol'?12*Math.PI:10);
      if(res.t1<=res.t0)res.t1=res.t0+1;
    }else{res.f=function(x,y,t,p){return dom.dans(dom.v==='y'?y:x)?f(x,y,t,p):NaN;};}
    return res;
  }
  // ---------------------------------------------------------------- repère
  function bornes(v){var hx=v.W/(2*v.sx),hy=v.H/(2*v.sx);return {x0:v.cx-hx,x1:v.cx+hx,y0:v.cy-hy,y1:v.cy+hy};}
  function px(v,x){return (x-(v.cx-v.W/(2*v.sx)))*v.sx;}
  function py(v,y){return ((v.cy+v.H/(2*v.sx))-y)*v.sx;}
  function mx(v,X){return (v.cx-v.W/(2*v.sx))+X/v.sx;}
  function my(v,Y){return (v.cy+v.H/(2*v.sx))-Y/v.sx;}
  function pasNice(brut){var m=Math.pow(10,Math.floor(Math.log10(brut))),r=brut/m;return (r<=1?1:r<=2?2:r<=5?5:10)*m;}
  function fmt(x,pas){if(!isFinite(x))return '';if(Math.abs(x)<pas*1e-6)return '0';var d=Math.max(0,Math.min(8,-Math.floor(Math.log10(pas))));
    if(Math.abs(x)>=1e6||(pas<1e-6))return x.toExponential(2).replace('.',',');return x.toFixed(d).replace('.',',').replace('-','−');}
  // ---------------------------------------------------------------- tracés (ctx 2D ; tout en pixels)
  function expl(ctx,f,p,v,pas,dom){
    var H=v.H,b=bornes(v),pen=false,ppy=0;ctx.beginPath();
    if(dom){                                           // courbe À DOMAINE : on trace morceau par morceau, bornes exactes, jamais au-delà
      var dx=pas/v.sx;
      dom.ivs.forEach(function(iv){
        var lo=Math.max(iv.a,b.x0),hi=Math.min(iv.b,b.x1);if(lo>hi)return;
        var n=Math.max(1,Math.ceil((hi-lo)/dx)),pn=false,py=0;
        for(var i=0;i<=n;i++){var x=(i===n)?hi:lo+i*dx,tr=false;
          for(var e=0;e<dom.ex.length;e++)if(Math.abs(x-dom.ex[e])<dx*.5)tr=true;
          var y=tr?NaN:f(x,0,0,p);if(!isFinite(y)){pn=false;continue;}
          var Y=(b.y1-y)*v.sx;if(Y>1e5)Y=1e5;else if(Y<-1e5)Y=-1e5;var X=(x-b.x0)*v.sx;
          if(pn&&Math.abs(Y-py)<=H*2.5)ctx.lineTo(X,Y);else ctx.moveTo(X,Y);pn=true;py=Y;}
      });
      ctx.stroke();return;
    }
    for(var X=0;X<=v.W+pas;X+=pas){var x=b.x0+X/v.sx,y=f(x,0,0,p);if(!isFinite(y)){pen=false;continue;}
      var Y=(b.y1-y)*v.sx;if(Y>1e5)Y=1e5;else if(Y<-1e5)Y=-1e5;
      if(pen&&Math.abs(Y-ppy)<=H*2.5)ctx.lineTo(X,Y);else ctx.moveTo(X,Y);pen=true;ppy=Y;}
    ctx.stroke();
  }
  // ronds aux extrémités du domaine : plein = borne incluse, creux = borne exclue ; creux aussi pour une valeur interdite (x ≠ a)
  function marques(ctx,f0,p,v,dom,coul,fond){
    var b=bornes(v),pts=[],eps=1e-7;
    function val(x,cote){var y=f0(x,0,0,p);if(!isFinite(y))y=f0(x+cote*eps*Math.max(1,Math.abs(x)),0,0,p);return y;}
    dom.ivs.forEach(function(iv){
      if(isFinite(iv.a)&&iv.a>=b.x0&&iv.a<=b.x1)pts.push({x:iv.a,y:val(iv.a,1),plein:iv.ac});
      if(isFinite(iv.b)&&iv.b>=b.x0&&iv.b<=b.x1)pts.push({x:iv.b,y:val(iv.b,-1),plein:iv.bc});});
    dom.ex.forEach(function(e){if(e>=b.x0&&e<=b.x1)pts.push({x:e,y:val(e,1),plein:false});});
    pts.forEach(function(q){if(!isFinite(q.y))return;var X=px(v,q.x),Y=py(v,q.y);if(Y<-8||Y>v.H+8)return;
      ctx.beginPath();ctx.arc(X,Y,4.6,0,6.2832);ctx.fillStyle=q.plein?coul:fond;ctx.fill();ctx.lineWidth=2;ctx.strokeStyle=coul;ctx.stroke();});
  }
  function courbe(ctx,fx,fy,p,v,t0,t1,n){          // paramétrique (fx(t), fy(t)) ou polaire (fy = null : r = fx(t))
    var seuil=3*Math.max(v.W,v.H),pen=false,ox=0,oy=0;ctx.beginPath();
    for(var i=0;i<=n;i++){var t=t0+(t1-t0)*i/n,x,y;
      if(fy){x=fx(0,0,t,p);y=fy(0,0,t,p);}else{var r=fx(0,0,t,p);x=r*Math.cos(t);y=r*Math.sin(t);}
      if(!isFinite(x)||!isFinite(y)){pen=false;continue;}
      var X=px(v,x),Y=py(v,y);
      if(pen&&Math.abs(X-ox)+Math.abs(Y-oy)<=seuil)ctx.lineTo(X,Y);else ctx.moveTo(X,Y);pen=true;ox=X;oy=Y;}
    ctx.stroke();
  }
  // courbes implicites F(x,y)=0 : « marching squares » (la grille est évaluée une seule fois par cellule)
  function impl(ctx,F,p,v,pas){
    var nx=Math.ceil(v.W/pas)+1,ny=Math.ceil(v.H/pas)+1,r0=new Float64Array(nx),r1=new Float64Array(nx),b=bornes(v),k=pas/v.sx;
    for(var i=0;i<nx;i++)r0[i]=F(b.x0+i*k,b.y1,0,p);
    ctx.beginPath();
    for(var j=0;j<ny-1;j++){
      var yy=b.y1-(j+1)*k;for(i=0;i<nx;i++)r1[i]=F(b.x0+i*k,yy,0,p);
      for(i=0;i<nx-1;i++){
        var a=r0[i],bb=r0[i+1],c=r1[i+1],d=r1[i];
        if(!(isFinite(a)&&isFinite(bb)&&isFinite(c)&&isFinite(d)))continue;
        var idx=(a>0?8:0)|(bb>0?4:0)|(c>0?2:0)|(d>0?1:0);if(idx===0||idx===15)continue;
        var X=i*pas,Y=j*pas,
          tx=X+pas*a/(a-bb),ty=Y,                 // haut
          rx=X+pas,ry=Y+pas*bb/(bb-c),            // droite
          bx=X+pas*d/(d-c),by=Y+pas,              // bas
          lx=X,ly=Y+pas*a/(a-d);                  // gauche
        var cen=(a+bb+c+d)/4;
        switch(idx){
          case 1:case 14:seg(lx,ly,bx,by);break;
          case 2:case 13:seg(bx,by,rx,ry);break;
          case 3:case 12:seg(lx,ly,rx,ry);break;
          case 4:case 11:seg(tx,ty,rx,ry);break;
          case 6:case 9:seg(tx,ty,bx,by);break;
          case 7:case 8:seg(lx,ly,tx,ty);break;
          case 5:if(cen>0){seg(lx,ly,tx,ty);seg(bx,by,rx,ry);}else{seg(tx,ty,rx,ry);seg(lx,ly,bx,by);}break;
          case 10:if(cen>0){seg(tx,ty,rx,ry);seg(lx,ly,bx,by);}else{seg(lx,ly,tx,ty);seg(bx,by,rx,ry);}break;
        }
      }
      var t=r0;r0=r1;r1=t;
    }
    ctx.stroke();
    function seg(x1,y1,x2,y2){ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);}
  }
  function ineg(ctx,F,p,v,op,bloc){                 // zone « vraie » colorée
    var b=bornes(v);ctx.beginPath();
    for(var Y=0;Y<v.H;Y+=bloc){var y=b.y1-(Y+bloc/2)/v.sx;
      for(var X=0;X<v.W;X+=bloc){var q=F(b.x0+(X+bloc/2)/v.sx,y,0,p),ok=op==='<'?q<0:op==='<='?q<=0:op==='>'?q>0:q>=0;if(ok)ctx.rect(X,Y,bloc,bloc);}}
    ctx.fill();
  }
  // ---------------------------------------------------------------- points remarquables (fonctions y = f(x))
  function dedupe(l){l.sort(function(a,b){return a.x-b.x;});var o=[];l.forEach(function(q){var d=o[o.length-1];if(!d||Math.abs(q.x-d.x)>1e-6*Math.max(1,Math.abs(q.x)))o.push(q);});return o;}
  function zeros(h,x0,x1,N){
    var out=[],dx=(x1-x0)/N,pxx=x0,pyy=h(x0);
    for(var i=1;i<=N;i++){var x=x0+i*dx,y=h(x);
      if(isFinite(pyy)&&isFinite(y)){
        if(pyy===0)out.push({x:pxx});
        else if(pyy*y<0){var u=pxx,w=x,fu=pyy;for(var k=0;k<70;k++){var m=(u+w)/2,fm=h(m);if(fu*fm<=0)w=m;else{u=m;fu=fm;}}
          var r=(u+w)/2,fr=h(r);if(Math.abs(fr)<=1e-7*Math.max(1,Math.abs(pyy),Math.abs(y)))out.push({x:r});}}
      pxx=x;pyy=y;}
    if(pyy===0)out.push({x:pxx});
    return dedupe(out);
  }
  function extrema(f,x0,x1,N){
    var dx=(x1-x0)/N,ys=[],out=[];for(var i=0;i<=N;i++)ys.push(f(x0+i*dx));
    for(i=1;i<N;i++){var a=ys[i-1],b=ys[i],c=ys[i+1];if(!(isFinite(a)&&isFinite(b)&&isFinite(c)))continue;
      var d1=b-a,d2=c-b;if(!(d1*d2<0))continue;var maxi=d1>0;
      var lo=x0+(i-1)*dx,hi=x0+(i+1)*dx;
      for(var k=0;k<80;k++){var m1=lo+(hi-lo)/3,m2=hi-(hi-lo)/3,f1=f(m1),f2=f(m2);if(maxi?f1<f2:f1>f2)lo=m1;else hi=m2;}
      var xe=(lo+hi)/2,ye=f(xe);if(!isFinite(ye))continue;
      if(Math.abs(ye-b)>2*(Math.abs(d1)+Math.abs(d2))+1e-9)continue;       // sauts et asymptotes : pas un extremum
      out.push({x:xe,y:ye,type:maxi?'maximum':'minimum'});}
    return dedupe(out);
  }
  // tout ce qui est « remarquable » dans la fenêtre : racines, extremums, ordonnée à l'origine, intersections
  function remarquables(exprs,p,v){
    var b=bornes(v),N=Math.min(2400,Math.max(400,Math.round(v.W*2))),out=[];
    var fs=exprs.map(function(e,i){return (e.an&&e.an.kind==='expl'&&e.on!==false)?{i:i,f:function(x){return e.an.f(x,0,0,p);}}:null;}).filter(Boolean);
    fs.forEach(function(o){
      var zs=zeros(o.f,b.x0,b.x1,N);zs.forEach(function(z){out.push({x:z.x,y:0,i:o.i,type:'racine'});});
      extrema(o.f,b.x0,b.x1,N).forEach(function(e){out.push({x:e.x,y:e.y,i:o.i,type:e.type});
        if(Math.abs(e.y)<1e-9&&!zs.some(function(z){return Math.abs(z.x-e.x)<1e-5*Math.max(1,Math.abs(e.x));}))out.push({x:e.x,y:0,i:o.i,type:'racine'});});   // racine double (la courbe touche l'axe sans le traverser)
      if(b.x0<=0&&0<=b.x1){var y0=o.f(0);if(isFinite(y0))out.push({x:0,y:y0,i:o.i,type:'ordonnée à l\'origine'});}
    });
    for(var a=0;a<fs.length;a++)for(var c=a+1;c<fs.length;c++){
      (function(A,B){zeros(function(x){return A.f(x)-B.f(x);},b.x0,b.x1,N).forEach(function(z){var y=A.f(z.x);if(isFinite(y))out.push({x:z.x,y:y,i:A.i,j:B.i,type:'intersection'});});})(fs[a],fs[c]);
    }
    return out;
  }
  return {COUL:COUL,EXEMPLES:EXEMPLES,analyser:analyser,bornes:bornes,px:px,py:py,mx:mx,my:my,pasNice:pasNice,fmt:fmt,expl:expl,marques:marques,courbe:courbe,impl:impl,ineg:ineg,zeros:zeros,extrema:extrema,remarquables:remarquables,prep:prep};
})();

var GRA=(function(){
  var G=GRC,S={exprs:[],sel:-1,vw:{cx:0,cy:0,sx:40},p:{},pts:false,trace:false},tab=0,kb=false,pasTab=null;
  var cv=null,ctx=null,W=0,H=0,dpr=1,cur=null,ptsC=null,anim=0,rapide=false,fin=0,svT=0,ptr={},ges=null,dtap=null,params=[];
  function $(i){return document.getElementById(i);}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  var CLAV=[
    [['7','7'],['8','8'],['9','9'],['÷','/'],['(','('],[')',')'],['4','4'],['5','5'],['6','6'],['×','*'],['x','x'],['y','y'],
     ['1','1'],['2','2'],['3','3'],['−','-'],['+','+'],['^','^'],['0','0'],[',',','],['π','π'],['t','t'],['=','='],[';',' ; ']],
    [['sin','sin('],['cos','cos('],['tan','tan('],['asin','asin('],['acos','acos('],['atan','atan('],['sinh','sinh('],['cosh','cosh('],['tanh','tanh('],
     ['exp','exp('],['ln','ln('],['log','log('],['√','√('],['∛','cbrt('],['|x|','abs('],['⌊x⌋','floor('],['⌈x⌉','ceil('],['signe','sign(']],
    [['a','a'],['b','b'],['c','c'],['d','d'],['k','k'],['m','m'],['n','n'],['p','p'],['q','q'],['r','r'],['θ','θ'],['e','e'],['x','x'],['y','y'],['t','t'],['π','π'],['∞','∞'],['!','!']],
    [['<','<'],['>','>'],['≤','≤'],['≥','≥'],['=','='],[';',' ; '],['(','('],[')',')'],['x²','^2'],['x³','^3'],['1/x','1/'],['eˣ','e^'],['√x','√('],['|x|','abs(']]
  ];
  var ONG=['123','f(x)','abc','< >'];
  function vue(){return {W:W,H:H,cx:S.vw.cx,cy:S.vw.cy,sx:S.vw.sx};}
  // ---------------------------------------------------------------- analyse et listes
  function analyses(){
    var noms={};
    S.exprs.forEach(function(e){e.an=G.analyser(e.t);if(e.an.params)e.an.params.forEach(function(n){noms[n]=1;});});
    params=Object.keys(noms).sort();
    params.forEach(function(n){if(typeof S.p[n]!=='number')S.p[n]=1;});
  }
  function couleurLibre(){for(var c=0;c<G.COUL.length;c++){if(!S.exprs.some(function(e){return e.c===c;}))return c;}return S.exprs.length%G.COUL.length;}
  function rendreListe(){
    var h='';
    if(!S.exprs.length){h='<div class="gra-ex">Essaie : '+G.EXEMPLES.map(function(t,i){return '<span onclick="GRA.ex('+i+')">'+esc(t)+'</span>';}).join('')+'</div>';}
    S.exprs.forEach(function(e,i){
      var bad=e.an&&e.an.err;
      h+='<div class="gra-r'+(i===S.sel?' sel':'')+(e.on===false?' off':'')+'"><i style="background:'+G.COUL[e.c%G.COUL.length]+'" onclick="GRA.bascule('+i+')"></i><span onclick="GRA.choisir('+i+')">'+esc(e.t)+(bad?' <em>⚠ '+esc(e.an.err)+'</em>':'')+(e.an&&e.an.domTxt?' <em style="color:var(--or)">· '+esc(e.an.domTxt)+'</em>':'')+'</span><b onclick="GRA.editer('+i+')">✎</b><b onclick="GRA.suppr('+i+')">✕</b></div>';
    });
    $('graList').innerHTML=h;
  }
  function rendreCurseurs(){
    var h='';
    params.forEach(function(n){h+='<div class="gra-sl"><b>'+esc(n)+'</b><input type="range" min="-10" max="10" step="0.1" value="'+S.p[n]+'" oninput="GRA.param(\''+n+'\',this.value)"><span id="graPv_'+n+'">'+(+S.p[n]).toFixed(1).replace('.',',')+'</span></div>';});
    $('graSliders').innerHTML=h;$('graSliders').style.display=h?'block':'none';
  }
  function outils(){
    $('graTools').innerHTML='<div onclick="GRA.centrer()">⌖ Centrer</div><div class="'+(S.pts?'on':'')+'" onclick="GRA.points()">◉ Points</div><div class="'+(S.trace?'on':'')+'" onclick="GRA.trace()">⟿ Trace</div><div onclick="GRA.tableau()">▦ Table</div><div onclick="GRA.etudier()">📐 Étude</div><div class="'+(kb?'on':'')+'" onclick="GRA.clavier()">⌨</div>';
  }
  function msg(t){var b=$('graMsg');b.textContent=t;b.style.display=t?'block':'none';clearTimeout(msg.h);if(t)msg.h=setTimeout(function(){b.style.display='none';},3500);}
  function info(t){$('graInfo').innerHTML=t||'';$('graInfo').style.display=t?'block':'none';}
  // ---------------------------------------------------------------- dessin
  function mesure(){
    var z=$('graZone');if(!z||!cv)return false;var r=z.getBoundingClientRect(),w=Math.round(r.width),h=Math.round(r.height);if(w<10||h<10)return false;
    dpr=window.devicePixelRatio||1;if(w!==W||h!==H||cv.width!==Math.round(w*dpr)){cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr);cv.style.width=w+'px';cv.style.height=h+'px';}
    W=w;H=h;return true;
  }
  function grille(v){
    var b=G.bornes(v),pas=G.pasNice(72/v.sx);
    ctx.lineWidth=1;ctx.font='10px ui-monospace,monospace';ctx.fillStyle='#8f89c4';ctx.strokeStyle='#1f1a3c';ctx.beginPath();
    for(var x=Math.ceil(b.x0/pas)*pas;x<=b.x1;x+=pas){var X=Math.round(G.px(v,x))+.5;ctx.moveTo(X,0);ctx.lineTo(X,H);}
    for(var y=Math.ceil(b.y0/pas)*pas;y<=b.y1;y+=pas){var Y=Math.round(G.py(v,y))+.5;ctx.moveTo(0,Y);ctx.lineTo(W,Y);}
    ctx.stroke();
    var ax=Math.min(W-1,Math.max(0,G.px(v,0))),ay=Math.min(H-1,Math.max(0,G.py(v,0)));
    ctx.strokeStyle='#6a5fa8';ctx.lineWidth=1.4;ctx.beginPath();ctx.moveTo(ax+.5,0);ctx.lineTo(ax+.5,H);ctx.moveTo(0,ay+.5);ctx.lineTo(W,ay+.5);ctx.stroke();
    var ly=Math.min(H-4,Math.max(11,ay+12));ctx.textAlign='center';
    for(x=Math.ceil(b.x0/pas)*pas;x<=b.x1;x+=pas){if(Math.abs(x)<pas*1e-6)continue;ctx.fillText(G.fmt(x,pas),G.px(v,x),ly);}
    var lx=Math.min(W-4,Math.max(26,ax-4));ctx.textAlign=ax>W-30?'left':'right';ctx.textAlign='right';
    for(y=Math.ceil(b.y0/pas)*pas;y<=b.y1;y+=pas){if(Math.abs(y)<pas*1e-6)continue;ctx.fillText(G.fmt(y,pas),lx,G.py(v,y)+3);}
    ctx.textAlign='left';
  }
  function dessiner(){
    if(!ctx||!W)return;var v=vue(),q=rapide;
    ctx.setTransform(dpr,0,0,dpr,0,0);ctx.fillStyle='#07060f';ctx.fillRect(0,0,W,H);grille(v);
    ctx.lineJoin='round';ctx.lineCap='round';
    S.exprs.forEach(function(e,i){var a=e.an;if(!a||a.err||e.on===false||a.kind!=='ineg')return;
      ctx.fillStyle=G.COUL[e.c%G.COUL.length];ctx.globalAlpha=.16;G.ineg(ctx,a.f,S.p,v,a.op,q?10:5);ctx.globalAlpha=1;
      ctx.strokeStyle=G.COUL[e.c%G.COUL.length];ctx.lineWidth=1.6;ctx.setLineDash(a.op.length===1?[7,5]:[]);G.impl(ctx,a.f,S.p,v,q?6:3);ctx.setLineDash([]);});
    S.exprs.forEach(function(e,i){var a=e.an;if(!a||a.err||e.on===false||a.kind==='ineg')return;
      ctx.strokeStyle=G.COUL[e.c%G.COUL.length];ctx.lineWidth=i===S.sel?3.4:2.2;ctx.shadowColor=ctx.strokeStyle;ctx.shadowBlur=i===S.sel?8:0;
      if(a.kind==='expl'){G.expl(ctx,a.f0||a.f,S.p,v,q?2:1,a.dom||null);if(a.dom)G.marques(ctx,a.f0,S.p,v,a.dom,ctx.strokeStyle,'#07060f');}
      else if(a.kind==='impl')G.impl(ctx,a.f,S.p,v,q?6:3);
      else if(a.kind==='pol')G.courbe(ctx,a.f,null,S.p,v,a.t0==null?0:a.t0,a.t1==null?12*Math.PI:a.t1,q?1500:4000);
      else if(a.kind==='par')G.courbe(ctx,a.f,a.g,S.p,v,a.t0==null?-10:a.t0,a.t1==null?10:a.t1,q?1500:4000);
      ctx.shadowBlur=0;});
    if(S.pts&&ptsC){ptsC.forEach(function(p){var X=G.px(v,p.x),Y=G.py(v,p.y);if(X<-5||X>W+5||Y<-5||Y>H+5)return;
      ctx.beginPath();ctx.arc(X,Y,5,0,6.2832);ctx.fillStyle='#07060f';ctx.fill();ctx.lineWidth=2;ctx.strokeStyle=p.type==='intersection'?'#ffffff':G.COUL[(S.exprs[p.i]||{c:0}).c%G.COUL.length];ctx.stroke();});}
    if(cur){var X=G.px(v,cur.x),Y=G.py(v,cur.y);ctx.strokeStyle='rgba(255,255,255,.5)';ctx.lineWidth=1;ctx.setLineDash([4,4]);ctx.beginPath();ctx.moveTo(X,0);ctx.lineTo(X,H);ctx.moveTo(0,Y);ctx.lineTo(W,Y);ctx.stroke();ctx.setLineDash([]);
      ctx.beginPath();ctx.arc(X,Y,6,0,6.2832);ctx.fillStyle='#fff';ctx.fill();}
  }
  function plan(r){
    if(r)rapide=true;if(!anim)anim=requestAnimationFrame(function(){anim=0;dessiner();});
    clearTimeout(fin);fin=setTimeout(function(){rapide=false;ptsC=S.pts?G.remarquables(S.exprs,S.p,vue()):null;dessiner();},r?150:10);
  }
  function sauver(){clearTimeout(svT);svT=setTimeout(function(){try{LK.ev({a:'gra',k:'save',d:JSON.stringify({exprs:S.exprs.map(function(e){return {t:e.t,on:e.on!==false,c:e.c};}),sel:S.sel,vw:S.vw,p:S.p,pts:S.pts})});}catch(e){}},500);}
  // ---------------------------------------------------------------- geste : glisser, pincer, double tap, molette
  function zoom(f,X,Y){
    var v=vue();X=X==null?W/2:X;Y=Y==null?H/2:Y;var m=G.mx(v,X),n=G.my(v,Y),sx=Math.min(5e6,Math.max(0.02,S.vw.sx*f));
    S.vw.sx=sx;S.vw.cx=m-(X-W/2)/sx;S.vw.cy=n+(Y-H/2)/sx;plan(true);sauver();
  }
  function xy(e){var r=cv.getBoundingClientRect();return {x:e.clientX-r.left,y:e.clientY-r.top};}
  function suivre(X){                            // curseur le long de la courbe choisie
    var e=S.exprs[S.sel];var v=vue(),x=G.mx(v,X);
    if(e&&e.an&&e.an.kind==='expl'&&e.on!==false){var y=e.an.f(x,0,0,S.p);if(isFinite(y)){cur={x:x,y:y,i:S.sel};info('<b style="color:'+G.COUL[e.c%G.COUL.length]+'">'+esc(e.t)+'</b><br>x = '+G.fmt(x,1e-4)+' &nbsp; y = '+G.fmt(y,1e-4));plan(true);return;}}
    cur={x:x,y:0,libre:true};info('x = '+G.fmt(x,1e-4));plan(true);
  }
  function toucher(X,Y){
    var v=vue();
    if(S.pts&&ptsC){var best=null,bd=22;ptsC.forEach(function(p){var d=Math.hypot(G.px(v,p.x)-X,G.py(v,p.y)-Y);if(d<bd){bd=d;best=p;}});
      if(best){cur={x:best.x,y:best.y};S.sel=best.i>=0?best.i:S.sel;info('<b>'+esc(best.type)+'</b><br>x = '+G.fmt(best.x,1e-5)+' &nbsp; y = '+G.fmt(best.y,1e-5));rendreListe();plan(false);return;}}
    var x=G.mx(v,X),bi=-1,bd2=30,by=0;
    S.exprs.forEach(function(e,i){if(e.an&&e.an.kind==='expl'&&e.on!==false){var y=e.an.f(x,0,0,S.p);if(isFinite(y)){var d=Math.abs(G.py(v,y)-Y);if(d<bd2){bd2=d;bi=i;by=y;}}}});
    if(bi>=0){S.sel=bi;cur={x:x,y:by,i:bi};var e=S.exprs[bi];info('<b style="color:'+G.COUL[e.c%G.COUL.length]+'">'+esc(e.t)+'</b><br>x = '+G.fmt(x,1e-4)+' &nbsp; y = '+G.fmt(by,1e-4));rendreListe();}
    else{cur={x:x,y:G.my(v,Y),libre:true};info('x = '+G.fmt(cur.x,1e-4)+' &nbsp; y = '+G.fmt(cur.y,1e-4));}
    plan(false);
  }
  function initGestes(){
    cv.addEventListener('pointerdown',function(e){e.preventDefault();try{cv.setPointerCapture(e.pointerId);}catch(x){}
      var p=xy(e);ptr[e.pointerId]=p;var ids=Object.keys(ptr);
      if(ids.length===1){ges={x:p.x,y:p.y,t:Date.now(),cx:S.vw.cx,cy:S.vw.cy,bouge:false};if(S.trace)suivre(p.x);}
      else if(ids.length===2){var a=ptr[ids[0]],b=ptr[ids[1]];ges={pinch:true,d0:Math.hypot(a.x-b.x,a.y-b.y)||1,mx:(a.x+b.x)/2,my:(a.y+b.y)/2,sx0:S.vw.sx,bouge:true};
        var v=vue();ges.m0={x:G.mx(v,ges.mx),y:G.my(v,ges.my)};}});
    cv.addEventListener('pointermove',function(e){if(!ptr[e.pointerId]||!ges)return;e.preventDefault();var p=xy(e);ptr[e.pointerId]=p;var ids=Object.keys(ptr);
      if(ges.pinch&&ids.length>=2){var a=ptr[ids[0]],b=ptr[ids[1]],d=Math.hypot(a.x-b.x,a.y-b.y),sx=Math.min(5e6,Math.max(0.02,ges.sx0*d/ges.d0)),mxx=(a.x+b.x)/2,myy=(a.y+b.y)/2;
        S.vw.sx=sx;S.vw.cx=ges.m0.x-(mxx-W/2)/sx;S.vw.cy=ges.m0.y+(myy-H/2)/sx;plan(true);return;}
      if(ids.length===1&&!ges.pinch){var dx=p.x-ges.x,dy=p.y-ges.y;if(Math.abs(dx)+Math.abs(dy)>6)ges.bouge=true;
        if(S.trace){suivre(p.x);}else if(ges.bouge){S.vw.cx=ges.cx-dx/S.vw.sx;S.vw.cy=ges.cy+dy/S.vw.sx;cur=null;plan(true);}}});
    function fini(e){var p=ptr[e.pointerId];delete ptr[e.pointerId];if(!ges)return;
      if(ges.pinch){if(Object.keys(ptr).length<2){ges=null;sauver();plan(false);}return;}
      var tap=!ges.bouge&&Date.now()-ges.t<350&&p;
      if(tap&&!S.trace){var now=Date.now();
        if(dtap&&now-dtap.t<320&&Math.hypot(dtap.x-p.x,dtap.y-p.y)<30){zoom(2,p.x,p.y);dtap=null;}else{dtap={t:now,x:p.x,y:p.y};toucher(p.x,p.y);}}
      ges=null;sauver();plan(false);}
    cv.addEventListener('pointerup',fini);cv.addEventListener('pointercancel',function(e){delete ptr[e.pointerId];ges=null;});
    cv.addEventListener('wheel',function(e){e.preventDefault();var p=xy(e);zoom(Math.pow(1.0015,-e.deltaY),p.x,p.y);},{passive:false});
  }
  // ---------------------------------------------------------------- clavier de saisie
  function ins(txt,back){var i=$('graIn'),s=i.selectionStart==null?i.value.length:i.selectionStart,f=i.selectionEnd==null?s:i.selectionEnd;
    i.value=i.value.slice(0,s)+txt+i.value.slice(f);var p=s+txt.length-(back||0);i.focus();try{i.setSelectionRange(p,p);}catch(e){}}
  function kbdRendre(){
    var h='<div class="atl-tabs">';ONG.forEach(function(t,i){h+='<span class="'+(i===tab?'on':'')+'" onclick="GRA.onglet('+i+')">'+t+'</span>';});
    h+='</div><div class="atl-keys c6">';CLAV[tab].forEach(function(k,j){h+='<div class="atl-k'+(/^[0-9]$/.test(k[0])?' num':'')+'" onclick="GRA.touche('+tab+','+j+')">'+esc(k[0])+'</div>';});
    h+='</div><div class="atl-keys c4"><div class="atl-k" onclick="GRA.bouger(-1)">◀</div><div class="atl-k" onclick="GRA.bouger(1)">▶</div><div class="atl-k" onclick="GRA.effacer()">⌫</div><div class="atl-k ko" onclick="GRA.vider()">C</div></div>';
    $('graKbd').innerHTML=h;
  }
  function init(){
    cv=$('graCv');if(!cv||ctx)return;ctx=cv.getContext('2d');initGestes();kbdRendre();
    var i=$('graIn');if(i){i.addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();ajouter();}});i.addEventListener('focus',function(){if(!kb)GRA.clavier(true);});}
    if(window.ResizeObserver){new ResizeObserver(function(){if(mesure())dessiner();}).observe($('graZone'));}
  }
  function tout(){analyses();rendreListe();rendreCurseurs();outils();}
  function ajouter(){
    var t=$('graIn').value.trim();if(!t){msg('Écris une fonction ou une équation.');return;}
    var a=G.analyser(t);if(a.err){msg('⚠ '+a.err);return;}
    S.exprs.push({t:t,on:true,c:couleurLibre()});S.sel=S.exprs.length-1;$('graIn').value='';cur=null;info('');GRA.clavier(false);tout();ptsC=null;plan(false);sauver();
  }
  function tableau(){
    var e=S.exprs[S.sel];if(!e||!e.an||e.an.kind!=='expl'){msg('Choisis d\'abord une fonction y = f(x) dans la liste.');return;}
    var v=vue(),b=G.bornes(v);if(!pasTab)pasTab=G.pasNice((b.x1-b.x0)/12);
    var x0=Math.round(S.vw.cx/pasTab)*pasTab-6*pasTab,h='<h4>TABLEAU DE VALEURS</h4><p><b style="color:'+G.COUL[e.c%G.COUL.length]+'">'+esc(e.t)+'</b></p><div class="gra-tab"><span>x</span><span>y</span>';
    for(var i=0;i<=12;i++){var x=x0+i*pasTab,y=e.an.f(x,0,0,S.p);h+='<span>'+G.fmt(x,pasTab)+'</span><span>'+(isFinite(y)?G.fmt(y,Math.max(1e-6,pasTab/10)):'—')+'</span>';}
    h+='</div><div class="atl-row"><div class="atl-add" onclick="GRA.pasTable(0.5)">pas ÷ 2</div><div class="atl-add" onclick="GRA.pasTable(2)">pas × 2</div></div><div class="atl-big sec" onclick="GRA.feuille(false)">FERMER</div>';
    $('graFeuille').innerHTML=h;GRA.feuille(true);
  }
  return {
    charger:function(d){
      S.exprs=[];S.sel=-1;S.vw={cx:0,cy:0,sx:40};S.p={};S.pts=false;S.trace=false;          // on repart toujours de zéro (état modifié en place)
      try{if(d&&typeof d==='object'){S.exprs=(Array.isArray(d.exprs)?d.exprs:[]).filter(function(e){return e&&typeof e.t==='string';}).slice(0,12).map(function(e,i){return {t:e.t,on:e.on!==false,c:typeof e.c==='number'?e.c:i};});
        S.sel=typeof d.sel==='number'&&d.sel<S.exprs.length?d.sel:(S.exprs.length?0:-1);var w=d.vw||{};
        S.vw={cx:isFinite(w.cx)?+w.cx:0,cy:isFinite(w.cy)?+w.cy:0,sx:isFinite(w.sx)&&w.sx>0.02&&w.sx<5e6?+w.sx:40};S.p=d.p&&typeof d.p==='object'?d.p:{};S.pts=!!d.pts;}}catch(e){}
      cur=null;ptsC=null;pasTab=null;init();tout();info('');msg('');plan(false);},
    afficher:function(){init();if(mesure()){dessiner();if(S.pts){ptsC=G.remarquables(S.exprs,S.p,vue());dessiner();}}},
    fermer:function(){clearTimeout(svT);try{LK.ev({a:'gra',k:'save',d:JSON.stringify({exprs:S.exprs.map(function(e){return {t:e.t,on:e.on!==false,c:e.c};}),sel:S.sel,vw:S.vw,p:S.p,pts:S.pts})});}catch(e){}LK.fermer();},
    ajouter:ajouter,zoom:function(f){zoom(f);},
    centrer:function(){S.vw={cx:0,cy:0,sx:40};cur=null;info('');plan(false);sauver();},
    points:function(){S.pts=!S.pts;ptsC=S.pts?G.remarquables(S.exprs,S.p,vue()):null;outils();dessiner();sauver();if(S.pts&&!ptsC.length)msg('Aucun point remarquable dans cette fenêtre : déplace ou dézoome.');},
    trace:function(){S.trace=!S.trace;if(!S.trace){cur=null;info('');plan(false);}else if(S.sel<0&&S.exprs.length)S.sel=0;outils();msg(S.trace?'Trace activée : glisse le doigt pour suivre la courbe choisie.':'');},
    etudier:function(){var e=S.exprs[S.sel];if(!e||!e.an||e.an.kind!=='expl'){msg('Choisis d\'abord une fonction y = f(x) dans la liste.');return;}try{LK.ev({a:'etu',k:'etudier',expr:(e.an.base||e.t).replace(/^\s*(?:y|[a-z]\s*\(\s*x\s*\))\s*=\s*/i,'')});}catch(x){}},
    ajouterTexte:function(t){$('graIn').value=String(t);ajouter();},
    tableau:tableau,pasTable:function(f){pasTab=pasTab*f;tableau();},
    feuille:function(o){$('graFeuille').classList.toggle('on',o);},
    clavier:function(o){kb=(typeof o==='boolean')?o:!kb;$('graKbd').style.display=kb?'block':'none';outils();setTimeout(function(){if(mesure())dessiner();},60);},
    onglet:function(n){tab=n;kbdRendre();},
    touche:function(a,b){var k=CLAV[a][b];ins(k[1],k[2]);},
    bouger:function(d){var i=$('graIn'),p=Math.max(0,Math.min(i.value.length,(i.selectionStart||0)+d));i.focus();try{i.setSelectionRange(p,p);}catch(e){}},
    effacer:function(){var i=$('graIn'),s=i.selectionStart||0,f=i.selectionEnd||0;if(s===f&&s>0){i.value=i.value.slice(0,s-1)+i.value.slice(f);s--;}else i.value=i.value.slice(0,s)+i.value.slice(f);i.focus();try{i.setSelectionRange(s,s);}catch(e){}},
    vider:function(){$('graIn').value='';msg('');},
    ex:function(i){$('graIn').value=G.EXEMPLES[i].replace(/^y = /,'y = ');GRA.clavier(true);},
    bascule:function(i){S.exprs[i].on=S.exprs[i].on===false;rendreListe();ptsC=null;plan(false);sauver();},
    choisir:function(i){S.sel=i;cur=null;info('');rendreListe();plan(false);sauver();},
    editer:function(i){$('graIn').value=S.exprs[i].t;S.exprs.splice(i,1);if(S.sel>=S.exprs.length)S.sel=S.exprs.length-1;tout();ptsC=null;plan(false);GRA.clavier(true);},
    suppr:function(i){S.exprs.splice(i,1);if(S.sel>=S.exprs.length)S.sel=S.exprs.length-1;cur=null;info('');tout();ptsC=null;plan(false);sauver();},
    param:function(n,v){S.p[n]=+v;var s=$('graPv_'+n);if(s)s.textContent=(+v).toFixed(1).replace('.',',');ptsC=null;plan(true);sauver();},
    aide:function(o){$('graAide').classList.toggle('on',o);},
    _t:{S:function(){return S;},mesure:mesure,vue:vue,dessiner:dessiner,toucher:toucher,suivre:suivre,zoomer:zoom,ptsC:function(){return ptsC;},params:function(){return params;}}
  };
})();
"""
