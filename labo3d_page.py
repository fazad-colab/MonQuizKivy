# -*- coding: utf-8 -*-
"""
labo3d_page.py — laboratoire de visualisation 3D (fonctions, dérivées, intégrales, suites, séries, théorèmes).

Moteur 100 % maison (canvas 2D, projection en perspective, tri des faces) : aucune bibliothèque, donc rien à télécharger.
 * l'utilisateur écrit sa propre expression (f(x), f(x,y), u(n), a(n)…) : un petit analyseur la transforme en fonction ;
 * chaque scène est une animation avec des étapes commentées au fil du temps ;
 * des bulles d'explication s'accrochent directement sur les objets 3D ; s'il manque de la place, les moins importantes
   disparaissent (détection de collision) ;
 * commandes : lecture/pause, étape précédente/suivante, rejouer, curseur de temps, vitesse, zoom (pincement, molette,
   boutons, curseur), déplacement à deux doigts, rotation automatique, vues (3D, face, dessus, côté), grille, axes,
   filaire, traînée, étiquettes et mode d'explications.
"""

CSS = r"""
#m3d{display:none;position:absolute;inset:0}
body.m-m3d #m3d{display:block}
#m3d .int{padding:0}
#m3Zone{position:relative;flex:1;min-height:0;overflow:hidden;background:radial-gradient(ellipse at 50% 40%,#140a24,#05040c 75%)}
#m3cv{position:absolute;inset:0;width:100%;height:100%;touch-action:none}
#m3Leaders{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
#m3Notes{position:absolute;inset:0;pointer-events:none;overflow:hidden}
.m3n{position:absolute;left:0;top:0;max-width:176px;padding:6px 9px;font-size:11px;line-height:1.35;color:#e9eaff;background:rgba(7,6,15,.9);border:1px solid var(--nc,#00f0ff);
 box-shadow:0 0 12px color-mix(in srgb,var(--nc,#00f0ff) 40%,transparent);clip-path:polygon(7px 0,100% 0,100% calc(100% - 7px),calc(100% - 7px) 100%,0 100%,0 7px);
 opacity:0;transition:opacity .35s,transform .25s;will-change:transform,opacity}
.m3n.on{opacity:1}
.m3n b{color:var(--nc,#00f0ff)}
#m3Story{position:absolute;left:8px;right:8px;bottom:8px;max-height:44%;padding:10px 12px;border:1px solid rgba(255,43,214,.55);background:rgba(10,6,22,.93);
 clip-path:polygon(10px 0,100% 0,100% calc(100% - 10px),calc(100% - 10px) 100%,0 100%,0 10px);overflow:hidden;transition:transform .3s,opacity .3s}
#m3Story.ferme{transform:translateY(calc(100% + 12px));opacity:0;pointer-events:none}
#m3Story h5{margin:0 0 4px;font-size:12px;letter-spacing:.14em;color:#ffb000}
#m3Story p{margin:0;font-size:12.5px;line-height:1.5;color:#e0e2ff;overflow-y:auto;max-height:9.2em}
#m3Story .nb{float:right;font-size:10px;color:#8a8fb8}
#m3Rouvrir{position:absolute;right:10px;bottom:10px;display:none;padding:7px 11px;font-size:12px;border:1px solid var(--mg);color:var(--mg);background:rgba(10,6,22,.9);border-radius:6px}
#m3Rouvrir.on{display:block}
#m3Err{position:absolute;left:10px;right:10px;top:10px;padding:8px 10px;font-size:12px;color:#ff5d7a;background:rgba(40,8,16,.92);border:1px solid #ff3b5c;display:none}
#m3Err.on{display:block}
#m3Ctl{flex:none;padding:8px 8px 10px;border-top:1px solid rgba(255,176,0,.45);background:linear-gradient(180deg,#0c0818,#07060f)}
.m3r{display:flex;align-items:center;gap:6px;margin-bottom:6px}
.m3r:last-child{margin:0}
.m3b{flex:none;min-width:38px;height:38px;padding:0 9px;display:grid;place-items:center;font:700 14px ui-monospace,monospace;color:#00f0ff;border:1px solid #00f0ff;background:rgba(0,240,255,.08);border-radius:6px;touch-action:manipulation}
.m3b:active{background:rgba(0,240,255,.3);transform:scale(.94)}
.m3b.act{background:rgba(255,43,214,.25);border-color:#ff2bd6;color:#fff}
.m3b.gros{min-width:52px;height:42px;font-size:18px;color:#06130b;background:linear-gradient(135deg,#39ff88,#14c46a);border-color:#39ff88}
#m3Temps{flex:1;min-width:0;height:34px;margin:0}
.m3t{flex:none;font-size:10px;color:#8a8fb8;min-width:58px;text-align:right}
.m3v{flex:none;font-size:12px;color:#ffb000;min-width:44px;text-align:center;font-weight:800}
#m3Zoom{flex:1;min-width:0;height:30px;margin:0}
.m3feuille{position:absolute;left:0;right:0;bottom:0;z-index:10;max-height:78%;overflow-y:auto;padding:14px;border-top:2px solid var(--cy);background:linear-gradient(180deg,#130a24,#07060f);
 transform:translateY(105%);transition:transform .28s cubic-bezier(.2,.9,.3,1);box-shadow:0 -10px 40px rgba(0,0,0,.6)}
.m3feuille.on{transform:none}
.m3feuille h4{margin:0 0 10px;font-size:12px;letter-spacing:.22em;color:var(--mg)}
.m3feuille .fl input{font-size:15px;padding:12px}
.m3opt{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px}
.m3ok{display:block;width:100%;padding:14px;margin-top:6px;text-align:center;font:800 14px ui-monospace,monospace;letter-spacing:.14em;color:#06130b;background:linear-gradient(135deg,#39ff88,#14c46a);border:1px solid #39ff88;border-radius:6px}
.m3sw{display:flex;justify-content:space-between;align-items:center;padding:8px 0;border-bottom:1px dashed rgba(255,255,255,.1);font-size:13px}
"""

HTML = r"""
<div id="m3d" class="cadre"><div class="int">
  <div class="tete"><div class="bt" onclick="M3D.fermer()">‹</div><div class="t" id="m3Titre">LABO 3D</div>
    <div class="bt" onclick="M3D.feuille('m3Edit')">✏️</div><div class="bt" onclick="M3D.feuille('m3Reg')">⚙</div></div>
  <div id="m3Zone">
    <canvas id="m3cv"></canvas><svg id="m3Leaders"></svg><div id="m3Notes"></div>
    <div id="m3Err"></div>
    <div id="m3Story"><span class="nb" id="m3Nb"></span><h5 id="m3SH"></h5><p id="m3SP"></p></div>
    <div id="m3Rouvrir" onclick="M3D.story(true)">💬 Explications</div>
    <div class="m3feuille" id="m3Edit"><h4>ÉCRIS CE QUE TU VEUX VOIR</h4><div id="m3Champs"></div>
      <div id="m3EMsg" class="msg-form" style="min-height:18px;font-size:12px;color:#ff5d7a"></div><div class="m3ok" onclick="M3D.visualiser()">▶ VISUALISER EN 3D</div>
      <div class="pgnote" style="margin-top:10px;font-size:11px">Opérateurs : + − * / ^ ( ) ! — fonctions : sin cos tan asin acos atan sinh cosh tanh exp ln log sqrt abs floor ceil round sign cbrt min max — constantes : pi, e — variables : x, y, n.</div></div>
    <div class="m3feuille" id="m3Reg"><h4>RÉGLAGES DE L'AFFICHAGE</h4><div id="m3Opts"></div></div>
  </div>
  <div id="m3Ctl">
    <div class="m3r"><div class="m3b" onclick="M3D.pas(-1)">⏮</div><div class="m3b gros" id="m3Play" onclick="M3D.lecture()">⏸</div><div class="m3b" onclick="M3D.pas(1)">⏭</div>
      <div class="m3b" onclick="M3D.rejouer()">↻</div><input id="m3Temps" type="range" min="0" max="1000" value="0" oninput="M3D.curseur(this.value)"><span class="m3t" id="m3T">0 / 0 s</span></div>
    <div class="m3r"><div class="m3b" id="m3Vit" onclick="M3D.vitesse()">×1</div><div class="m3b" onclick="M3D.zoomPas(-1)">−</div>
      <input id="m3Zoom" type="range" min="0.4" max="8" step="0.05" value="1" oninput="M3D.zoomVal(this.value)"><div class="m3b" onclick="M3D.zoomPas(1)">+</div>
      <span class="m3v" id="m3ZV">×1.0</span><div class="m3b" id="m3Rot" onclick="M3D.rotation()">⟳</div><div class="m3b" id="m3Vue" onclick="M3D.vue()">3D</div></div>
  </div>
</div></div>
"""

JS = r"""
var M3D=(function(){
  /* ============================ analyseur d'expressions (variables x, y, n, t, k) ============================ */
  var FN={sin:Math.sin,cos:Math.cos,tan:Math.tan,asin:Math.asin,acos:Math.acos,atan:Math.atan,sinh:Math.sinh,cosh:Math.cosh,tanh:Math.tanh,
    exp:Math.exp,ln:Math.log,log:Math.log10,sqrt:Math.sqrt,abs:Math.abs,floor:Math.floor,ceil:Math.ceil,round:Math.round,sign:Math.sign,cbrt:Math.cbrt,
    min:Math.min,max:Math.max,pow:Math.pow,atan2:Math.atan2};
  var VARS={x:1,y:1,n:1,t:1,k:1};
  function fact(v){if(v<0||v!==Math.floor(v)||v>170)return NaN;var r=1;for(var i=2;i<=v;i++)r*=i;return r;}
  function compiler(src){
    var s=String(src).replace(/×/g,'*').replace(/÷/g,'/').replace(/[−–]/g,'-').replace(/π/g,'pi').replace(/√/g,'sqrt').replace(/\s+/g,'').replace(/(\d),(\d)/g,'$1.$2').replace(/;/g,',');
    if(!s)throw new Error('Expression vide');
    var T=[],i=0,m;
    while(i<s.length){var r=s.slice(i);
      if((m=/^(\d+\.?\d*|\.\d+)(E[+-]?\d+)?/.exec(r))){T.push({t:'n',v:parseFloat(m[0])});i+=m[0].length;}
      else if((m=/^[a-zA-Z][a-zA-Z0-9]*/.exec(r))){T.push({t:'i',v:m[0]});i+=m[0].length;}
      else if('+-*/^(),!'.indexOf(r[0])>=0){T.push({t:r[0]});i++;}
      else throw new Error('Symbole inconnu : '+r[0]);}
    var p=0;
    function pk(){return T[p];}
    function eat(x){if(!T[p]||T[p].t!==x)throw new Error('Il manque « '+x+' »');return T[p++];}
    function expr(){var a=terme();while(pk()&&(pk().t==='+'||pk().t==='-')){var o=T[p++].t,b=terme();a=(function(a,b,o){return o==='+'?function(e){return a(e)+b(e);}:function(e){return a(e)-b(e);};})(a,b,o);}return a;}
    function debut(){var k=pk();return k&&(k.t==='n'||k.t==='i'||k.t==='(');}
    function terme(){var a=unaire();while(pk()){
      if(pk().t==='*'||pk().t==='/'){var o=T[p++].t,b=unaire();a=(function(a,b,o){return o==='*'?function(e){return a(e)*b(e);}:function(e){return a(e)/b(e);};})(a,b,o);}
      else if(debut()){var c=unaire();a=(function(a,c){return function(e){return a(e)*c(e);};})(a,c);}
      else break;}return a;}
    function unaire(){if(pk()&&pk().t==='-'){p++;var a=unaire();return function(e){return -a(e);};}if(pk()&&pk().t==='+'){p++;return unaire();}return puiss();}
    function puiss(){var b=poste();if(pk()&&pk().t==='^'){p++;var e2=unaire();return function(e){return Math.pow(b(e),e2(e));};}return b;}
    function poste(){var a=prim();while(pk()&&pk().t==='!'){p++;a=(function(a){return function(e){return fact(a(e));};})(a);}return a;}
    function prim(){var k=pk();if(!k)throw new Error('Expression incomplète');
      if(k.t==='n'){p++;var v=k.v;return function(){return v;};}
      if(k.t==='('){p++;var a=expr();eat(')');return a;}
      if(k.t==='i'){p++;var nom=k.v;
        if(pk()&&pk().t==='('){p++;var args=[expr()];while(pk()&&pk().t===','){p++;args.push(expr());}eat(')');var f=FN[nom];if(!f)throw new Error('Fonction inconnue : '+nom);
          return function(e){return f.apply(null,args.map(function(g){return g(e);}));};}
        if(nom==='pi'){return function(){return Math.PI;};}
        if(nom==='e'){return function(){return Math.E;};}
        if(VARS[nom]){return function(e){return e[nom];};}
        throw new Error('Inconnu : '+nom+' (variables autorisées : x, y, n)');}
      throw new Error('Syntaxe incorrecte');}
    var f=expr();if(p<T.length)throw new Error('Symbole en trop : '+(T[p].t==='n'?T[p].v:T[p].v||T[p].t));
    return f;
  }
  function F1(f){return function(x){return f({x:x});};}
  function F2(f){return function(x,y){return f({x:x,y:y});};}
  function Fn(f){return function(n){return f({n:n});};}
  function num(src){var f=compiler(src);var v=f({});if(!isFinite(v))throw new Error('Nombre invalide : '+src);return v;}

  /* ============================ outils numériques ============================ */
  function cl(v,a,b){return Math.max(a,Math.min(b,v));}
  function ease(t){t=cl(t,0,1);return t*t*(3-2*t);}
  function lerp(a,b,t){return a+(b-a)*t;}
  function fmt(v){if(!isFinite(v))return '∞';var a=Math.abs(v);if(a!==0&&(a>=1e6||a<1e-4))return v.toExponential(2);return String(Math.round(v*1000)/1000);}
  function deriv(f,x){var h=1e-5*(1+Math.abs(x));return (f(x+h)-f(x-h))/(2*h);}
  function simpson(f,a,b,N){N=N||200;if(N%2)N++;var h=(b-a)/N,s=f(a)+f(b);for(var i=1;i<N;i++)s+=f(a+i*h)*(i%2?4:2);return s*h/3;}
  function bornes(f,a,b){var mn=1e18,mx=-1e18,N=240;for(var i=0;i<=N;i++){var v=f(a+(b-a)*i/N);if(isFinite(v)&&Math.abs(v)<1e6){if(v<mn)mn=v;if(v>mx)mx=v;}}
    if(mn>mx){mn=-1;mx=1;}if(mx-mn<1e-9){mn-=1;mx+=1;}var m=(mx-mn)*0.12;return [mn-m,mx+m];}
  function uni(r1,r2){return [Math.min(r1[0],r2[0]),Math.max(r1[1],r2[1])];}
  function racines(g,a,b){var out=[],N=600,pv=g(a),px=a;for(var i=1;i<=N;i++){var x=a+(b-a)*i/N,v=g(x);
    if(isFinite(pv)&&isFinite(v)&&pv*v<0){var lo=px,hi=x,flo=pv;for(var k=0;k<40;k++){var mi=(lo+hi)/2,fm=g(mi);if(flo*fm<=0)hi=mi;else{lo=mi;flo=fm;}}out.push((lo+hi)/2);}
    pv=v;px=x;}return out.slice(0,6);}

  /* ============================ moteur 3D ============================ */
  var cv,cx,W=300,H=300,dpr=1,raf=null,tmax=0,dernier=0;
  var cam={yaw:-0.7,pitch:0.42,zoom:1,px:0,py:0,auto:false},cible=null;
  var opt={grille:true,axes:true,filaire:false,trace:true,etiq:true,expl:'auto'};
  var T={t:0,playing:true,speed:1},S=null,defs={},valeurs={};
  var prim=[],notes=[],noteEls={},stepIdx=-1,storyOuverte=true,machine=null;
  var COL={cy:'#00f0ff',mg:'#ff2bd6',ok:'#39ff88',or:'#ffb000',vi:'#9d6bff',ro:'#ff3b5c',bl:'#3d8bff',ye:'#ffe94a',bl0:'#e9eaff'};
  var VUES=[['3D',-0.7,0.42],['Face',0,0.02],['Dessus',0,1.45],['Côté',1.5708,0.02]],vueI=0;
  var VITESSES=[0.25,0.5,1,2,4],vitI=2;
  function $(i){return document.getElementById(i);}
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}

  function norm(x,y,z){var b=S.b;return [(x-(b.x[0]+b.x[1])/2)/((b.x[1]-b.x[0])/2||1),(y-(b.y[0]+b.y[1])/2)/((b.y[1]-b.y[0])/2||1),(z-(b.z[0]+b.z[1])/2)/((b.z[1]-b.z[0])/2||1)*(b.zs||1)];}
  function proj(p){
    var cy=Math.cos(cam.yaw),sy=Math.sin(cam.yaw),cp=Math.cos(cam.pitch),sp=Math.sin(cam.pitch);
    var x1=p[0]*cy+p[2]*sy,z1=-p[0]*sy+p[2]*cy,y1=p[1]*cp-z1*sp,z2=p[1]*sp+z1*cp;
    var k=3.4/(3.4+z2*0.9),sc=Math.min(W,H)*0.30*cam.zoom;
    return [W/2+cam.px+x1*sc*k,H*0.46+cam.py-y1*sc*k,z2,k];
  }
  function P3(q){return proj(norm(q[0],q[1],q[2]||0));}
  var g={
    line:function(pts,col,w,al,dash){var pp=pts.map(P3),d=0;pp.forEach(function(q){d+=q[2];});prim.push({k:'l',p:pp,c:col,w:w||1.5,a:al==null?1:al,d:d/pp.length,dash:dash});},
    poly:function(pts,fill,al,stroke){var pp=pts.map(P3),d=0;pp.forEach(function(q){d+=q[2];});prim.push({k:'p',p:pp,f:fill,a:al==null?.3:al,s:stroke,d:d/pp.length});},
    dot:function(q,r,col){var s=P3(q);prim.push({k:'d',p:s,r:r||4,c:col,d:s[2]-0.02});},
    ring:function(q,r,col){var s=P3(q);prim.push({k:'o',p:s,r:r||8,c:col,d:s[2]-0.02});},
    txt:function(q,s,col,size){if(!opt.etiq)return;var p=P3(q);prim.push({k:'t',p:p,s:s,c:col||'#cfd2f5',z:size||11,d:-1e9});},
    ribbon:function(pts,z0,z1,col,al){for(var i=0;i<pts.length-1;i++){var a=pts[i],b=pts[i+1];if(![a[1],b[1]].every(isFinite))continue;g.poly([[a[0],a[1],z0],[b[0],b[1],z0],[b[0],b[1],z1],[a[0],a[1],z1]],col,al==null?.16:al);}},
    box:function(x0,x1,y0,y1,z0,z1,col,al){
      g.poly([[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0]],col,al,col);g.poly([[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]],col,al,col);
      g.poly([[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]],col,al,col);g.poly([[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1]],col,al,col);
      g.poly([[x0,y0,z0],[x0,y1,z0],[x0,y1,z1],[x0,y0,z1]],col,al,col);g.poly([[x1,y0,z0],[x1,y1,z0],[x1,y1,z1],[x1,y0,z1]],col,al,col);},
    courbe:function(f,a,b,n,z,col,w,ylim){var seg=[];function vide(){if(seg.length>1)g.line(seg,col,w||2.2);seg=[];}
      for(var i=0;i<=n;i++){var x=a+(b-a)*i/n,y=f(x);if(!isFinite(y)||(ylim&&Math.abs(y)>ylim)){vide();continue;}seg.push([x,y,z||0]);}vide();},
    note:function(id,txt,q,prio,col){notes.push({id:id,t:txt,q:q,p:prio||1,c:col||COL.cy});}
  };
  function jolie(v){var e=Math.pow(10,Math.floor(Math.log10(v))),f=v/e;return (f<1.5?1:f<3.5?2:f<7.5?5:10)*e;}
  function decor(){
    var b=S.b,i,st,v;
    if(opt.grille){var sx=jolie((b.x[1]-b.x[0])/8),sy=jolie((b.y[1]-b.y[0])/6);
      for(v=Math.ceil(b.x[0]/sx)*sx;v<=b.x[1]+1e-9;v+=sx)g.line([[v,b.y[0],b.z[0]],[v,b.y[0],b.z[1]]],'#2b2650',1,.8);
      for(v=Math.ceil(b.z[0]/jolie((b.z[1]-b.z[0])/4))*jolie((b.z[1]-b.z[0])/4);v<=b.z[1]+1e-9;v+=jolie((b.z[1]-b.z[0])/4))g.line([[b.x[0],b.y[0],v],[b.x[1],b.y[0],v]],'#2b2650',1,.8);
      for(v=Math.ceil(b.y[0]/sy)*sy;v<=b.y[1]+1e-9;v+=sy)g.line([[b.x[0],v,b.z[1]],[b.x[1],v,b.z[1]]],'#241f45',1,.8);
      for(v=Math.ceil(b.x[0]/sx)*sx;v<=b.x[1]+1e-9;v+=sx)g.line([[v,b.y[0],b.z[1]],[v,b.y[1],b.z[1]]],'#241f45',1,.8);}
    if(opt.axes){
      g.line([[b.x[0],b.y[0],b.z[0]],[b.x[1],b.y[0],b.z[0]]],COL.ro,2);g.line([[b.x[0],b.y[0],b.z[0]],[b.x[0],b.y[1],b.z[0]]],COL.ok,2);g.line([[b.x[0],b.y[0],b.z[0]],[b.x[0],b.y[0],b.z[1]]],COL.bl,2);
      g.txt([b.x[1],b.y[0],b.z[0]],'x = '+fmt(b.x[1]),COL.ro);g.txt([b.x[0],b.y[1],b.z[0]],(S.ylab||'y')+' = '+fmt(b.y[1]),COL.ok);g.txt([b.x[0],b.y[0],b.z[1]],(S.zlab||'z'),COL.bl);
      g.txt([b.x[0],b.y[0],b.z[0]],fmt(b.x[0]),'#8a8fb8');
      if(b.y[0]<0&&b.y[1]>0)g.line([[b.x[0],0,(b.z[0]+b.z[1])/2],[b.x[1],0,(b.z[0]+b.z[1])/2]],'#6b6fa0',1,.7,[4,4]);}
  }

  function peindre(){
    var c=cx;c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,W,H);
    prim.sort(function(a,b){return b.d-a.d;});
    for(var i=0;i<prim.length;i++){var q=prim[i];
      if(q.k==='p'){c.globalAlpha=q.a;c.fillStyle=q.f;c.beginPath();c.moveTo(q.p[0][0],q.p[0][1]);for(var j=1;j<q.p.length;j++)c.lineTo(q.p[j][0],q.p[j][1]);c.closePath();c.fill();
        if(opt.filaire||q.s){c.globalAlpha=Math.min(1,q.a+.35);c.strokeStyle=q.s||q.f;c.lineWidth=.8;c.stroke();}}
      else if(q.k==='l'){c.globalAlpha=q.a;c.strokeStyle=q.c;c.lineWidth=q.w;c.lineJoin='round';c.setLineDash(q.dash||[]);c.beginPath();c.moveTo(q.p[0][0],q.p[0][1]);for(var j2=1;j2<q.p.length;j2++)c.lineTo(q.p[j2][0],q.p[j2][1]);c.stroke();c.setLineDash([]);}
      else if(q.k==='d'){c.globalAlpha=1;c.fillStyle=q.c;c.shadowColor=q.c;c.shadowBlur=10;c.beginPath();c.arc(q.p[0],q.p[1],q.r*Math.min(1.6,q.p[3]),0,6.2832);c.fill();c.shadowBlur=0;}
      else if(q.k==='o'){c.globalAlpha=.95;c.strokeStyle=q.c;c.lineWidth=2;c.beginPath();c.arc(q.p[0],q.p[1],q.r,0,6.2832);c.stroke();}
      else if(q.k==='t'){c.globalAlpha=.9;c.fillStyle=q.c;c.font=q.z+'px ui-monospace,monospace';c.fillText(q.s,q.p[0]+4,q.p[1]-4);}
    }
    c.globalAlpha=1;
  }

  /* ---------- bulles d'explication : placées sans chevauchement, supprimées s'il manque de la place ---------- */
  function inter(a,b){return a.x<b.x+b.w+4&&a.x+a.w+4>b.x&&a.y<b.y+b.h+4&&a.y+a.h+4>b.y;}
  function placerNotes(){
    var vus={},placed=[],svg='',zoneStory=null;
    var maxN=opt.expl==='aucune'?0:(opt.expl==='tout'?12:(H<430?2:(H<560?3:5)));
    var st=$('m3Story');if(st&&!st.classList.contains('ferme')){zoneStory={x:st.offsetLeft,y:st.offsetTop,w:st.offsetWidth,h:st.offsetHeight};placed.push(zoneStory);}
    notes.sort(function(a,b){return b.p-a.p;});var nb=0;
    notes.forEach(function(n){
      var el=noteEls[n.id];
      if(!el){el=document.createElement('div');el.className='m3n';$('m3Notes').appendChild(el);noteEls[n.id]=el;el._t='';}
      if(el._t!==n.t){el.innerHTML=n.t;el._t=n.t;el._w=0;}
      el.style.setProperty('--nc',n.c);vus[n.id]=1;
      var s=proj(norm(n.q[0],n.q[1],n.q[2]||0)),w=el.offsetWidth||120,h=el.offsetHeight||30,ok=null,i;
      if(nb<maxN&&s[0]>0&&s[0]<W&&s[1]>0&&s[1]<H){
        var cand=[[12,-h-12],[12,12],[-w-12,-h-12],[-w-12,12],[-w/2,-h-26],[-w/2,26],[14,-h/2]];
        for(i=0;i<cand.length&&!ok;i++){var r={x:s[0]+cand[i][0],y:s[1]+cand[i][1],w:w,h:h};
          if(r.x<4||r.y<4||r.x+w>W-4||r.y+h>H-4)continue;var coll=false;for(var j=0;j<placed.length;j++)if(inter(placed[j],r)){coll=true;break;}
          if(!coll)ok=r;}}
      if(ok){placed.push(ok);nb++;el.style.transform='translate('+Math.round(ok.x)+'px,'+Math.round(ok.y)+'px)';el.classList.add('on');
        svg+='<line x1="'+s[0].toFixed(1)+'" y1="'+s[1].toFixed(1)+'" x2="'+(ok.x+(s[0]<ok.x+ok.w/2?0:ok.w)).toFixed(1)+'" y2="'+(ok.y+(s[1]<ok.y+ok.h/2?0:ok.h)).toFixed(1)+'" stroke="'+n.c+'" stroke-width="1" opacity=".7"/>';}
      else el.classList.remove('on');
    });
    for(var id in noteEls){if(!vus[id]){var e2=noteEls[id];e2.classList.remove('on');if(!e2._rm){e2._rm=setTimeout((function(id,e2){return function(){if(e2.parentNode&&!e2.classList.contains('on')){e2.parentNode.removeChild(e2);delete noteEls[id];}};})(id,e2),600);}}else{var e3=noteEls[id];if(e3._rm){clearTimeout(e3._rm);e3._rm=null;}}}
    $('m3Leaders').innerHTML=svg;
  }

  /* ---------- récit : texte de l'étape en cours ---------- */
  var typ=null;
  function majEtape(){
    if(!S)return;var idx=0;for(var i=0;i<S.steps.length;i++)if(T.t>=S.steps[i].t-1e-6)idx=i;
    if(idx===stepIdx)return;stepIdx=idx;var s=S.steps[idx];
    $('m3SH').textContent=s.titre;$('m3Nb').textContent=(idx+1)+' / '+S.steps.length;
    var p=$('m3SP');if(typ)clearInterval(typ);var txt=s.txt,k=0;p.textContent='';
    typ=setInterval(function(){k+=3;p.textContent=txt.slice(0,k);if(k>=txt.length){clearInterval(typ);typ=null;}},20);
  }
  function ajusterRecit(){
    var petit=H<430,auto=opt.expl==='auto';
    var st=$('m3Story');
    if(opt.expl==='aucune'){st.classList.add('ferme');$('m3Rouvrir').classList.add('on');return;}
    if(auto&&petit&&!storyForcee){st.classList.add('ferme');$('m3Rouvrir').classList.add('on');}
    else if(storyOuverte){st.classList.remove('ferme');$('m3Rouvrir').classList.remove('on');}
  }
  var storyForcee=false;

  /* ---------- boucle ---------- */
  function mesurer(){
    var z=$('m3Zone');if(!z)return;dpr=Math.min(window.devicePixelRatio||1,2.5);
    var w=z.clientWidth,h=z.clientHeight;if(!w||!h)return;
    if(w!==W||h!==H||cv.width!==Math.round(w*dpr)){W=w;H=h;cv.width=Math.round(W*dpr);cv.height=Math.round(H*dpr);}
  }
  function rendre(){
    if(!S)return;mesurer();prim=[];notes=[];
    decor();
    try{S.draw(T.t,g);if(S.erreurDraw){S.erreurDraw=false;$('m3Err').classList.remove('on');}}catch(e){if(!S.erreurDraw){S.erreurDraw=true;$('m3Err').textContent='Impossible de dessiner : '+e.message;$('m3Err').classList.add('on');}}
    peindre();placerNotes();
  }
  function boucle(ts){
    raf=requestAnimationFrame(boucle);
    var dt=Math.min(0.1,(ts-dernier)/1000);dernier=ts;if(!S)return;
    if(T.playing&&T.t<S.dur){T.t=Math.min(S.dur,T.t+dt*T.speed);if(T.t>=S.dur){T.playing=false;$('m3Play').textContent='▶';}}
    if(cam.auto)cam.yaw+=dt*0.35;
    if(cible){var k=Math.min(1,dt*6);cam.yaw=lerp(cam.yaw,cible[0],k);cam.pitch=lerp(cam.pitch,cible[1],k);if(Math.abs(cam.yaw-cible[0])<.01&&Math.abs(cam.pitch-cible[1])<.01){cam.yaw=cible[0];cam.pitch=cible[1];cible=null;}}
    $('m3Temps').value=Math.round(1000*T.t/S.dur);$('m3T').textContent=T.t.toFixed(1)+' / '+S.dur+' s';
    majEtape();ajusterRecit();rendre();
  }

  /* ---------- gestes : rotation (1 doigt), zoom + déplacement (2 doigts), molette, double-tap ---------- */
  function gestes(){
    var pts={},d0=0,z0=1,m0=null,p0=null,dernierTap=0;
    cv.addEventListener('pointerdown',function(e){try{cv.setPointerCapture(e.pointerId);}catch(x){}pts[e.pointerId]=[e.clientX,e.clientY];cam.auto=false;$('m3Rot').classList.remove('act');
      var ids=Object.keys(pts);if(ids.length===2){var a=pts[ids[0]],b=pts[ids[1]];d0=Math.hypot(a[0]-b[0],a[1]-b[1])||1;z0=cam.zoom;m0=[(a[0]+b[0])/2,(a[1]+b[1])/2];p0=[cam.px,cam.py];}
      var now=Date.now();if(ids.length===1){if(now-dernierTap<300){cam.yaw=VUES[0][1];cam.pitch=VUES[0][2];cam.zoom=1;cam.px=0;cam.py=0;majZoom();}dernierTap=now;}});
    cv.addEventListener('pointermove',function(e){var q=pts[e.pointerId];if(!q)return;var ids=Object.keys(pts);
      if(ids.length===1){cam.yaw+=(e.clientX-q[0])*0.008;cam.pitch=cl(cam.pitch+(e.clientY-q[1])*0.008,-1.45,1.45);cible=null;}
      pts[e.pointerId]=[e.clientX,e.clientY];
      if(ids.length===2){var a=pts[ids[0]],b=pts[ids[1]];var d=Math.hypot(a[0]-b[0],a[1]-b[1])||1;cam.zoom=cl(z0*d/d0,0.4,8);var m=[(a[0]+b[0])/2,(a[1]+b[1])/2];cam.px=p0[0]+(m[0]-m0[0]);cam.py=p0[1]+(m[1]-m0[1]);majZoom();}});
    function fin(e){delete pts[e.pointerId];}
    cv.addEventListener('pointerup',fin);cv.addEventListener('pointercancel',fin);
    cv.addEventListener('wheel',function(e){e.preventDefault();cam.zoom=cl(cam.zoom*(e.deltaY<0?1.12:.9),0.4,8);majZoom();},{passive:false});
  }
  function majZoom(){$('m3Zoom').value=cam.zoom;$('m3ZV').textContent='×'+cam.zoom.toFixed(1);}

  /* ---------- scènes ---------- */
  function ajouter(d){defs[d.id]=d;}
  function lancer(id,params){
    var d=defs[id];if(!d)return;
    if(!valeurs[id]){valeurs[id]={};d.champs.forEach(function(c){valeurs[id][c.id]=c.v;});}
    if(params)for(var k in params)valeurs[id][k]=params[k];
    S=null;$('m3Titre').textContent=d.titre.toUpperCase();ouvrirEditeur(d);
    if(!construire(d))return;
    stepIdx=-1;T.t=0;T.playing=true;$('m3Play').textContent='⏸';
    cam.zoom=1;cam.px=0;cam.py=0;cam.auto=false;$('m3Rot').classList.remove('act');vueI=0;$('m3Vue').textContent='3D';majZoom();
    cible=null;cam.yaw=S.cam?S.cam[0]:VUES[0][1];cam.pitch=S.cam?S.cam[1]:VUES[0][2];
    for(var nid in noteEls){if(noteEls[nid].parentNode)noteEls[nid].parentNode.removeChild(noteEls[nid]);delete noteEls[nid];}
    storyOuverte=true;storyForcee=false;
  }
  function construire(d){
    var v=valeurs[d.id],p={};
    try{
      d.champs.forEach(function(c){var val=v[c.id];
        if(c.t==='expr')p[c.id]=compiler(val);else if(c.t==='txt')p[c.id]=String(val).trim();else p[c.id]=num(val);});
      var s=d.build(p);s.def=d;S=s;$('m3Err').classList.remove('on');$('m3EMsg').textContent='';return true;
    }catch(e){$('m3Err').textContent='⚠ '+e.message;$('m3Err').classList.add('on');$('m3EMsg').textContent=e.message;feuille('m3Edit');return false;}
  }
  function ouvrirEditeur(d){
    var v=valeurs[d.id];
    $('m3Champs').innerHTML=d.champs.map(function(c){return '<label class="fl"><span>'+esc(c.l)+'</span><input id="m3f_'+c.id+'" type="text" value="'+esc(v[c.id])+'" autocapitalize="off" autocomplete="off" spellcheck="false"></label>';}).join('<div style="height:8px"></div>')+
      (d.aide?'<div class="pgnote" style="margin-top:10px;font-size:11px">'+esc(d.aide)+'</div>':'');
  }
  function visualiser(){
    var d=S&&S.def||lastDef;if(!d)return;
    d.champs.forEach(function(c){var e=$('m3f_'+c.id);if(e)valeurs[d.id][c.id]=e.value;});
    if(construire(d)){stepIdx=-1;T.t=0;T.playing=true;$('m3Play').textContent='⏸';feuille(null);}
  }
  var lastDef=null;
  function feuille(id){['m3Edit','m3Reg'].forEach(function(f){var e=$(f);if(e)e.classList.toggle('on',f===id&&!e.classList.contains('on'));});}
  function reglages(){
    var o=[['grille','Grille de repère'],['axes','Axes et graduations'],['filaire','Mode filaire (contours des faces)'],['etiq','Étiquettes sur la scène']];
    $('m3Opts').innerHTML=o.map(function(x){return '<div class="m3sw"><span>'+x[1]+'</span><div class="tog'+(opt[x[0]]?' on':'')+'" onclick="M3D.opt(\''+x[0]+'\')"></div></div>';}).join('')+
      '<div class="m3sw" style="display:block"><div style="margin-bottom:8px">Explications dans l\'animation</div><div class="m3opt">'+[['auto','Auto'],['tout','Tout afficher'],['aucune','Masquées']].map(function(x){return '<div class="o'+(opt.expl===x[0]?' on':'')+'" onclick="M3D.expl(\''+x[0]+'\')">'+x[1]+'</div>';}).join('')+'</div>'+
      '<div class="mut" style="font-size:11px">Auto : les bulles qui manquent de place disparaissent d\'elles-mêmes pour laisser la scène lisible.</div></div>'+
      '<div class="m3sw" style="display:block"><div style="margin-bottom:8px">Raccourcis</div><div class="m3opt"><div class="o" onclick="M3D.resetCam()">Recentrer la caméra</div><div class="o" onclick="M3D.story(true,true)">Rouvrir le récit</div></div></div>';
  }

  /* ============================ SCÈNES ============================ */
  var C=COL;
  /* 1. courbe */
  ajouter({id:'courbe',titre:'Ma fonction en 3D',champs:[{id:'f',l:'f(x) =',v:'sin(x)+0.3*x',t:'expr'},{id:'a',l:'x minimum',v:'-6'},{id:'b',l:'x maximum',v:'6'}],
    aide:'Écris n\'importe quelle expression de x : x^2-3*x, exp(-x^2), sin(x)/x, ln(x)…',
    build:function(p){var f=F1(p.f),a=p.a,b=p.b;if(b<=a)throw new Error('x maximum doit être plus grand que x minimum');var yr=bornes(f,a,b),ze=racines(f,a,b),ex=racines(function(x){return deriv(f,x);},a,b);
      var steps=[{t:0,titre:'Le repère',txt:'Un repère 3D : x horizontal (rouge), f(x) vertical (vert) et la profondeur (bleu) qui donne du relief à la courbe. Fais-le tourner avec un doigt.'},
        {t:1.6,titre:'Le tracé',txt:'Le point se déplace de gauche à droite : pour chaque x, la hauteur du point est f(x). Les pointillés projettent le point sur les axes.'},
        {t:6.5,titre:'Les zéros',txt:ze.length?'Là où la courbe coupe l\'axe des x, f(x) = 0 : ce sont les solutions de l\'équation f(x) = 0.':'La courbe ne coupe pas l\'axe des x sur cet intervalle : pas de zéro ici.'},
        {t:9,titre:'Les extremums',txt:ex.length?'Aux sommets et aux creux, la tangente est horizontale : la dérivée s\'annule. Ce sont les maximums et minimums locaux.':'Pas d\'extremum local sur cet intervalle : la fonction est monotone.'},
        {t:12,titre:'À toi de jouer',txt:'Zoome, tourne, change la formule avec ✏️ : la scène se redessine aussitôt.'}];
      return {b:{x:[a,b],y:yr,z:[-1,1],zs:0.45},ylab:'f(x)',zlab:'profondeur',dur:14,steps:steps,draw:function(t,g){
        var pr=ease(t/6),xe=a+(b-a)*pr,pts=[],n=200;for(var i=0;i<=n;i++){var x=a+(xe-a)*i/n;pts.push([x,f(x)]);}
        g.ribbon(pts,-0.45,0.45,C.cy,0.16);g.courbe(f,a,xe,n,0,C.cy,2.6,1e5);
        var y=f(xe);if(isFinite(y)){g.dot([xe,y,0],5,C.mg);if(t<7){g.line([[xe,yr[0],0],[xe,y,0]],C.mg,1,.7,[3,4]);g.line([[a,y,0],[xe,y,0]],C.mg,1,.7,[3,4]);g.note('pt','<b>x</b> = '+fmt(xe)+'<br><b>f(x)</b> = '+fmt(y),[xe,y,0],5,C.mg);}}
        if(t>6.5)ze.forEach(function(z,i){if(t>6.5+i*.35){g.ring([z,0,0],9,C.or);g.note('z'+i,'Zéro : <b>f('+fmt(z)+') = 0</b>',[z,0,0],4,C.or);}});
        if(t>9)ex.slice(0,4).forEach(function(z,i){if(t>9+i*.4){var yy=f(z),h2=deriv(function(u){return deriv(f,u);},z);g.ring([z,yy,0],9,h2<0?C.ok:C.ro);g.note('e'+i,(h2<0?'Maximum':'Minimum')+' local<br><b>('+fmt(z)+' ; '+fmt(yy)+')</b>',[z,yy,0],3,h2<0?C.ok:C.ro);}});
      }};}});
  /* 2. surface z = f(x,y) */
  ajouter({id:'surface',titre:'Surface z = f(x, y)',champs:[{id:'f',l:'f(x, y) =',v:'sin(x)*cos(y)',t:'expr'},{id:'r',l:'domaine : x et y entre −r et r',v:'3'}],
    aide:'Exemples : x^2+y^2, sin(sqrt(x^2+y^2)), x*y, exp(-(x^2+y^2)), cos(x)*sin(y).',
    build:function(p){var f=F2(p.f),r=Math.abs(p.r)||3,n=30,Z=[],mn=1e18,mx=-1e18,i,j;
      for(i=0;i<=n;i++){Z[i]=[];for(j=0;j<=n;j++){var v=f(-r+2*r*i/n,-r+2*r*j/n);if(!isFinite(v)||Math.abs(v)>1e5)v=0;Z[i][j]=v;if(v<mn)mn=v;if(v>mx)mx=v;}}
      if(mx-mn<1e-9){mn-=1;mx+=1;}
      var steps=[{t:0,titre:'Le domaine',txt:'Chaque point (x, y) du plan reçoit une hauteur z = f(x, y). Le sol en grille est le domaine, la hauteur est la valeur de la fonction.'},
        {t:1.5,titre:'La surface se construit',txt:'La nappe apparaît depuis le centre. Les couleurs chaudes sont les hauteurs élevées, les froides les creux.'},
        {t:6.5,titre:'Une coupe qui balaie',txt:'Un plan vertical y = constante traverse la surface. L\'intersection est une courbe ordinaire : f(x, y₀) en fonction de x.'},
        {t:11,titre:'La pente partielle',txt:'La pente de cette coupe en un point est la dérivée partielle ∂f/∂x : on dérive en gardant y fixe.'}];
      function col(v){var u=cl((v-mn)/(mx-mn),0,1);return 'hsl('+Math.round(240-u*240)+',90%,'+Math.round(45+u*12)+'%)';}
      return {b:{x:[-r,r],y:[mn,mx],z:[-r,r],zs:1},ylab:'z',zlab:'y',dur:15,steps:steps,draw:function(t,g){
        var rev=ease(t/6)*r*1.45;
        for(i=0;i<n;i++)for(j=0;j<n;j++){var x0=-r+2*r*i/n,y0=-r+2*r*j/n,dx=2*r/n;if(Math.hypot(x0+dx/2,y0+dx/2)>rev)continue;
          g.poly([[x0,Z[i][j],y0],[x0+dx,Z[i+1][j],y0],[x0+dx,Z[i+1][j+1],y0+dx],[x0,Z[i][j+1],y0+dx]],col((Z[i][j]+Z[i+1][j+1])/2),.82,'rgba(255,255,255,.12)');}
        if(t>6.5){var y0=-r+2*r*cl((t-6.5)/8,0,1);g.poly([[-r,mn,y0],[r,mn,y0],[r,mx,y0],[-r,mx,y0]],C.cy,.12,C.cy);
          var pts=[];for(var k=0;k<=80;k++){var x=-r+2*r*k/80;pts.push([x,f(x,y0),y0]);}g.line(pts,C.bl0,3);
          g.note('cp','Coupe <b>y = '+fmt(y0)+'</b>',[0,f(0,y0),y0],4,C.cy);
          if(t>11){var xc=-r+2*r*cl((t-11)/3.5,0,1)*0.9,h=1e-4,sl=(f(xc+h,y0)-f(xc-h,y0))/(2*h),yc=f(xc,y0);g.dot([xc,yc,y0],5,C.or);
            g.line([[xc-0.6,yc-0.6*sl,y0],[xc+0.6,yc+0.6*sl,y0]],C.or,2.5);g.note('pp','∂f/∂x = <b>'+fmt(sl)+'</b><br>pente de la coupe',[xc,yc,y0],5,C.or);}}
      }};}});
  /* 3. dérivée */
  ajouter({id:'derivee',titre:'La dérivée en 3D',champs:[{id:'f',l:'f(x) =',v:'x^3/3-x',t:'expr'},{id:'a',l:'x minimum',v:'-2.5'},{id:'b',l:'x maximum',v:'2.5'}],
    aide:'f est tracée au premier plan, sa dérivée f\' juste derrière. Essaie sin(x), x^2, exp(x)…',
    build:function(p){var f=F1(p.f),df=function(x){return deriv(f,x);},a=p.a,b=p.b;if(b<=a)throw new Error('x maximum doit dépasser x minimum');
      var yr=uni(bornes(f,a,b),bornes(df,a,b)),x0=a+0.4*(b-a),H0=(b-a)*0.6;
      var steps=[{t:0,titre:'Le taux d\'accroissement',txt:'On relie deux points de la courbe : x₀ et x₀+h. La pente de cette sécante, Δy/Δx, mesure la variation moyenne de f entre ces deux points.'},
        {t:1.5,titre:'On rapproche les points',txt:'Quand h diminue, le deuxième point glisse vers le premier et la sécante pivote…'},
        {t:4,titre:'La sécante devient tangente',txt:'À la limite h → 0 la sécante est la tangente : sa pente est le nombre dérivé f\'(x₀).'},
        {t:5.5,titre:'La dérivée, fonction par fonction',txt:'On fait glisser la tangente le long de la courbe. À chaque x, sa pente est reportée sur le plan du fond : cela dessine la fonction dérivée f\'.'},
        {t:11.5,titre:'Lire f\' pour comprendre f',txt:'f\' > 0 : f monte. f\' < 0 : f descend. f\' = 0 : tangente horizontale, c\'est là que se trouvent les sommets et les creux.'}];
      return {b:{x:[a,b],y:yr,z:[-0.4,1.5],zs:0.8},ylab:'f et f\'',zlab:'plan de f\' →',dur:15,steps:steps,draw:function(t,g){
        g.courbe(f,a,b,200,0,C.cy,2.6,1e5);g.ribbon((function(){var o=[];for(var i=0;i<=120;i++){var x=a+(b-a)*i/120;o.push([x,f(x)]);}return o;})(),-0.3,0.3,C.cy,0.1);
        g.line([[a,yr[0],1.1],[b,yr[0],1.1],[b,yr[1],1.1],[a,yr[1],1.1],[a,yr[0],1.1]],'#4a4780',1,.6);
        if(t<5.5){var h=H0*Math.pow(1e-3/H0,ease((t-1.5)/2.5)),x1=x0+(t<1.5?H0:h),y0=f(x0),y1=f(x1),sl=(y1-y0)/(x1-x0);
          var L=(b-a)*0.5;g.line([[x0-L,y0-sl*L,0],[x0+L,y0+sl*L,0]],C.mg,2.4);g.dot([x0,y0,0],5,C.or);g.dot([x1,y1,0],5,C.mg);
          g.line([[x0,y0,0],[x1,y0,0],[x1,y1,0]],C.or,1.2,.8,[3,3]);
          g.note('sec','Taux d\'accroissement<br><b>Δy/Δx = '+fmt(sl)+'</b>',[x1,y1,0],5,C.mg);g.note('h','h = <b>'+(t<1.5?fmt(H0):h.toExponential(1))+'</b>',[(x0+x1)/2,y0,0],3,C.or);
          if(t>4){var d0=df(x0);g.line([[x0-L,y0-d0*L,0],[x0+L,y0+d0*L,0]],C.ok,2.6);g.note('tg','Tangente : <b>f\'(x₀) = '+fmt(d0)+'</b>',[x0+L*0.6,y0+d0*L*0.6,0],6,C.ok);}}
        else{var u=ease((t-5.5)/6),xs=lerp(a+0.04*(b-a),b-0.04*(b-a),cl(u,0,1)),ys=f(xs),ds=df(xs),L2=(b-a)*0.18,col=ds>=0?C.ok:C.ro;
          g.line([[xs-L2,ys-ds*L2,0],[xs+L2,ys+ds*L2,0]],col,3);g.dot([xs,ys,0],5,col);
          var pts=[];for(var i=0;i<=160;i++){var xx=a+(xs-a)*i/160;pts.push([xx,df(xx),1.1]);}g.line(pts,C.or,2.6);
          g.dot([xs,ds,1.1],5,C.or);g.line([[xs,ys,0],[xs,ds,1.1]],'#8a8fb8',1,.6,[2,4]);
          g.note('t2','Pente de la tangente<br><b>f\'('+fmt(xs)+') = '+fmt(ds)+'</b>',[xs,ys,0],6,col);
          g.note('s2',Math.abs(ds)<0.05?'Tangente <b>horizontale</b> : sommet ou creux':(ds>0?'f\' > 0 : <b>f monte</b>':'f\' < 0 : <b>f descend</b>'),[xs,ds,1.1],4,C.or);}
        g.note('lf','plan de <b>f(x)</b>',[a,f(a),0],2,C.cy);g.note('ld','plan de <b>f\'(x)</b>',[a,df(a),1.1],2,C.or);
      }};}});
  /* 4. intégrale de Riemann */
  ajouter({id:'riemann',titre:'Sommes de Riemann',champs:[{id:'f',l:'f(x) =',v:'x^2/2+1',t:'expr'},{id:'a',l:'borne a',v:'0'},{id:'b',l:'borne b',v:'4'}],
    aide:'Les rectangles se multiplient : leur aire totale tend vers l\'intégrale. Fonctions négatives acceptées.',
    build:function(p){var f=F1(p.f),a=p.a,b=p.b;if(b<=a)throw new Error('b doit être plus grand que a');var yr=bornes(f,a,b);yr=[Math.min(yr[0],0),Math.max(yr[1],0)];var I=simpson(f,a,b,400);var ns=[4,8,16,32,64,128];
      var steps=[{t:0,titre:'Mesurer une aire',txt:'Comment mesurer l\'aire sous une courbe ? On la découpe en rectangles dont on sait calculer l\'aire : base × hauteur.'},
        {t:2.2,titre:'Plus de rectangles',txt:'En doublant le nombre de rectangles, la base devient plus fine et l\'escalier épouse mieux la courbe.'},
        {t:8.8,titre:'À la limite',txt:'Quand n tend vers l\'infini, la somme des rectangles converge vers l\'intégrale ∫ f(x)dx : c\'est la définition de l\'intégrale.'},
        {t:13.2,titre:'Le résultat',txt:'La valeur exacte (calculée par la méthode de Simpson) est affichée : l\'écart avec la somme de rectangles devient minuscule.'}];
      return {b:{x:[a,b],y:yr,z:[-1,1],zs:0.45},ylab:'f(x)',zlab:'',dur:15,steps:steps,draw:function(t,g){
        var k=Math.min(ns.length-1,Math.floor(t/2.2)),n=ns[k],dx=(b-a)/n,S0=0;
        for(var i=0;i<n;i++){var xm=a+(i+0.5)*dx,h=f(xm);if(!isFinite(h))continue;S0+=h*dx;g.box(a+i*dx,a+(i+1)*dx,0,h,-0.4,0.4,h>=0?C.cy:C.ro,0.2);}
        g.courbe(f,a,b,220,0,C.or,3,1e5);
        g.note('n','<b>n = '+n+'</b> rectangles<br>somme = <b>'+fmt(S0)+'</b>',[a+(b-a)*0.5,f(a+(b-a)*0.5),0],5,C.cy);
        if(t>13.2){g.note('I','∫ f(x)dx = <b>'+fmt(I)+'</b><br>écart : '+fmt(Math.abs(I-S0)),[b,0,0],6,C.ok);g.ring([b,0,0],8,C.ok);}
      }};}});
  /* 5. solide de révolution */
  ajouter({id:'revolution',titre:'Solide de révolution',champs:[{id:'f',l:'rayon f(x) =',v:'sqrt(x)+0.3',t:'expr'},{id:'a',l:'x minimum',v:'0'},{id:'b',l:'x maximum',v:'4'}],
    aide:'On fait tourner la courbe y = |f(x)| autour de l\'axe des x. Essaie 2, x, sqrt(4-x^2)…',
    build:function(p){var f0=F1(p.f),f=function(x){return Math.abs(f0(x));},a=p.a,b=p.b;if(b<=a)throw new Error('x maximum doit dépasser x minimum');var m=Math.max(bornes(f,a,b)[1],0.5),V=Math.PI*simpson(function(x){var v=f(x);return v*v;},a,b,400);
      var steps=[{t:0,titre:'La courbe génératrice',txt:'On part de la courbe y = |f(x)| au-dessus de l\'axe des x.'},
        {t:1.5,titre:'Rotation à 360°',txt:'En la faisant tourner autour de l\'axe des x, chaque point dessine un cercle : la courbe engendre une surface en 3D.'},
        {t:7.5,titre:'Découpage en disques',txt:'On coupe le solide en tranches très fines : chaque tranche est un disque de rayon f(x) et d\'aire π·f(x)².'},
        {t:11,titre:'Le volume',txt:'En additionnant tous les disques, V = π∫ f(x)² dx. C\'est une intégrale : on peut la calculer.'}];
      return {b:{x:[a,b],y:[-m*1.1,m*1.1],z:[-m*1.1,m*1.1],zs:1},ylab:'rayon',zlab:'',dur:14,steps:steps,draw:function(t,g){
        var ang=ease((t-1.5)/5.5)*Math.PI*2,nx=44,na=40;
        g.courbe(f,a,b,120,0,C.or,3.2,1e5);
        if(t>1.5){for(var i=0;i<nx;i++){var x0=a+(b-a)*i/nx,x1=a+(b-a)*(i+1)/nx,r0=f(x0),r1=f(x1);
          for(var j=0;j<na;j++){var q0=2*Math.PI*j/na,q1=2*Math.PI*(j+1)/na;if(q1>ang+0.01)break;
            g.poly([[x0,r0*Math.cos(q0),r0*Math.sin(q0)],[x1,r1*Math.cos(q0),r1*Math.sin(q0)],[x1,r1*Math.cos(q1),r1*Math.sin(q1)],[x0,r0*Math.cos(q1),r0*Math.sin(q1)]],'hsl('+Math.round(180+60*(i/nx))+',90%,55%)',.55,'rgba(255,255,255,.1)');}}}
        if(t>7.5){var xd=lerp(a,b,ease((t-7.5)/5)),rd=f(xd),pts=[];for(var k=0;k<=48;k++){var q=2*Math.PI*k/48;pts.push([xd,rd*Math.cos(q),rd*Math.sin(q)]);}
          g.poly(pts,C.mg,.35,C.mg);g.note('d','Disque en x = '+fmt(xd)+'<br>aire = π·f² = <b>'+fmt(Math.PI*rd*rd)+'</b>',[xd,rd,0],5,C.mg);}
        if(t>11)g.note('V','V = π∫f(x)²dx<br><b>≈ '+fmt(V)+'</b>',[(a+b)/2,m*0.9,0],6,C.ok);
      }};}});
  /* 6. suite : limite */
  ajouter({id:'suite',titre:'Suite et limite',champs:[{id:'u',l:'u(n) =',v:'(1+1/n)^n',t:'expr'},{id:'N',l:'nombre de termes',v:'40'},{id:'eps',l:'tolérance ε',v:'0.05'}],
    aide:'Exemples : 1/n, (-1)^n/n, 2^n, n/(n+1), (1+1/n)^n, sin(n)/n. n commence à 1.',
    build:function(p){var u=Fn(p.u),N=Math.round(cl(p.N,5,120)),eps=Math.abs(p.eps)||0.05,vals=[],mn=1e18,mx=-1e18,i;
      for(i=1;i<=N;i++){var v=u(i);vals.push(isFinite(v)&&Math.abs(v)<1e8?v:NaN);if(isFinite(v)&&Math.abs(v)<1e8){mn=Math.min(mn,v);mx=Math.max(mx,v);}}
      var last=vals.filter(isFinite).slice(-4),L=last.length?last[last.length-1]:0,conv=last.length>=3&&Math.abs(last[last.length-1]-last[last.length-2])<1e-3*(1+Math.abs(L))&&Math.abs(L)<1e6;
      var N0=0;if(conv){for(i=N;i>=1;i--){if(!isFinite(vals[i-1])||Math.abs(vals[i-1]-L)>=eps){N0=i+1;break;}}if(!N0)N0=1;}
      if(mn>mx){mn=-1;mx=1;}if(conv){mn=Math.min(mn,L-eps);mx=Math.max(mx,L+eps);}var m=(mx-mn)*0.1||1;
      var steps=[{t:0,titre:'Les termes de la suite',txt:'Chaque terme uₙ est un point : n en abscisse, uₙ en hauteur. On les place un par un.'},
        {t:7,titre:conv?'La suite se stabilise':'Pas de limite visible',txt:conv?'Les points se resserrent autour d\'une valeur : la limite L ≈ '+fmt(L)+'.':'Les points ne se rapprochent pas d\'une valeur fixe : la suite diverge ou oscille.'},
        {t:conv?10:99,titre:'La définition de la limite',txt:'Pour toute bande de largeur ε autour de L, il existe un rang N à partir duquel tous les termes restent dans la bande. Ici N = '+N0+'.'}];
      return {b:{x:[0,N+1],y:[mn-m,mx+m],z:[-1,1],zs:0.4},ylab:'uₙ',zlab:'',dur:conv?13:10,steps:steps.filter(function(s){return s.t<90;}),draw:function(t,g){
        var cnt=Math.min(N,Math.floor(N*ease(t/7))+1);
        for(var k=1;k<=cnt;k++){var v=vals[k-1];if(!isFinite(v))continue;var dedans=conv&&Math.abs(v-L)<eps;g.line([[k,0,0],[k,v,0]],'#3a3470',1,.8);g.dot([k,v,0],3.4,dedans&&t>10?C.ok:C.cy);}
        var pts=[];for(k=1;k<=cnt;k++)if(isFinite(vals[k-1]))pts.push([k,vals[k-1],0]);if(pts.length>1)g.line(pts,C.cy,1.2,.6);
        if(cnt>0&&isFinite(vals[cnt-1]))g.note('k','n = <b>'+cnt+'</b><br>uₙ = <b>'+fmt(vals[cnt-1])+'</b>',[cnt,vals[cnt-1],0],5,C.cy);
        if(conv&&t>7){var al=cl((t-7)/1.5,0,1);g.line([[0,L,0],[N+1,L,0]],C.or,2,al,[6,4]);g.note('L','Limite <b>L ≈ '+fmt(L)+'</b>',[N*0.75,L,0],5,C.or);}
        if(conv&&t>10){g.poly([[0,L-eps,-0.7],[N+1,L-eps,-0.7],[N+1,L+eps,-0.7],[0,L+eps,-0.7]],C.ok,.14,C.ok);g.poly([[0,L-eps,0.7],[N+1,L-eps,0.7],[N+1,L+eps,0.7],[0,L+eps,0.7]],C.ok,.14,C.ok);
          g.poly([[N0,L-eps,-0.7],[N0,L+eps,-0.7],[N0,L+eps,0.7],[N0,L-eps,0.7]],C.ye,.3,C.ye);g.note('N0','Dès <b>n = '+N0+'</b> tous les termes<br>sont à moins de ε = '+fmt(eps)+' de L',[N0,L+eps,0.7],6,C.ye);}
      }};}});
  /* 7. suite récurrente : toile d'araignée */
  ajouter({id:'recurrence',titre:'Suite récurrente',champs:[{id:'g',l:'g(x) =  (uₙ₊₁ = g(uₙ))',v:'(x+2/x)/2',t:'expr'},{id:'u0',l:'premier terme u₀',v:'1'},{id:'N',l:'nombre d\'itérations',v:'10'}],
    aide:'Exemples : cos(x), (x+2/x)/2 (→ √2), x/2+1, 2.8*x*(1-x) (suite logistique).',
    build:function(p){var gf=F1(p.g),N=Math.round(cl(p.N,2,40)),u=[p.u0],i;for(i=0;i<N;i++){var v=gf(u[i]);if(!isFinite(v)||Math.abs(v)>1e6)break;u.push(v);}
      var lo=Math.min.apply(null,u),hi=Math.max.apply(null,u),mg=(hi-lo)*0.25||1;lo-=mg;hi+=mg;var fin=u[u.length-1],conv=u.length>4&&Math.abs(u[u.length-1]-u[u.length-2])<1e-4;
      var steps=[{t:0,titre:'Deux courbes',txt:'On trace y = g(x) (cyan) et la droite y = x (violet). Un point fixe est une intersection : g(x) = x.'},
        {t:2.5,titre:'Escalier et toile',txt:'À partir de u₀ : on monte jusqu\'à la courbe pour lire u₁ = g(u₀), on va horizontalement jusqu\'à la droite y = x, et on recommence.'},
        {t:9,titre:conv?'Convergence':'Pas de convergence nette',txt:conv?'La toile se resserre autour du point fixe L ≈ '+fmt(fin)+' : la suite converge vers L.':'La toile ne se resserre pas vers un point : la suite oscille ou diverge.'}];
      return {b:{x:[lo,hi],y:[lo,hi],z:[-1,1],zs:0.35},ylab:'y',zlab:'',dur:13,steps:steps,draw:function(t,g){
        g.courbe(gf,lo,hi,200,0,C.cy,2.6,(hi-lo)*20);g.line([[lo,lo,0],[hi,hi,0]],C.vi,2);g.note('g','y = <b>g(x)</b>',[lo+(hi-lo)*0.85,gf(lo+(hi-lo)*0.85),0],2,C.cy);
        var prog=cl((t-2.5)/6,0,1)*(u.length-1);var k=Math.floor(prog),fr=prog-k;
        for(i=0;i<u.length-1&&i<=k;i++){var a=u[i],b=u[i+1],full=i<k;var f1=full?1:cl(fr*2,0,1),f2=full?1:cl(fr*2-1,0,1);
          g.line([[a,a,0.0],[a,lerp(a,b,f1),0]],C.or,2.2);if(f2>0||full)g.line([[a,b,0],[lerp(a,b,f2),b,0]],C.or,2.2);}
        for(i=0;i<=Math.min(k,u.length-1);i++){g.dot([u[i],u[i],0],3.6,C.mg);if(i<4||i===k)g.txt([u[i],u[i],0],'u'+i,C.mg);}
        if(t>2.5){var ii=Math.min(k,u.length-1);g.note('u','u<sub>'+ii+'</sub> = <b>'+fmt(u[ii])+'</b>',[u[ii],u[ii],0],5,C.mg);}
        if(conv&&t>9){g.ring([fin,fin,0],10,C.ok);g.note('fp','Point fixe <b>L ≈ '+fmt(fin)+'</b><br>g(L) = L',[fin,fin,0],6,C.ok);}
      }};}});
  /* 8. série : sommes partielles */
  ajouter({id:'serie',titre:'Séries : sommes partielles',champs:[{id:'a',l:'terme général aₙ =',v:'1/n^2',t:'expr'},{id:'N',l:'nombre de termes',v:'25'}],
    aide:'Exemples : 1/n^2 (converge vers π²/6), 1/n (diverge), (-1)^n/n, 1/2^n, 1/n!.  n commence à 1.',
    build:function(p){var a=Fn(p.a),N=Math.round(cl(p.N,4,60)),A=[],Sm=[],s=0,i,mn=0,mx=0;
      for(i=1;i<=N;i++){var v=a(i);if(!isFinite(v)||Math.abs(v)>1e6)v=0;A.push(v);s+=v;Sm.push(s);mn=Math.min(mn,s,v);mx=Math.max(mx,s,v);}
      var SN=Sm[N-1],conv=Math.abs(Sm[N-1]-Sm[Math.max(0,N-6)])<0.02*(1+Math.abs(SN))&&Math.abs(A[N-1])<1e-2;if(mx-mn<1e-9){mx+=1;}var m=(mx-mn)*0.12;
      var steps=[{t:0,titre:'Les termes',txt:'Une série additionne les termes aₙ d\'une suite : S = a₁ + a₂ + a₃ + … Les petites colonnes de devant montrent les termes un par un.'},
        {t:1.5,titre:'Les sommes partielles',txt:'Les grandes colonnes sont les sommes partielles Sₙ = a₁ + … + aₙ : chaque colonne ajoute un terme à la précédente.'},
        {t:9,titre:conv?'La série semble converger':'La série semble diverger',txt:conv?'Les sommes partielles se stabilisent près de '+fmt(SN)+' : c\'est (une estimation de) la somme de la série.':'Les sommes partielles continuent de grandir ou d\'osciller : pas de somme finie visible (estimation sur '+N+' termes).'}];
      return {b:{x:[0,N+1],y:[mn-m,mx+m],z:[-1.2,1.2],zs:0.5},ylab:'Sₙ',zlab:'',dur:13,steps:steps,draw:function(t,g){
        var cnt=Math.min(N,Math.floor(N*ease(t/9))+1);
        for(var k=1;k<=cnt;k++){g.box(k-0.32,k+0.32,0,Sm[k-1],-0.25,0.25,C.cy,.45);g.box(k-0.2,k+0.2,0,A[k-1],0.55,0.95,C.or,.6);}
        g.note('S','S<sub>'+cnt+'</sub> = <b>'+fmt(Sm[cnt-1])+'</b>',[cnt,Sm[cnt-1],0],5,C.cy);g.note('a','a<sub>'+cnt+'</sub> = <b>'+fmt(A[cnt-1])+'</b>',[cnt,A[cnt-1],0.75],4,C.or);
        if(t>9&&conv){g.line([[0,SN,0],[N+1,SN,0]],C.ok,2,1,[6,4]);g.note('L','Somme ≈ <b>'+fmt(SN)+'</b>',[N*0.8,SN,0],6,C.ok);}
      }};}});
  /* 9. Taylor */
  var TAY={sin:{t:function(x,j){var k=2*j+1;return Math.pow(-1,j)*Math.pow(x,k)/fact(k);},d:function(j){return 2*j+1;},ex:Math.sin,lab:function(j){var k=2*j+1;return (j%2?'−':'+')+' x'+(k>1?sup(k):'')+(k>1?'/'+fact(k):'');},lim:[-7,7]},
    cos:{t:function(x,j){var k=2*j;return Math.pow(-1,j)*Math.pow(x,k)/fact(k);},d:function(j){return 2*j;},ex:Math.cos,lab:function(j){var k=2*j;return j===0?'1':(j%2?'−':'+')+' x'+sup(k)+'/'+fact(k);},lim:[-7,7]},
    exp:{t:function(x,j){return Math.pow(x,j)/fact(j);},d:function(j){return j;},ex:Math.exp,lab:function(j){return j===0?'1':'+ x'+(j>1?sup(j):'')+'/'+fact(j);},lim:[-4,4]},
    ln:{t:function(x,j){var k=j+1;return Math.pow(-1,j)*Math.pow(x,k)/k;},d:function(j){return j+1;},ex:function(x){return Math.log(1+x);},lab:function(j){var k=j+1;return (j%2?'−':'+')+' x'+(k>1?sup(k):'')+'/'+k;},lim:[-0.95,2.5]},
    geo:{t:function(x,j){return Math.pow(x,j);},d:function(j){return j;},ex:function(x){return 1/(1-x);},lab:function(j){return j===0?'1':'+ x'+(j>1?sup(j):'');},lim:[-2,0.95]},
    atan:{t:function(x,j){var k=2*j+1;return Math.pow(-1,j)*Math.pow(x,k)/k;},d:function(j){return 2*j+1;},ex:Math.atan,lab:function(j){var k=2*j+1;return (j%2?'−':'+')+' x'+(k>1?sup(k):'')+(k>1?'/'+k:'');},lim:[-3,3]}};
  function sup(k){var m={'0':'⁰','1':'¹','2':'²','3':'³','4':'⁴','5':'⁵','6':'⁶','7':'⁷','8':'⁸','9':'⁹'};return String(k).split('').map(function(c){return m[c];}).join('');}
  ajouter({id:'taylor',titre:'Séries de Taylor',champs:[{id:'fn',l:'fonction (sin, cos, exp, ln, geo, atan)',v:'sin',t:'txt'},{id:'N',l:'nombre de termes',v:'6'}],
    aide:'ln = ln(1+x), geo = 1/(1−x). Chaque polynôme de Taylor est tracé à un niveau de profondeur différent.',
    build:function(p){var T0=TAY[p.fn];if(!T0)throw new Error('Choisis : sin, cos, exp, ln, geo ou atan');var N=Math.round(cl(p.N,2,9)),a=T0.lim[0],b=T0.lim[1];
      function P(x,d){var s=0;for(var j=0;j<=d;j++){var v=T0.t(x,j);s+=v;}return s;}
      var ylim=3,steps=[{t:0,titre:'La fonction à approcher',txt:'En bleu clair : la fonction exacte. On va l\'approcher par des polynômes de plus en plus longs.'},
        {t:1.5,titre:'Un terme de plus à chaque étape',txt:'Chaque nouveau terme ajoute un monôme : le polynôme de Taylor colle de mieux en mieux à la courbe autour de 0.'},
        {t:1.5+N*1.7,titre:'Convergence',txt:'Plus on ajoute de termes, plus l\'approximation reste fidèle loin de 0. Les courbes sont empilées en profondeur pour que tu les compares.'}];
      var tit=['sin x','cos x','eˣ','ln(1+x)','1/(1−x)','arctan x'][['sin','cos','exp','ln','geo','atan'].indexOf(p.fn)];
      return {cam:[-1.0,0.3],b:{x:[a,b],y:[-ylim,ylim],z:[-0.2,N*0.35+0.2],zs:1.1},ylab:'y',zlab:'degré →',dur:Math.round(2+N*1.7+3),steps:steps,draw:function(t,g){
        g.courbe(T0.ex,a,b,240,0,C.bl0,3,ylim*1.5);g.note('ex','<b>'+tit+'</b> (exacte)',[b*0.8,cl(T0.ex(b*0.8),-ylim,ylim),0],2,C.bl0);
        var cnt=Math.min(N,Math.floor((t-1.5)/1.7)+1);if(t<1.5)cnt=0;
        for(var d=0;d<cnt;d++){var pf=function(dd){return function(x){return P(x,dd);};}(d),col='hsl('+Math.round(300-d*(260/N))+',95%,60%)';g.courbe(pf,a,b,200,(d+1)*0.35,col,d===cnt-1?3:1.6,ylim*1.3);}
        if(cnt>0){var lab=cnt>3?'… ':'';for(var j=Math.max(0,cnt-3);j<cnt;j++)lab+=(j===0?(T0.lab(0).replace(/^\+\s*/,'')):' '+T0.lab(j));g.note('pol','Polynôme n°'+cnt+'<br><b>'+lab+'</b>',[a+(b-a)*0.12,ylim*0.6,cnt*0.35],6,'hsl('+Math.round(300-(cnt-1)*(260/N))+',95%,60%)');}
      }};}});
  /* 10. Fourier */
  ajouter({id:'fourier',titre:'Série de Fourier',champs:[{id:'N',l:'nombre d\'harmoniques',v:'8'}],
    aide:'On construit un signal en créneaux en additionnant des sinus : sin(x) + sin(3x)/3 + sin(5x)/5 + …',
    build:function(p){var N=Math.round(cl(p.N,2,10)),a=-Math.PI*1.2,b=Math.PI*1.2;
      function Sn(x,n){var s=0;for(var k=0;k<n;k++)s+=Math.sin((2*k+1)*x)/(2*k+1);return 4/Math.PI*s;}
      function carre(x){var u=((x%(2*Math.PI))+2*Math.PI)%(2*Math.PI);return u<Math.PI?1:-1;}
      var steps=[{t:0,titre:'Le signal à fabriquer',txt:'Un signal en créneaux : il vaut +1 puis −1. Impossible avec un seul sinus… mais possible en en additionnant plusieurs.'},
        {t:1.5,titre:'On ajoute des harmoniques',txt:'On additionne sin(x), puis sin(3x)/3, sin(5x)/5… Chaque harmonique affine la forme : les marches se redressent.'},
        {t:1.5+N*1.5,titre:'Le phénomène de Gibbs',txt:'Près des sauts, la somme dépasse toujours d\'environ 9 % la valeur du signal, même avec beaucoup d\'harmoniques : c\'est le phénomène de Gibbs.'}];
      return {cam:[-1.0,0.3],b:{x:[a,b],y:[-1.8,1.8],z:[-0.2,N*0.35+0.2],zs:1.1},ylab:'signal',zlab:'harmoniques →',dur:Math.round(3+N*1.5+3),steps:steps,draw:function(t,g){
        var seg=[];for(var i=0;i<=300;i++){var x=a+(b-a)*i/300;seg.push([x,carre(x),0]);}
        for(i=0;i<seg.length-1;i++)if(seg[i][1]===seg[i+1][1])g.line([seg[i],seg[i+1]],C.bl0,2.6);
        var cnt=t<1.5?0:Math.min(N,Math.floor((t-1.5)/1.5)+1);
        for(var n=1;n<=cnt;n++){var col='hsl('+Math.round(300-(n-1)*(260/N))+',95%,60%)',pf=(function(nn){return function(x){return Sn(x,nn);};})(n);g.courbe(pf,a,b,260,n*0.35,col,n===cnt?3:1.5);}
        if(cnt>0)g.note('n','<b>'+cnt+'</b> harmonique'+(cnt>1?'s':'')+'<br>sin(x)'+(cnt>1?' + sin(3x)/3':'')+(cnt>2?' + …':''),[a+0.4,1.5,cnt*0.35],6,'hsl('+Math.round(300-(cnt-1)*(260/N))+',95%,60%)');
        if(cnt>=Math.min(N,6)&&t>1.5+N*1.5)g.note('gb','Dépassement ≈ <b>9 %</b><br>(Gibbs)',[0.15,Sn(0.15,cnt),cnt*0.35],7,C.ro);
      }};}});
  /* 11. théorème des valeurs intermédiaires */
  ajouter({id:'tvi',titre:'Valeurs intermédiaires',champs:[{id:'f',l:'f(x) =',v:'x^3-2*x+1',t:'expr'},{id:'a',l:'a',v:'-2'},{id:'b',l:'b',v:'2'},{id:'k',l:'valeur k (entre f(a) et f(b))',v:'0.5'}],
    aide:'Si f est continue sur [a, b], elle prend toutes les valeurs comprises entre f(a) et f(b).',
    build:function(p){var f=F1(p.f),a=p.a,b=p.b;if(b<=a)throw new Error('b doit dépasser a');var fa=f(a),fb=f(b),k=p.k,avert='';
      if(!(k>=Math.min(fa,fb)&&k<=Math.max(fa,fb))){k=(fa+fb)/2;avert=' (k n\'était pas entre f(a) et f(b) : il a été remplacé par '+fmt(k)+')';}
      var lo=a,hi=b,it=[],flo=fa-k;for(var i=0;i<9;i++){var mi=(lo+hi)/2,fm=f(mi)-k;it.push({lo:lo,hi:hi,m:mi});if(flo*fm<=0)hi=mi;else{lo=mi;flo=fm;}}var c=(lo+hi)/2;
      var yr=bornes(f,a,b);yr=uni(yr,[k-0.1,k+0.1]);
      var steps=[{t:0,titre:'Les hypothèses',txt:'f est continue sur [a ; b] : sa courbe se trace sans lever le crayon. On connaît f(a) = '+fmt(fa)+' et f(b) = '+fmt(fb)+'.'+avert},
        {t:3,titre:'Le plan horizontal y = k',txt:'Choisissons une valeur k entre f(a) et f(b). Le plan y = k coupe forcément la courbe : c\'est le théorème des valeurs intermédiaires.'},
        {t:5,titre:'La dichotomie',txt:'Pour trouver le point d\'intersection, on coupe l\'intervalle en deux à chaque étape et on garde la moitié où f − k change de signe.'},
        {t:14,titre:'La solution',txt:'Il existe donc c dans [a ; b] tel que f(c) = k. Ici c ≈ '+fmt(c)+'.'}];
      return {b:{x:[a,b],y:yr,z:[-1,1],zs:0.45},ylab:'f(x)',zlab:'',dur:16,steps:steps,draw:function(t,g){
        g.courbe(f,a,b,220,0,C.cy,2.8,1e5);g.dot([a,fa,0],5,C.mg);g.dot([b,fb,0],5,C.mg);g.note('A','A(a ; f(a))<br><b>f(a) = '+fmt(fa)+'</b>',[a,fa,0],4,C.mg);g.note('B','B(b ; f(b))<br><b>f(b) = '+fmt(fb)+'</b>',[b,fb,0],4,C.mg);
        if(t>3){var al=cl((t-3)/1.5,0,1);g.poly([[a,k,-0.8],[b,k,-0.8],[b,k,0.8],[a,k,0.8]],C.or,.2*al,C.or);g.note('k','plan <b>y = k = '+fmt(k)+'</b>',[(a+b)/2,k,0.8],5,C.or);}
        if(t>5){var s=Math.min(it.length-1,Math.floor((t-5)/1.0)),r=it[s];g.poly([[r.lo,yr[0],-0.9],[r.hi,yr[0],-0.9],[r.hi,yr[1],-0.9],[r.lo,yr[1],-0.9]],C.ok,.12,C.ok);
          g.dot([r.m,f(r.m),0],5,C.ye);g.note('it','Étape <b>'+(s+1)+'</b> : [ '+fmt(r.lo)+' ; '+fmt(r.hi)+' ]<br>milieu = '+fmt(r.m),[r.m,f(r.m),0],6,C.ye);}
        if(t>14){g.ring([c,k,0],11,C.ok);g.note('c','<b>c ≈ '+fmt(c)+'</b><br>f(c) = k',[c,k,0],7,C.ok);}
      }};}});
  /* 12. accroissements finis / Rolle */
  ajouter({id:'taf',titre:'Accroissements finis',champs:[{id:'f',l:'f(x) =',v:'x^3-3*x',t:'expr'},{id:'a',l:'a',v:'-1.5'},{id:'b',l:'b',v:'2'}],
    aide:'Si f est dérivable sur ]a ; b[, il existe c tel que f\'(c) = (f(b) − f(a)) / (b − a). Si f(a) = f(b) c\'est le théorème de Rolle.',
    build:function(p){var f=F1(p.f),df=function(x){return deriv(f,x);},a=p.a,b=p.b;if(b<=a)throw new Error('b doit dépasser a');var fa=f(a),fb=f(b),m=(fb-fa)/(b-a);
      var cs=racines(function(x){return df(x)-m;},a,b).filter(function(c){return c>a&&c<b;}).slice(0,3);if(!cs.length)throw new Error('Aucun point trouvé : f doit être dérivable sur ]a ; b[');
      var c0=cs[0],off=f(c0)-(fa+m*(c0-a)),yr=bornes(f,a,b),ro=Math.abs(m)<1e-6;yr=[yr[0]-Math.abs(off),yr[1]+Math.abs(off)];
      var steps=[{t:0,titre:'La sécante',txt:'On relie A(a ; f(a)) et B(b ; f(b)). Sa pente est la variation moyenne de f sur [a ; b] : m = '+fmt(m)+'.'+(ro?' Ici f(a) = f(b) : la pente est nulle, c\'est le cas particulier du théorème de Rolle.':'')},
        {t:3,titre:'Une parallèle qui glisse',txt:'On fait glisser une droite de même pente m, parallèle à la sécante, en la rapprochant de la courbe.'},
        {t:9,titre:'Elle devient tangente',txt:'La droite touche la courbe en un point d\'abscisse c : la tangente en c est parallèle à la sécante, donc f\'(c) = m.'},
        {t:12,titre:'L\'énoncé',txt:'Il existe au moins un réel c dans ]a ; b[ tel que f(b) − f(a) = f\'(c)(b − a).'+(cs.length>1?' Ici il y en a même '+cs.length+'.':'')}];
      return {b:{x:[a,b],y:yr,z:[-1,1],zs:0.45},ylab:'f(x)',zlab:'',dur:15,steps:steps,draw:function(t,g){
        g.courbe(f,a,b,220,0,C.cy,2.8,1e5);var L=(b-a)*0.12;g.dot([a,fa,0],5,C.mg);g.dot([b,fb,0],5,C.mg);
        g.line([[a-L,fa-m*L,0],[b+L,fb+m*L,0]],C.mg,2.2);g.note('s','Sécante AB<br>pente <b>m = '+fmt(m)+'</b>',[(a+b)/2,(fa+fb)/2,0],5,C.mg);
        if(t>3){var o=off*ease((t-3)/6);g.line([[a-L,fa-m*L+o,0.4],[b+L,fb+m*L+o,0.4]],C.or,2.4);g.poly([[a,fa+o,-0.9],[b,fb+o,-0.9],[b,fb+o,0.9],[a,fa+o,0.9]],C.or,.08);
          if(t<9)g.note('par','droite parallèle<br>(même pente m)',[b,fb+m*L+o,0.4],4,C.or);}
        if(t>9){cs.forEach(function(c,i){g.ring([c,f(c),0],10,C.ok);g.line([[c-L,f(c)-m*L,0],[c+L,f(c)+m*L,0]],C.ok,2.6);g.note('c'+i,'<b>c = '+fmt(c)+'</b><br>f\'(c) = '+fmt(df(c))+' = m',[c,f(c),0],6,C.ok);});}
      }};}});
  /* 13. théorème fondamental */
  ajouter({id:'fondamental',titre:'Théorème fondamental',champs:[{id:'f',l:'f(x) =',v:'cos(x)+1',t:'expr'},{id:'a',l:'borne a',v:'0'},{id:'b',l:'borne b',v:'6'}],
    aide:'F(x) = ∫ de a à x de f(t)dt est une primitive de f : sa dérivée est f.',
    build:function(p){var f=F1(p.f),a=p.a,b=p.b;if(b<=a)throw new Error('b doit dépasser a');var n=240,Fa=[0],i;for(i=1;i<=n;i++){var x0=a+(b-a)*(i-1)/n,x1=a+(b-a)*i/n;Fa.push(Fa[i-1]+simpson(f,x0,x1,4));}
      function F(x){var u=(x-a)/(b-a)*n,k=Math.min(n-1,Math.floor(u));return lerp(Fa[k],Fa[k+1],u-k);}
      var yr=uni(uni(bornes(f,a,b),bornes(F,a,b)),[0,0]);
      var steps=[{t:0,titre:'L\'aire sous la courbe',txt:'On balaie de a vers x : l\'aire colorée sous la courbe de f grandit. On note F(x) cette aire.'},
        {t:2,titre:'F(x) dessine une nouvelle courbe',txt:'Au fond, la courbe de F se trace en même temps : sa hauteur est exactement l\'aire accumulée à gauche.'},
        {t:7,titre:'La pente de F',txt:'Regarde la tangente à F : sa pente est égale à la hauteur de f au même x. Là où f est grande, l\'aire grandit vite.'},
        {t:11,titre:'F\' = f',txt:'C\'est le théorème fondamental : la dérivée de F est f. Calculer une aire (intégrale) et dériver sont deux opérations inverses.'}];
      return {b:{x:[a,b],y:yr,z:[-0.4,1.6],zs:0.9},ylab:'f et F',zlab:'plan de F →',dur:14,steps:steps,draw:function(t,g){
        var xs=lerp(a,b,ease((t)/10)),pts=[];for(i=0;i<=120;i++){var x=a+(xs-a)*i/120;pts.push([x,f(x)]);}
        g.courbe(f,a,b,200,0,C.cy,2.6,1e5);g.ribbon(pts,-0.35,0.35,C.cy,0.22);
        for(i=0;i<pts.length-1;i++)g.poly([[pts[i][0],0,0.35],[pts[i+1][0],0,0.35],[pts[i+1][0],pts[i+1][1],0.35],[pts[i][0],pts[i][1],0.35]],C.cy,.28);
        var Fp=[];for(i=0;i<=160;i++){var xx=a+(xs-a)*i/160;Fp.push([xx,F(xx),1.2]);}g.line(Fp,C.or,2.8);g.line([[a,yr[0],1.2],[b,yr[0],1.2],[b,yr[1],1.2],[a,yr[1],1.2],[a,yr[0],1.2]],'#4a4780',1,.6);
        var fx=f(xs),Fx=F(xs);g.dot([xs,fx,0],5,C.mg);g.dot([xs,Fx,1.2],5,C.or);g.line([[xs,0,0.35],[xs,Fx,1.2]],'#8a8fb8',1,.6,[2,4]);
        g.note('A','Aire = <b>F('+fmt(xs)+') = '+fmt(Fx)+'</b>',[xs,Fx,1.2],6,C.or);
        if(t>7){var L=(b-a)*0.12;g.line([[xs-L,Fx-fx*L,1.2],[xs+L,Fx+fx*L,1.2]],C.ok,2.8);g.note('p','pente de F = <b>'+fmt(fx)+'</b><br>= f(x)',[xs+L,Fx+fx*L,1.2],7,C.ok);}
        g.note('lf','courbe de <b>f</b>',[a,f(a),0],2,C.cy);
      }};}});
  /* 14. Pythagore */
  ajouter({id:'pythagore',titre:'Théorème de Pythagore',champs:[{id:'a',l:'côté a',v:'3'},{id:'b',l:'côté b',v:'4'}],
    aide:'Triangle rectangle de côtés a et b : l\'aire du carré de l\'hypoténuse est la somme des deux autres aires.',
    build:function(p){var a=Math.abs(p.a)||3,b=Math.abs(p.b)||4,c=Math.hypot(a,b),m=Math.max(a,b,c);
      var steps=[{t:0,titre:'Un triangle rectangle',txt:'Un triangle avec un angle droit : deux côtés a = '+fmt(a)+' et b = '+fmt(b)+', et l\'hypoténuse c, le côté le plus long.'},
        {t:2.5,titre:'Un carré sur chaque côté',txt:'On construit un carré sur chaque côté. Leurs aires sont a², b² et c².'},
        {t:8,titre:'Les aires en colonnes',txt:'Les aires sont transformées en colonnes : empilées, a² + b² atteint exactement la hauteur de c².'},
        {t:12,titre:'Le théorème',txt:'Dans tout triangle rectangle : a² + b² = c². Ici '+fmt(a*a)+' + '+fmt(b*b)+' = '+fmt(c*c)+', donc c = '+fmt(c)+'.'}];
      return {b:{x:[-m*1.2,m*1.9+c*0.2],y:[-m*1.1,m*1.8],z:[-1,1],zs:0.5},ylab:'',zlab:'',dur:15,steps:steps,draw:function(t,g){
        var A=[0,0],B=[a,0],Cc=[0,b];g.poly([[0,0,0],[a,0,0],[0,b,0]],C.vi,.4,C.vi);g.line([[0,0,0],[a,0,0],[0,b,0],[0,0,0]],C.bl0,2.5);
        g.line([[0.25,0,0],[0.25,0.25,0],[0,0.25,0]],C.or,1.5);
        g.note('t','angle droit',[0.25,0.25,0],2,C.or);
        var depth=0.3;if(t>2.5){var u=ease((t-2.5)/1.8);g.box(0,a,-a*u,0,-depth,depth,C.ro,.3);g.note('a','a² = <b>'+fmt(a*a)+'</b>',[a/2,-a*u/2,depth],4,C.ro);}
        if(t>4.2){var u2=ease((t-4.2)/1.8);g.box(-b*u2,0,0,b,-depth,depth,C.ok,.3);g.note('b','b² = <b>'+fmt(b*b)+'</b>',[-b*u2/2,b/2,depth],4,C.ok);}
        if(t>6){var u3=ease((t-6)/1.8),dx=b,dy=a;var nx=b/c,ny=a/c;
          var P1=[a,0],P2=[0,b],Q1=[a+nx*c*u3,ny*c*u3],Q2=[nx*c*u3,b+ny*c*u3];
          g.poly([[a,0,-depth],[0,b,-depth],[Q2[0],Q2[1],-depth],[Q1[0],Q1[1],-depth]],C.cy,.3,C.cy);g.poly([[a,0,depth],[0,b,depth],[Q2[0],Q2[1],depth],[Q1[0],Q1[1],depth]],C.cy,.3,C.cy);
          g.note('c','c² = <b>'+fmt(c*c)+'</b>',[(Q1[0]+Q2[0])/2,(Q1[1]+Q2[1])/2,depth],5,C.cy);}
        if(t>8){var u4=ease((t-8)/2.5),x0=m*1.2,sc=1;
          g.box(x0,x0+0.9,0,a*a*0.1*u4,-0.3,0.3,C.ro,.5);g.box(x0,x0+0.9,a*a*0.1*u4,(a*a+b*b)*0.1*u4,-0.3,0.3,C.ok,.5);g.box(x0+1.3,x0+2.2,0,c*c*0.1*u4,-0.3,0.3,C.cy,.5);
          g.note('s','<b>a² + b²</b><br>empilés',[x0+0.45,(a*a+b*b)*0.1*u4,0.3],6,C.ok);g.note('r','<b>c²</b><br>même hauteur !',[x0+1.75,c*c*0.1*u4,0.3],6,C.cy);}
        if(t>12)g.note('f','<b>a² + b² = c²</b>',[a/2,b/2,0],7,C.or);
      }};}});
  /* 15. théorème des gendarmes */
  ajouter({id:'gendarmes',titre:'Théorème des gendarmes',champs:[{id:'u',l:'suite coincée uₙ =',v:'sin(n)/n',t:'expr'},{id:'g',l:'minorante gₙ =',v:'-1/n',t:'expr'},{id:'h',l:'majorante hₙ =',v:'1/n',t:'expr'},{id:'N',l:'nombre de termes',v:'40'}],
    aide:'Si gₙ ≤ uₙ ≤ hₙ et que gₙ et hₙ ont la même limite L, alors uₙ tend aussi vers L.',
    build:function(p){var u=Fn(p.u),gg=Fn(p.g),hh=Fn(p.h),N=Math.round(cl(p.N,8,100)),U=[],G=[],Hh=[],i,mn=1e9,mx=-1e9,ok=true;
      for(i=1;i<=N;i++){U.push(u(i));G.push(gg(i));Hh.push(hh(i));[U[i-1],G[i-1],Hh[i-1]].forEach(function(v){if(isFinite(v)){mn=Math.min(mn,v);mx=Math.max(mx,v);}});if(!(G[i-1]-1e-9<=U[i-1]&&U[i-1]<=Hh[i-1]+1e-9))ok=false;}
      var L=(G[N-1]+Hh[N-1])/2,m=(mx-mn)*0.12||1;
      var steps=[{t:0,titre:'Trois suites',txt:'Une suite uₙ (cyan) est prise en sandwich entre une minorante gₙ (rouge) et une majorante hₙ (verte) : gₙ ≤ uₙ ≤ hₙ.'+(ok?'':' Attention : sur ces termes, l\'encadrement n\'est pas toujours respecté.')},
        {t:6,titre:'Les gendarmes se rapprochent',txt:'gₙ et hₙ se resserrent vers la même valeur L ≈ '+fmt(L)+', comme deux gendarmes qui encadrent un suspect.'},
        {t:10,titre:'La conclusion',txt:'uₙ est coincée entre les deux : elle n\'a pas le choix, elle converge aussi vers L. C\'est le théorème des gendarmes (ou d\'encadrement).'}];
      return {b:{x:[0,N+1],y:[mn-m,mx+m],z:[-1,1],zs:0.5},ylab:'valeurs',zlab:'',dur:13,steps:steps,draw:function(t,g){
        var cnt=Math.min(N,Math.floor(N*ease(t/6))+1),pu=[],pg=[],ph=[];
        for(i=1;i<=cnt;i++){pu.push([i,U[i-1],0]);pg.push([i,G[i-1],-0.7]);ph.push([i,Hh[i-1],0.7]);g.line([[i,G[i-1],-0.7],[i,Hh[i-1],0.7]],'#2f2a57',1,.5);}
        g.line(pg,C.ro,2.2);g.line(ph,C.ok,2.2);pu.forEach(function(q){g.dot(q,3,C.cy);});g.line(pu,C.cy,1.4,.7);
        g.note('u','uₙ en <b>n = '+cnt+'</b><br>'+fmt(G[cnt-1])+' ≤ '+fmt(U[cnt-1])+' ≤ '+fmt(Hh[cnt-1]),[cnt,U[cnt-1],0],5,C.cy);
        g.note('g','minorante <b>gₙ</b>',[Math.max(2,cnt*0.5),G[Math.max(1,Math.floor(cnt*0.5))-1],-0.7],2,C.ro);g.note('h','majorante <b>hₙ</b>',[Math.max(2,cnt*0.5),Hh[Math.max(1,Math.floor(cnt*0.5))-1],0.7],2,C.ok);
        if(t>6){g.line([[0,L,-0.9],[N+1,L,0.9]],C.or,2,1,[6,4]);g.note('L','limite <b>L ≈ '+fmt(L)+'</b>',[N*0.8,L,0],6,C.or);}
        if(t>10)g.note('c','gₙ → L et hₙ → L<br>donc <b>uₙ → L</b>',[N*0.45,L,0],7,C.ok);
      }};}});

  /* ============================ commandes ============================ */
  function init(){
    cv=$('m3cv');cx=cv.getContext('2d');gestes();window.addEventListener('resize',mesurer);reglages();
  }
  document.addEventListener('DOMContentLoaded',init);
  return {
    lancer:function(id,p){lastDef=defs[id];if(!cv)init();lancer(id,p);if(!raf){dernier=performance.now();raf=requestAnimationFrame(boucle);}},
    afficher:function(){if(!cv)init();if(S&&!raf){dernier=performance.now();raf=requestAnimationFrame(boucle);}},
    arreter:function(){if(raf){cancelAnimationFrame(raf);raf=null;}if(typ){clearInterval(typ);typ=null;}},
    fermer:function(){LK.fermer();},
    lecture:function(){if(!S)return;if(T.t>=S.dur){T.t=0;stepIdx=-1;}T.playing=!T.playing;$('m3Play').textContent=T.playing?'⏸':'▶';},
    rejouer:function(){if(!S)return;T.t=0;stepIdx=-1;T.playing=true;$('m3Play').textContent='⏸';},
    curseur:function(v){if(!S)return;T.t=S.dur*v/1000;T.playing=false;$('m3Play').textContent='▶';},
    pas:function(d){if(!S)return;var i=0;for(var k=0;k<S.steps.length;k++)if(T.t>=S.steps[k].t-0.05)i=k;
      var j=cl(i+d,0,S.steps.length-1);if(d<0&&T.t-S.steps[i].t>1.2)j=i;T.t=Math.min(S.dur,S.steps[j].t);stepIdx=-1;},
    vitesse:function(){vitI=(vitI+1)%VITESSES.length;T.speed=VITESSES[vitI];$('m3Vit').textContent='×'+T.speed;},
    zoomPas:function(d){cam.zoom=cl(cam.zoom*(d>0?1.25:0.8),0.4,8);majZoom();},
    zoomVal:function(v){cam.zoom=cl(parseFloat(v)||1,0.4,8);majZoom();},
    rotation:function(){cam.auto=!cam.auto;$('m3Rot').classList.toggle('act',cam.auto);},
    vue:function(){vueI=(vueI+1)%VUES.length;cible=[VUES[vueI][1],VUES[vueI][2]];cam.auto=false;$('m3Rot').classList.remove('act');$('m3Vue').textContent=VUES[vueI][0];},
    resetCam:function(){cam.zoom=1;cam.px=0;cam.py=0;cible=[VUES[0][1],VUES[0][2]];vueI=0;$('m3Vue').textContent='3D';majZoom();},
    feuille:feuille,visualiser:visualiser,
    opt:function(k){opt[k]=!opt[k];reglages();},
    expl:function(m){opt.expl=m;storyForcee=false;reglages();},
    story:function(o,force){storyOuverte=o;if(force){opt.expl=opt.expl==='aucune'?'auto':opt.expl;storyForcee=true;reglages();}$('m3Story').classList.toggle('ferme',!o);$('m3Rouvrir').classList.toggle('on',!o);},
    compiler:compiler,
    etat:function(){return {t:T.t,dur:S?S.dur:0,notes:Object.keys(noteEls).filter(function(k){return noteEls[k].classList.contains('on');}).length,prims:prim.length,steps:S?S.steps.length:0};}
  };
})();
"""
