# -*- coding: utf-8 -*-
"""
etude_page.py — Étude de fonctions et énoncés intelligents (page HTML/JS de la surcouche de Locky, mode « etu »), 100 % hors ligne.

 * ALG : algèbre exacte (rationnels, polynômes, racines exactes ±√, fractions rationnelles) ;
 * ETU : étude COMPLÈTE d'une fonction : domaine (pôles, trous, bornes), parité, période, limites justifiées, dérivée, variations,
         extremums, asymptotes (verticales, horizontales, obliques avec position), convexité, inflexions, tableau de variations,
         et rédaction pas à pas en français ;
 * ENO : comprend un énoncé (texte tapé, collé ou lu par OCR : LaTeX simple, numérotation, « f » définie en en-tête) et fait ce
         qui est demandé : étudier, dériver (avec la règle), résoudre équations et inéquations (avec Δ et valeurs interdites),
         limites, signe, factoriser, développer, primitive/intégrale, calculer ;
 * ETP : écran : saisie, tâches détectées, résultats détaillés, et lecteur animé de l'étude (graphique + tableau de variations).
Dépend de MOTEUR (atelier_page.py) et de GRC (graphes_page.py) : ce module vient donc APRÈS eux dans l'assemblage de locky_page.py.
"""

CSS = r"""
#etu{display:none;position:absolute;inset:0}
body.m-etu #etu{display:block}
#etuCorps{padding:10px 12px 16px}
.etu-in textarea{width:100%;box-sizing:border-box;min-height:84px;margin-bottom:6px;padding:10px;font:14px/1.5 ui-monospace,Menlo,Consolas,monospace;color:#fff;background:#0b0818;border:1px solid var(--cy);border-radius:8px;outline:none;-webkit-user-select:text;user-select:text}
.etu-in textarea:focus{box-shadow:0 0 10px rgba(0,240,255,.5)}
.etu-fn{margin:8px 0;padding:8px 10px;font:13px ui-monospace,monospace;color:#fff;border:1px solid rgba(0,240,255,.45);border-radius:6px;background:rgba(0,240,255,.06);word-break:break-word}
.etu-v canvas{display:block;width:100%;border:1px solid #3a2f63;border-radius:8px;background:#07060f}
.etu-ctl{display:flex;gap:6px;margin:8px 0}
.etu-ctl span{flex:1;padding:11px 0;text-align:center;font:700 16px ui-monospace,monospace;color:var(--cy);border:1px solid rgba(0,240,255,.5);border-radius:8px;touch-action:manipulation}
.etu-ctl span:active{background:rgba(0,240,255,.3)}.etu-ctl .pl{color:#06130b;background:var(--ok);border-color:var(--ok)}
.etu-dots{display:flex;gap:6px;justify-content:center;margin-bottom:8px}
.etu-dots i{width:22px;height:9px;border-radius:5px;background:#2a2248;touch-action:manipulation}.etu-dots i.on{background:var(--cy);box-shadow:0 0 8px var(--cy)}.etu-dots i.fait{background:var(--ok)}
.etu-nar,.etu-res{padding:10px 12px;border:1px solid var(--or);border-radius:8px;background:rgba(255,176,0,.06);font-size:13px;line-height:1.6;color:#e0e2ff;-webkit-user-select:text;user-select:text}
.etu-res{border-color:var(--cy);background:rgba(0,240,255,.05);margin:8px 0}
.etu-nar h4,.etu-res h4{margin:0 0 8px;font-size:12px;letter-spacing:.14em;color:var(--or)}.etu-res h4{color:var(--cy)}
.etu-nar p,.etu-res p{margin:0 0 8px}.etu-nar ul,.etu-res ul{margin:0 0 8px;padding-left:18px}
.etu-nar .m,.etu-res .m{font-family:ui-monospace,Menlo,monospace;color:#fff;background:rgba(255,255,255,.08);padding:0 4px;border-radius:3px;white-space:nowrap}
.etu-nar .why,.etu-res .why{color:var(--mut);font-size:12px}
.etu-tab{display:none;margin-top:10px;overflow-x:auto;-webkit-overflow-scrolling:touch}
.etu-g{display:grid;min-width:100%;font:12px ui-monospace,monospace;color:#fff;border:1px solid #6a5fa8;border-radius:6px;overflow:hidden}
.etu-g>div{border-bottom:1px solid #3a2f63;border-right:1px solid #3a2f63;padding:6px 3px;text-align:center;min-height:22px;transition:opacity .45s}
.etu-g .lab{color:var(--or);font-weight:700;background:#120f24}.etu-g .off{opacity:0}
.etu-g .c.f{position:relative;height:68px}
.etu-g .c.f .fl{position:absolute;left:0;right:0;top:50%;transform:translateY(-50%);font-size:22px;color:var(--cy)}
.etu-g .v{position:absolute;left:0;right:0;text-align:center;color:var(--or);font-weight:700}
.etu-g .v.haut{top:4px}.etu-g .v.bas{bottom:4px}.etu-g .v.milieu{top:50%;transform:translateY(-50%)}
.etu-g .v.g{right:50%;text-align:right;padding-right:3px}.etu-g .v.dr{left:50%;text-align:left;padding-left:3px}
.etu-g .c.f.pt.bar{border-left:3px double var(--mg);border-right:3px double var(--mg)}
.etu-g .vide{background:repeating-linear-gradient(45deg,#1a1535,#1a1535 4px,#120f24 4px,#120f24 8px)}
"""

HTML = r"""
<div id="etu" class="cadre"><div class="int">
  <div class="tete"><div class="bt" onclick="ETP.retour()">‹</div><div class="t">ÉTUDE <small>DE FONCTIONS</small></div><div class="bt" style="visibility:hidden"></div></div>
  <div class="corps" id="etuCorps"></div>
</div></div>
"""

JS = r"""
var ALG=(function(){
  // ---------------------------------------------------------------- rationnels exacts
  function pgcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a;}
  function Q(n,d){if(d===undefined)d=1;if(d<0){n=-n;d=-d;}var g=pgcd(n,d)||1;n/=g;d/=g;if(Math.abs(n)>9e15||d>9e15)throw new Error('trop grand');return {n:n,d:d};}
  function qadd(a,b){return Q(a.n*b.d+b.n*a.d,a.d*b.d);}function qsub(a,b){return Q(a.n*b.d-b.n*a.d,a.d*b.d);}
  function qmul(a,b){return Q(a.n*b.n,a.d*b.d);}function qdiv(a,b){return Q(a.n*b.d,a.d*b.n);}
  function qnum(a){return a.n/a.d;}function qzero(a){return a.n===0;}function qneg(a){return Q(-a.n,a.d);}function qeq(a,b){return a.n===b.n&&a.d===b.d;}
  var Z=Q(0),U=Q(1);
  function versQ(v){                         // nombre -> rationnel exact : décimal écrit (jusqu'à 6 chiffres) ou fraction simple (dénominateur <= 1000)
    if(!isFinite(v))return null;if(Number.isInteger(v))return Q(v,1);
    for(var k=1,p=10;k<=6;k++,p*=10){var w=v*p;if(Math.abs(w-Math.round(w))<1e-9*Math.max(1,Math.abs(w)))return Q(Math.round(w),p);}
    var h1=1,h0=0,k1=0,k0=1,x=v;for(var i=0;i<25;i++){var a=Math.floor(x);var h2=a*h1+h0,k2=a*k1+k0;if(k2>1000)return null;h0=h1;h1=h2;k0=k1;k1=k2;
      if(Math.abs(v-h1/k1)<1e-12*Math.max(1,Math.abs(v)))return Q(h1,k1);var fr=x-a;if(fr<1e-14)break;x=1/fr;}
    return null;
  }
  // ---------------------------------------------------------------- polynômes (tableaux de rationnels, indice = degré)
  function norm(p){var n=p.slice();while(n.length&&qzero(n[n.length-1]))n.pop();return n;}
  function deg(p){return p.length-1;}                       // -1 pour le polynôme nul
  function padd(a,b){var n=Math.max(a.length,b.length),r=[];for(var i=0;i<n;i++)r.push(qadd(a[i]||Z,b[i]||Z));return norm(r);}
  function pneg(a){return a.map(qneg);}function psub(a,b){return padd(a,pneg(b));}
  function pmul(a,b){if(!a.length||!b.length)return [];var r=[];for(var i=0;i<a.length+b.length-1;i++)r.push(Z);for(i=0;i<a.length;i++)for(var j=0;j<b.length;j++)r[i+j]=qadd(r[i+j],qmul(a[i],b[j]));return norm(r);}
  function pscal(a,c){return norm(a.map(function(x){return qmul(x,c);}));}
  function ppow(a,k){var r=[U];for(var i=0;i<k;i++)r=pmul(r,a);return r;}
  function pder(a){var r=[];for(var i=1;i<a.length;i++)r.push(qmul(a[i],Q(i)));return norm(r);}
  function pdivmod(a,b){if(!b.length)throw new Error('division par 0');var q=[],r=a.slice();
    while(r.length&&deg(r)>=deg(b)){var c=qdiv(r[deg(r)],b[deg(b)]),d=deg(r)-deg(b),t=[];for(var i=0;i<d;i++)t.push(Z);t.push(c);q=padd(q,t);r=psub(r,pmul(t,b));}
    return {q:q,r:norm(r)};}
  function pmonic(a){return a.length?pscal(a,qdiv(U,a[deg(a)])):a;}
  function pgcdP(a,b){a=norm(a);b=norm(b);while(b.length){var r=pdivmod(a,b).r;a=b;b=r;}return pmonic(a);}
  function peval(p,x){var s=0;for(var i=p.length-1;i>=0;i--)s=s*x+qnum(p[i]);return s;}
  function pcoefs(arr){return norm(arr.map(function(c){return typeof c==='number'?Q(c):c;}));}
  // ---------------------------------------------------------------- fraction rationnelle N/D réduite (D de coefficient dominant > 0)
  function rf(n,d){if(!d.length)throw new Error('dénominateur nul');if(!n.length)return {n:[],d:[U]};var g=pgcdP(n,d);if(deg(g)>0){n=pdivmod(n,g).q;d=pdivmod(d,g).q;}
    var c=d[deg(d)];if(c.n<0||c.d!==1||c.n!==1){n=pscal(n,qdiv(U,c));d=pscal(d,qdiv(U,c));}
    // on laisse les coefficients rationnels tels quels, mais le dominant de D vaut 1 (unitaire)
    return {n:n,d:d};}
  function rfadd(a,b){return rf(padd(pmul(a.n,b.d),pmul(b.n,a.d)),pmul(a.d,b.d));}
  function rfsub(a,b){return rf(psub(pmul(a.n,b.d),pmul(b.n,a.d)),pmul(a.d,b.d));}
  function rfmul(a,b){return rf(pmul(a.n,b.n),pmul(a.d,b.d));}
  function rfdiv(a,b){if(!b.n.length)throw new Error('division par 0');return rf(pmul(a.n,b.d),pmul(a.d,b.n));}
  function rfpow(a,k){if(k>=0){var r={n:[U],d:[U]};for(var i=0;i<k;i++)r=rfmul(r,a);return r;}return rfdiv({n:[U],d:[U]},rfpow(a,-k));}
  // arbre MOTEUR -> fraction rationnelle en x (null si l'expression n'est pas rationnelle)
  function versRF(a){
    try{return conv(a);}catch(e){return null;}
    function conv(n){
      switch(n.t){
        case 'c':{if(n.nom)throw 0;var q=versQ(n.v);if(!q)throw 0;return {n:q.n===0?[]:[q],d:[U]};}
        case 'v':if(n.n!=='x')throw 0;return {n:[Z,U],d:[U]};
        case 'u':return {n:pneg(conv(n.x).n),d:conv(n.x).d};
        case 'b':{var l=conv(n.l);
          if(n.o==='^'){if(n.r.t==='u'&&n.r.x.t==='c'&&Number.isInteger(n.r.x.v))return rfpow(l,-n.r.x.v);if(n.r.t!=='c'||!Number.isInteger(n.r.v)||Math.abs(n.r.v)>40)throw 0;return rfpow(l,n.r.v);}
          var r=conv(n.r);return n.o==='+'?rfadd(l,r):n.o==='-'?rfsub(l,r):n.o==='*'?rfmul(l,r):rfdiv(l,r);}
      }
      throw 0;
    }
  }
  // ---------------------------------------------------------------- racines : exactes quand c'est possible
  function divisseurs(n){n=Math.abs(n);var d=[];for(var i=1;i*i<=n&&d.length<400;i++)if(n%i===0){d.push(i);if(i*i!==n)d.push(n/i);}return d;}
  function entier(p){var m=1;p.forEach(function(c){m=m*c.d/pgcd(m,c.d);});return p.map(function(c){return c.n*(m/c.d);});}
  function simplifRacine(n){var k=1,m=n;for(var f=2;f*f<=m;f++){while(m%(f*f)===0){m/=f*f;k*=f;}}return {k:k,m:m};}   // √n = k√m
  function evalQ(p,r){var s=Z;for(var i=p.length-1;i>=0;i--)s=qadd(qmul(s,r),p[i]);return s;}
  // retourne [{x:nombre, txt:'exact', mult:n}]
  function racines(p){
    p=norm(p);var out=[];if(deg(p)<1)return out;
    var cur=p.slice(),cands=[];
    // racines rationnelles (théorème des racines rationnelles)
    var co=entier(cur),m0=0;while(co.length&&co[0]===0){m0++;co.shift();cur=cur.slice(1);}if(m0)out.push({x:0,txt:'0',mult:m0,exact:true});   // racine 0 (avec sa multiplicité)
    if(cur.length>1){
      var a0=co[0],an=co[co.length-1],ps=divisseurs(a0),qs=divisseurs(an),vus={};
      for(var i=0;i<ps.length;i++)for(var j=0;j<qs.length;j++)[1,-1].forEach(function(s){var r=Q(s*ps[i],qs[j]),k=r.n+'/'+r.d;if(vus[k])return;vus[k]=1;cands.push(r);});
      cands.sort(function(a,b){return qnum(a)-qnum(b);});
      cands.forEach(function(r){if(deg(cur)<1)return;var m=0;while(deg(cur)>=1&&qzero(evalQ(cur,r))){cur=pdivmod(cur,[qneg(r),U]).q;m++;}
        if(m)out.push({x:qnum(r),txt:r.d===1?String(r.n).replace('-','−'):(r.n<0?'−':'')+Math.abs(r.n)+'/'+r.d,mult:m,exact:true});});
    }
    if(deg(cur)===2){var c=cur[0],b=cur[1],a=cur[2];                                  // reste un trinôme sans racine rationnelle
      var cc=entier([c,b,a]),A=cc[2],B=cc[1],C=cc[0],D=B*B-4*A*C;
      if(D>0){var s=simplifRacine(D),den=2*A,g=pgcd(pgcd(B,s.k),Math.abs(den));
        [-1,1].forEach(function(sg){var xv=(-B+sg*Math.sqrt(D))/(2*A);
          var nb=-B/g,kk=s.k/g,dd=den/g;if(dd<0){dd=-dd;nb=-nb;kk=-kk;}
          var rac=(kk===1||kk===-1?'':Math.abs(kk))+'√'+s.m;
          var sgn=(sg*kk>0)?'+':'−';var num=(nb===0?'':String(nb).replace('-','−')+' ')+(nb===0?(sgn==='−'?'−':''):sgn+' ')+rac;
          out.push({x:xv,txt:dd===1?num.replace(/^\s+/,''):'('+num+')/'+dd,mult:1,exact:true});});}
    }else if(deg(cur)>=3){                                                              // racines réelles restantes : numérique
      var R=1+Math.max.apply(null,cur.slice(0,-1).map(function(c){return Math.abs(qnum(c)/qnum(cur[cur.length-1]));})),N=4000,f=function(x){return peval(cur,x);},px=-R,py=f(px);
      for(var i2=1;i2<=N;i2++){var x=-R+2*R*i2/N,y=f(x);if(py*y<0){var u=px,w=x,fu=py;for(var k=0;k<80;k++){var m2=(u+w)/2,fm=f(m2);if(fu*fm<=0)w=m2;else{u=m2;fu=fm;}}out.push({x:(u+w)/2,txt:null,mult:1,exact:false});}px=x;py=y;}
    }
    out.sort(function(a,b){return a.x-b.x;});return out;
  }
  // ---------------------------------------------------------------- affichage
  function qtxt(q){return (q.n<0?'−':'')+Math.abs(q.n)+(q.d===1?'':'/'+q.d);}
  function ptxt(p,v){v=v||'x';if(!p.length)return '0';var s='';
    for(var i=p.length-1;i>=0;i--){var c=p[i];if(qzero(c))continue;var neg=c.n<0,ab=Q(Math.abs(c.n),c.d),t;
      var cs=(ab.n===1&&ab.d===1&&i>0)?'':(ab.d===1?String(ab.n):'('+ab.n+'/'+ab.d+')'),vs=i===0?'':(i===1?v:v+'^'+i);
      t=cs+vs;if(i===0&&ab.d!==1)t=ab.n+'/'+ab.d;
      s+=(s===''?(neg?'−':''):(neg?' − ':' + '))+t;}
    return s||'0';}
  return {Q:Q,qadd:qadd,qsub:qsub,qmul:qmul,qdiv:qdiv,qnum:qnum,qzero:qzero,versQ:versQ,pcoefs:pcoefs,padd:padd,psub:psub,pmul:pmul,pder:pder,pdivmod:pdivmod,pgcd:pgcdP,peval:peval,deg:deg,
    rf:rf,rfadd:rfadd,rfsub:rfsub,rfmul:rfmul,rfdiv:rfdiv,versRF:versRF,racines:racines,qtxt:qtxt,ptxt:ptxt,simplifRacine:simplifRacine,ppow:ppow,evalQ:evalQ};
})();

var ETU=(function(){
  var M=MOTEUR,A=ALG,G=GRC,PI=Math.PI,INF=Infinity;
  // ================================================================ reconnaissance de nombres exacts
  var TOL=1e-9;
  function ratq(x,qmax){for(var q=1;q<=qmax;q++){var p=Math.round(x*q);if(Math.abs(x-p/q)<TOL*Math.max(1,Math.abs(x)))return {p:p,q:q};}return null;}
  function neg(s){return s.replace(/^-/,'−');}
  function fracTxt(p,q){return neg(q===1?String(p):p+'/'+q);}
  function coefSym(p,q,sym){var s=p<0?'−':'',a=Math.abs(p);return s+(a===1?'':a)+sym+(q===1?'':'/'+q);}
  function dec(x){if(!isFinite(x))return x>0?'+∞':'−∞';if(Math.abs(x)>=1e7||(x!==0&&Math.abs(x)<1e-6))return x.toExponential(3).replace('.',',').replace('-','−');
    var s=(Math.round(x*10000)/10000).toString();if(s.indexOf('e')>=0)s=x.toFixed(4);return neg(s).replace('.',',');}
  function pgcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a;}
  // {t:texte exact, v:valeur exacte (double), exact:bool}
  function reconnaitre(x,tol){
    TOL=tol||1e-9;try{return reco(x);}finally{TOL=1e-9;}}
  function reco(x){
    if(x===INF)return {t:'+∞',v:INF,exact:true};if(x===-INF)return {t:'−∞',v:-INF,exact:true};
    if(!isFinite(x))return {t:'?',v:NaN,exact:false};
    if(Math.abs(x)<1e-10)return {t:'0',v:0,exact:true};
    var r=ratq(x,60);if(r)return {t:fracTxt(r.p,r.q),v:r.p/r.q,exact:true};
    r=ratq(x/PI,12);if(r&&Math.abs(r.p)<=48)return {t:coefSym(r.p,r.q,'π'),v:r.p/r.q*PI,exact:true};
    r=ratq(x*x,12);                                                                       // racines carrées : x = k√m / d
    if(r&&r.p>0){var n=r.p*r.q,k=1,m=n;for(var f=2;f*f<=m;f++)while(m%(f*f)===0){m/=f*f;k*=f;}
      if(m>1||k*k!==n){var g=pgcd(k,r.q),kk=k/g,dd=r.q/g,s=x<0?'−':'';return {t:s+(kk===1?'':kk)+'√'+m+(dd===1?'':'/'+dd),v:(x<0?-1:1)*kk*Math.sqrt(m)/dd,exact:true};}}
    r=ratq(x*Math.E,12);if(r&&Math.abs(r.p)<=24)return {t:(r.p<0?'−':'')+Math.abs(r.p)+'/'+(r.q===1?'':r.q)+'e',v:r.p/(r.q*Math.E),exact:true,e:1};
    r=ratq(x/Math.E,12);if(r&&Math.abs(r.p)<=24)return {t:coefSym(r.p,r.q,'e'),v:r.p/r.q*Math.E,exact:true};
    r=ratq(x/(Math.E*Math.E),6);if(r&&Math.abs(r.p)<=12)return {t:coefSym(r.p,r.q,'e²'),v:r.p/r.q*Math.E*Math.E,exact:true};
    r=ratq(x*Math.E*Math.E,6);if(r&&Math.abs(r.p)<=12)return {t:(r.p<0?'−':'')+Math.abs(r.p)+'/'+(r.q===1?'':r.q)+'e²',v:r.p/(r.q*Math.E*Math.E),exact:true};
    var ex=Math.exp(x);if(isFinite(ex)){r=ratq(ex,8);if(r&&r.p>0&&Math.abs(r.p)<=40&&!(r.p===1&&r.q===1))return {t:'ln('+(r.q===1?r.p:r.p+'/'+r.q)+')',v:Math.log(r.p/r.q),exact:true};}
    return {t:dec(x),v:x,exact:false};
  }
  function nom(x){return reconnaitre(x).t;}
  function snap(x){var r=reconnaitre(x);return r.exact&&isFinite(r.v)?r.v:x;}
  function egal(a,b){return Math.abs(a-b)<=1e-9*Math.max(1,Math.abs(a),Math.abs(b));}
  // ================================================================ racines numériques (changements de signe + racines doubles)
  function racinesNum(h,a,b,N){
    N=N||6000;var z=G.zeros(h,a,b,N).map(function(o){return o.x;}),dx=(b-a)/N,ys=[];
    for(var i=0;i<=N;i++)ys.push(Math.abs(h(a+i*dx)));
    for(i=1;i<N;i++){var y=ys[i];if(!isFinite(y)||!(y<=ys[i-1]&&y<=ys[i+1])||y>1e-3)continue;
      var lo=a+(i-1)*dx,hi=a+(i+1)*dx;for(var k=0;k<90;k++){var m1=lo+(hi-lo)/3,m2=hi-(hi-lo)/3;if(Math.abs(h(m1))<Math.abs(h(m2)))hi=m2;else lo=m1;}
      var xm=(lo+hi)/2;if(Math.abs(h(xm))<1e-9&&!z.some(function(q){return Math.abs(q-xm)<1e-5*Math.max(1,Math.abs(xm));}))z.push(xm);}
    z.sort(function(p,q){return p-q;});var o=[];z.forEach(function(v){if(!o.length||Math.abs(v-o[o.length-1])>1e-7*Math.max(1,Math.abs(v)))o.push(v);});return o;
  }
  // ================================================================ analyse structurelle de l'expression
  function noeudC(v){return {t:'c',v:v};}
  function collecte(a,out){
    if(!a)return;
    switch(a.t){
      case 'u':collecte(a.x,out);break;
      case 'b':
        if(a.o==='/')out.push({g:a.r,mode:'excl',src:'denominateur'});
        if(a.o==='^'){
          var ev=M.vars(a.r).length===0?M.compiler(a.r)(0,0,0,{}):NaN;
          if(isFinite(ev)){var q=A.versQ(ev);if(q&&q.d===1){if(q.n<0)out.push({g:a.l,mode:'excl',src:'denominateur'});}
            else if(q&&q.d%2===1){if(q.n<0)out.push({g:a.l,mode:'excl',src:'denominateur'});}
            else out.push({g:a.l,mode:ev<0?'excl':'incl',src:'racine'});}
          else if(a.r.t==='u'&&a.r.x.t==='c'&&Number.isInteger(a.r.x.v))out.push({g:a.l,mode:'excl',src:'denominateur'});
          else if(a.l.t==='c'&&a.l.nom==='e'){}
          else if(a.l.t==='c'&&a.l.v>0){}
          else out.push({g:a.l,mode:'excl',src:'puissance'});
        }
        collecte(a.l,out);collecte(a.r,out);break;
      case 'f':var g=a.a[0];
        if(a.n==='sqrt')out.push({g:g,mode:'incl',src:'racine'});
        else if(a.n==='ln'||a.n==='log')out.push({g:g,mode:'excl',src:'logarithme'});
        else if(a.n==='asin'||a.n==='acos'){out.push({g:{t:'b',o:'-',l:g,r:noeudC(1)},mode:'incl',src:'arc'});out.push({g:{t:'b',o:'+',l:g,r:noeudC(1)},mode:'incl',src:'arc'});}
        else if(a.n==='tan')out.push({g:{t:'f',n:'cos',a:[g]},mode:'excl',src:'tangente'});
        collecte(g,out);break;
    }
  }
  function contient(a,noms){var r=false;(function w(n){if(!n||r)return;if(n.t==='f'&&noms.indexOf(n.n)>=0){r=true;return;}if(n.l)w(n.l);if(n.r)w(n.r);if(n.x)w(n.x);if(n.a)n.a.forEach(w);})(a);return r;}
  function periodeDe(a,F){
    if(!contient(a,['sin','cos','tan']))return null;var cand=[PI,2*PI];
    (function w(n){if(!n)return;if(n.t==='f'&&(n.n==='sin'||n.n==='cos'||n.n==='tan')){var q=A.versRF(n.a[0]);
        if(q&&A.deg(q.n)===1&&q.d.length===1){var k=Math.abs(A.qnum(q.n[1])/A.qnum(q.d[0]));if(k>0){var T0=(n.n==='tan'?PI:2*PI)/k;cand.push(T0,2*T0,T0/2);}}}
      if(n.l)w(n.l);if(n.r)w(n.r);if(n.x)w(n.x);if(n.a)n.a.forEach(w);})(a);
    cand=cand.filter(function(t){return t>1e-6&&t<=40;}).sort(function(p,q){return p-q;});
    for(var i=0;i<cand.length;i++){var T=cand[i],ok=0,bad=0;for(var k=0;k<40;k++){var x=-7.3+k*0.371,y1=F(x),y2=F(x+T);if(isFinite(y1)&&isFinite(y2)){if(Math.abs(y1-y2)>1e-8*Math.max(1,Math.abs(y1)))bad++;else ok++;}}
      if(ok>=10&&!bad)return T;}
    return null;
  }
  // ================================================================ ensemble de définition
  function domaine(ast,F,fen){
    var src=[];collecte(ast,src);
    var lo=fen&&isFinite(fen.a)?fen.a-1e-3:-200,hi=fen&&isFinite(fen.b)?fen.b+1e-3:200,cands=[];
    src.forEach(function(s){var h=M.compiler(s.g);var hf=function(x){return h(x,0,0,{});};
      racinesNum(hf,lo,hi,Math.min(40000,Math.round((hi-lo)*40+2000))).forEach(function(r){r=snap(r);
        var c=null;cands.forEach(function(q){if(Math.abs(q.x-r)<1e-7*Math.max(1,Math.abs(r)))c=q;});
        if(!c){c={x:r,excl:false,src:{}};cands.push(c);}if(s.mode==='excl')c.excl=true;c.src[s.src]=1;});});
    cands.sort(function(p,q){return p.x-q.x;});
    function exclEn(x){return cands.some(function(c){return c.excl&&Math.abs(c.x-x)<1e-7*Math.max(1,Math.abs(x));});}
    var P=[];
    if(fen){P.push({x:fen.a,fin:true,excl:!isFinite(fen.a)||exclEn(fen.a)});cands.forEach(function(c){if(c.x>fen.a+1e-9&&c.x<fen.b-1e-9)P.push({x:c.x,excl:c.excl});});P.push({x:fen.b,fin:true,excl:!isFinite(fen.b)||exclEn(fen.b)});}
    else{P.push({x:-INF,fin:true,excl:true});cands.forEach(function(c){P.push({x:c.x,excl:c.excl});});P.push({x:INF,fin:true,excl:true});}
    var ivs=[];
    for(var i=0;i<P.length-1;i++){var a=P[i].x,b=P[i+1].x,m=a===-INF?(b===INF?0:b-1):(b===INF?a+1:(a+b)/2);if(isFinite(F(m)))ivs.push({a:a,b:b,ia:i,ib:i+1});}
    function pris(k){return isFinite(P[k].x)&&!P[k].excl&&isFinite(F(P[k].x));}
    var out=[];ivs.forEach(function(iv){var last=out[out.length-1];
      if(last&&last.ib===iv.ia&&!P[iv.ia].fin&&pris(iv.ia)){last.b=iv.b;last.ib=iv.ib;}else out.push({a:iv.a,b:iv.b,ia:iv.ia,ib:iv.ib});});
    out.forEach(function(iv){iv.ac=pris(iv.ia);iv.bc=pris(iv.ib);});
    // points isolés du domaine (ex. √(−x²) en 0)
    P.forEach(function(p,k){if(!p.fin&&pris(k)&&!out.some(function(iv){return iv.ia<=k&&iv.ib>=k;}))out.push({a:p.x,b:p.x,ac:true,bc:true,ia:k,ib:k,point:true});});
    out.sort(function(p,q){return p.a-q.a;});
    // points exclus à l'intérieur : candidats exclus situés dans l'enveloppe du domaine ou à sa frontière
    var exclus=cands.filter(function(c){return c.excl&&(!fen||(c.x>=fen.a-1e-9&&c.x<=fen.b+1e-9));}).map(function(c){return {x:c.x,src:Object.keys(c.src)[0]};});
    return {ivs:out,exclus:exclus,cands:cands};
  }
  function txtDomaine(d){
    var iv=d.ivs;if(!iv.length)return '∅';
    if(iv.length===1&&iv[0].a===-INF&&iv[0].b===INF)return 'ℝ';
    // ℝ privé d'un ensemble fini de points ?
    var fin=true,pts=[];if(iv[0].a!==-INF||iv[iv.length-1].b!==INF)fin=false;
    for(var i=0;fin&&i<iv.length-1;i++){if(iv[i].b===iv[i+1].a&&!iv[i].bc&&!iv[i+1].ac)pts.push(iv[i].b);else fin=false;}
    if(fin&&pts.length)return 'ℝ \\ {'+pts.map(nom).join(' ; ')+'}';
    return iv.map(function(v){if(v.point)return '{'+nom(v.a)+'}';return (v.ac?'[':']')+nom(v.a)+' ; '+nom(v.b)+(v.bc?']':'[');}).join(' ∪ ');
  }
  function dansDomaine(d,x){return d.ivs.some(function(v){return (x>v.a||(x===v.a&&v.ac)||(v.ac&&egal(x,v.a)))&&(x<v.b||(x===v.b&&v.bc)||(v.bc&&egal(x,v.b)));});}
  // ================================================================ parité
  function parite(d,F){
    var ok=0,pair=true,impair=true;
    for(var k=1;k<=40;k++){var x=k*0.317+0.05;var y1=F(x),y2=F(-x);var d1=dansDomaine(d,x),d2=dansDomaine(d,-x);
      if(d1!==d2)return {type:null,raison:'domaine non symétrique'};
      if(!d1)continue;if(!isFinite(y1)||!isFinite(y2))continue;ok++;
      if(Math.abs(y2-y1)>1e-8*Math.max(1,Math.abs(y1)))pair=false;if(Math.abs(y2+y1)>1e-8*Math.max(1,Math.abs(y1)))impair=false;}
    if(ok<6)return {type:null,raison:'pas assez de points'};
    if(pair&&impair)return {type:null,raison:'fonction nulle'};
    return {type:pair?'paire':impair?'impaire':null};
  }
  // ================================================================ limites
  function suite(F,a,dir){var v=[];
    if(a===INF||a===-INF){var s=a===INF?1:-1;[10,100,1e3,1e4,1e5,1e6,1e7,1e8,20,40,80,160,320,640].forEach(function(t){var y=F(s*t);if(isFinite(y))v.push({x:s*t,y:y});});
      v.sort(function(p,q){return Math.abs(p.x)-Math.abs(q.x);});return v;}
    for(var k=2;k<=8;k++){var h=Math.pow(10,-k),x=a+dir*h*Math.max(1,Math.abs(a)),y=F(x);if(isFinite(y))v.push({x:x,y:y});}return v;}
  // retourne {val, kind:'fini'|'inf'|'aucune', txt}
  function limiteNum(F,a,dir){
    var v=suite(F,a,dir);if(v.length<4)return {kind:'aucune',val:NaN,txt:'n\'existe pas'};
    var ys=v.map(function(p){return p.y;}),n=ys.length,l=ys[n-1],p1=ys[n-2],p2=ys[n-3];
    // divergence : la valeur absolue croît sans se stabiliser
    var croit=true;for(var i=n-4;i<n-1;i++)if(!(Math.abs(ys[i+1])>Math.abs(ys[i])*1.0000001&&Math.sign(ys[i+1])===Math.sign(ys[i])))croit=false;
    var d1=Math.abs(l-p1),d0=Math.abs(p1-p2);
    if(croit&&Math.abs(l)>=8&&d1>=0.5*d0)return {kind:'inf',val:l>0?INF:-INF,txt:l>0?'+∞':'−∞'};
    var seuil=1e-5*Math.max(1,Math.abs(l));
    if(d1<=seuil&&d1<=d0*1.5+1e-7*Math.max(1,Math.abs(l))){
      if(Math.abs(l)<1e-5&&Math.abs(l)<=Math.abs(p1))return {kind:'fini',val:0,txt:'0',exact:true};      // converge vers 0
      var r=reconnaitre(l,3e-6);return {kind:'fini',val:r.exact?r.v:l,txt:r.t,exact:r.exact};}
    return {kind:'aucune',val:NaN,txt:'n\'existe pas'};
  }
  return {reconnaitre:reconnaitre,nom:nom,snap:snap,dec:dec,egal:egal,racinesNum:racinesNum,collecte:collecte,contient:contient,periodeDe:periodeDe,domaine:domaine,txtDomaine:txtDomaine,dansDomaine:dansDomaine,parite:parite,limiteNum:limiteNum,_ratq:ratq,_fracTxt:fracTxt,_coefSym:coefSym};
})();

(function(E){
  var M=MOTEUR,A=ALG,INF=Infinity,PI=Math.PI;
  var SUP={'0':'⁰','1':'¹','2':'²','3':'³','4':'⁴','5':'⁵','6':'⁶','7':'⁷','8':'⁸','9':'⁹'};
  function beau(s){return String(s).replace(/\^\(?(-?\d+)\)?/g,function(m,d){return d.split('').map(function(c){return c==='-'?'⁻':SUP[c]||c;}).join('');}).replace(/\*/g,'·');}
  function ft(x){return E.nom(x);}
  function sg(v){return v>1e-12?1:v<-1e-12?-1:0;}
  function dTxt(x){return x===INF?'+∞':x===-INF?'−∞':E.nom(x);}
  function mk(tag,s){return '<'+tag+'>'+s+'</'+tag+'>';}
  function polyFmt(p){return beau(A.ptxt(p));}
  // ------------------------------------------------------------ forme exacte de la dérivée (rationnelle, ou rationnelle × exponentielle)
  function expLin(n){var arg=null;if(n.t==='f'&&n.n==='exp')arg=n.a[0];else if(n.t==='b'&&n.o==='^'&&n.l.t==='c'&&n.l.nom==='e')arg=n.r;if(!arg)return null;
    var q=A.versRF(arg);if(!q||q.d.length!==1||A.deg(q.n)!==1||q.n[0].n!==0)return null;return A.qdiv(q.n[1],q.d[0]);}
  function formeExp(a){      // f = (N/D)·e^{kx}  -> {k, rf}
    function essai(l,r,inv){var k=expLin(r);if(!k)return null;var q=A.versRF(l);if(!q)return null;return {k:k,rf:inv?A.rfdiv({n:[A.Q(1)],d:[A.Q(1)]},q):q};}
    if(a.t==='b'&&a.o==='*')return essai(a.l,a.r,false)||essai(a.r,a.l,false);
    if(a.t==='b'&&a.o==='/'){var k=expLin(a.r);if(k){var q=A.versRF(a.l);if(q)return {k:A.qsub(A.Q(0),k),rf:q};}}
    var k2=expLin(a);if(k2)return {k:k2,rf:{n:[A.Q(1)],d:[A.Q(1)]}};return null;}
  function derivExacte(ast){
    var rf=A.versRF(ast);
    if(rf){var N=rf.n,D=rf.d,num=A.psub(A.pmul(A.pder(N),D),A.pmul(N,A.pder(D))),den=A.pmul(D,D),r=A.rf(num,den);
      return {num:r.n,den:r.d,rac:A.racines(r.n),txt:fraction(polyFmt(r.n),polyFmt(r.d),A.deg(r.d)),type:'rationnelle'};}
    var fe=formeExp(ast);
    if(fe){var N2=fe.rf.n,D2=fe.rf.d,k=fe.k,t1=A.psub(A.pmul(A.pder(N2),D2),A.pmul(N2,A.pder(D2))),t2=A.pmul(A.pmul([k],N2),D2),num2=A.padd(t1,t2),den2=A.pmul(D2,D2),r2=A.rf(num2,den2);
      var ex='e^('+(k.n===1&&k.d===1?'':k.n===-1&&k.d===1?'−':A.qtxt(k))+'x)';
      return {num:r2.n,den:r2.d,rac:A.racines(r2.n),txt:(A.deg(r2.d)===0&&r2.d[0].n===1&&r2.d[0].d===1?'('+polyFmt(r2.n)+')':'('+polyFmt(r2.n)+')/('+polyFmt(r2.d)+')')+'·'+ex,type:'exp'};}
    return null;
  }
  function fraction(n,d,dd){return dd===0&&d==='1'?n:'('+n+')/('+d+')';}
  // ------------------------------------------------------------ nom exact d'un point critique (on préfère l'exact algébrique)
  function nomRac(x,exacts){if(exacts)for(var i=0;i<exacts.length;i++)if(exacts[i].txt&&Math.abs(exacts[i].x-x)<1e-7*Math.max(1,Math.abs(x)))return exacts[i].txt;return E.nom(x);}
  function valRac(x,exacts){if(exacts)for(var i=0;i<exacts.length;i++)if(Math.abs(exacts[i].x-x)<1e-7*Math.max(1,Math.abs(x)))return exacts[i].x;return E.snap(x);}
  // ------------------------------------------------------------ racines dans le domaine
  function racinesDom(h,dom,N){var out=[];dom.ivs.forEach(function(iv){if(iv.point)return;var a=Math.max(iv.a,-200),b=Math.min(iv.b,200);if(a>=b)return;
    var e=(b-a)*1e-9;E.racinesNum(h,a+(iv.a===a&&!iv.ac?e:0),b-(iv.b===b&&!iv.bc?e:0),N||8000).forEach(function(r){if(r>iv.a&&r<iv.b||(r===iv.a&&iv.ac)||(r===iv.b&&iv.bc))out.push(r);});});
    dom.ivs.forEach(function(iv){[[iv.a,iv.ac],[iv.b,iv.bc]].forEach(function(p){if(p[1]&&isFinite(p[0])&&Math.abs(h(p[0]))<1e-12)out.push(E.snap(p[0]));});});   // racine exactement sur une borne fermée
    out.sort(function(p,q){return p-q;});var o=[];out.forEach(function(v){if(!o.length||Math.abs(v-o[o.length-1])>1e-7*Math.max(1,Math.abs(v)))o.push(v);});return o;}
  function signeEn(h,x,dir,dom){var d=Math.max(1e-6,Math.abs(x)*1e-6),y=h(x+dir*d);if(!isFinite(y)||Math.abs(y)<1e-13){y=h(x+dir*d*30);}return sg(y);}
  // ------------------------------------------------------------ l'étude
  E.etudier=function(texte,opts){
    opts=opts||{};
    var brut=String(texte||'').replace(/θ/g,'t').replace(/\s+/g,' ').trim().replace(/^[a-z]\s*\(\s*x\s*\)\s*=/i,'').replace(/^y\s*=/i,'').trim();
    if(!brut)return {err:'Écris une fonction, par exemple f(x) = (x^2 - 1)/(x - 2).'};
    var ast;try{ast=M.parse(brut);}catch(e){return {err:e.message};}
    if(ast.t==='eq')return {err:'Écris la fonction sans signe =, par exemple (x^2 - 1)/(x - 2).'};
    var vs=M.vars(ast);if(vs.some(function(v){return v!=='x';}))return {err:'L\'étude porte sur une fonction de x seulement (j\'ai vu aussi : '+vs.filter(function(v){return v!=='x';}).join(', ')+').'};
    var cf=M.compiler(ast),F=function(x){return cf(x,0,0,{});};
    var R={entree:brut,expr:beau(M.aff(ast)),etapes:[],ast:ast};
    // --- période et fenêtre
    var T=E.periodeDe(ast,F),fen=opts.fen||null,auto=false;
    if(!fen&&T){fen={a:-T/2,b:T/2};auto=true;}
    R.periode=T;R.fen=fen;
    // --- domaine
    var dom=E.domaine(ast,F,fen);if(!dom.ivs.length)return {err:'Cette fonction n\'est définie en aucun point.'};
    R.dom=dom;R.domTxt=E.txtDomaine(dom);
    var rf=A.versRF(ast);R.rationnelle=!!rf;
    // --- parité
    R.parite=E.parite(dom,F).type;
    // --- dérivée
    var dAst;try{dAst=M.derivAst(ast);}catch(e){return {err:e.message};}
    var dc=M.compiler(dAst),dF=function(x){return dc(x,0,0,{});};
    var ex=derivExacte(ast);R.deriveeTxt=ex?ex.txt:beau(M.aff(dAst));R.deriveeExacte=!!ex;R.dTxtBrut=beau(M.aff(dAst));
    // --- points critiques
    var crit=[],exacts=ex?ex.rac:null;
    var racs=ex?ex.rac.map(function(z){return z.x;}).filter(function(x){return E.dansDomaine(dom,x);}):racinesDom(dF,dom);
    racs.forEach(function(x){var v=valRac(x,exacts);if(E.dansDomaine(dom,v))crit.push({x:v,nom:nomRac(x,exacts),type:'critique'});});
    // points anguleux (valeur absolue) : dérivée à gauche ≠ dérivée à droite
    (function w(n){if(!n)return;if(n.t==='f'&&n.n==='abs'){var h=M.compiler(n.a[0]);E.racinesNum(function(x){return h(x,0,0,{});},-200,200,8000).forEach(function(c){c=E.snap(c);
        var hh=1e-6,dl=(F(c)-F(c-hh))/hh,dr=(F(c+hh)-F(c))/hh;if(E.dansDomaine(dom,c)&&isFinite(dl)&&isFinite(dr)&&Math.abs(dl-dr)>1e-3*(1+Math.abs(dl)+Math.abs(dr))&&!crit.some(function(q){return q.type==='angle'&&Math.abs(q.x-c)<1e-7;}))crit.push({x:c,nom:E.nom(c),type:'angle',gauche:dl,droite:dr});});}
      if(n.l)w(n.l);if(n.r)w(n.r);if(n.x)w(n.x);if(n.a)n.a.forEach(w);})(ast);
    crit=crit.filter(function(c){return c.type==='angle'||!crit.some(function(q){return q.type==='angle'&&Math.abs(q.x-c.x)<1e-7*Math.max(1,Math.abs(c.x));});});   // dérivée « nulle » = artefact de signe(0)
    crit.sort(function(p,q){return p.x-q.x;});
    // --- points de rupture du tableau
    var bp=[];function addBp(x,kind,extra){var b=bp.filter(function(q){return Math.abs(q.x-x)<1e-7*Math.max(1,Math.abs(x));})[0];if(!b){b={x:x,kinds:{}};bp.push(b);}b.kinds[kind]=1;if(extra)for(var k in extra)b[k]=extra[k];}
    dom.ivs.forEach(function(iv){if(isFinite(iv.a))addBp(iv.a,'borne');if(isFinite(iv.b))addBp(iv.b,'borne');});
    dom.exclus.forEach(function(e){if(!fen||(e.x>fen.a-1e-9&&e.x<fen.b+1e-9))addBp(e.x,'exclu');});
    crit.forEach(function(c){addBp(c.x,c.type==='angle'?'angle':'critique',{nom:c.nom});});
    bp.sort(function(p,q){return p.x-q.x;});bp.forEach(function(b){b.nom=b.nom||E.nom(b.x);b.dans=E.dansDomaine(dom,b.x);});
    // --- bornes de l'étude : -∞ / +∞ ou premiers/derniers points
    var gauche=dom.ivs[0].a,droite=dom.ivs[dom.ivs.length-1].b;
    var cols=[];       // colonnes : {t:'pt',x,...} et {t:'iv',a,b,signe,sens}
    var xs=[gauche].concat(bp.map(function(b){return b.x;}).filter(function(x){return x>gauche&&x<droite;}),[droite]);
    xs=xs.filter(function(x,i){return i===0||Math.abs(x-xs[i-1])>1e-9;});
    for(var i=0;i<xs.length-1;i++){var a=xs[i],b=xs[i+1],m=(a===-INF)?b-1:(b===INF?a+1:(a+b)/2);
      var dansIv=E.dansDomaine(dom,m)&&dom.ivs.some(function(v){return m>v.a&&m<v.b;});
      cols.push({t:'iv',a:a,b:b,vide:!dansIv,m:m,signe:dansIv?sg(dF(m)):null});}
    // fusion : un point critique entre deux intervalles de même signe n'est pas un extremum
    crit.forEach(function(c){var k=-1;cols.forEach(function(v,i){if(Math.abs(v.b-c.x)<1e-9)k=i;});
      if(c.type==='angle'){c.extremum=(cols[k]&&cols[k+1]&&cols[k].signe*cols[k+1].signe<0)?(cols[k].signe>0?'maximum':'minimum'):null;return;}
      if(k>=0&&cols[k+1]&&!cols[k].vide&&!cols[k+1].vide){var s1=cols[k].signe,s2=cols[k+1].signe;c.extremum=s1>0&&s2<0?'maximum':s1<0&&s2>0?'minimum':null;c.y=F(c.x);}});
    R.crit=crit;R.cols=cols;R.bp=bp;
    // --- limites
    function lim(a,dir){var l=E.limiteNum(F,a,dir);if(l.kind==='aucune')return l;return l;}
    var lims=[];
    dom.ivs.forEach(function(iv){if(iv.point)return;
      if(iv.a===-INF)lims.push({x:-INF,dir:1,l:lim(-INF,1),role:'borne'});else if(!iv.ac)lims.push({x:iv.a,dir:1,l:lim(iv.a,1),role:'borne'});
      if(iv.b===INF)lims.push({x:INF,dir:-1,l:lim(INF,1),role:'borne'});else if(!iv.bc)lims.push({x:iv.b,dir:-1,l:lim(iv.b,-1),role:'borne'});});
    R.lims=lims;
    // --- nature des valeurs exclues : pôle, trou, saut
    R.exclus=dom.exclus.map(function(e){var l=lim(e.x,-1),r=lim(e.x,1);var nat='autre';
      if(l.kind==='inf'||r.kind==='inf')nat='pôle';else if(l.kind==='fini'&&r.kind==='fini')nat=(Math.abs(l.val-r.val)<1e-6*Math.max(1,Math.abs(l.val)))?'trou':'saut';
      return {x:e.x,nom:E.nom(e.x),src:e.src,g:l,d:r,nature:nat};});
    // --- zéros et ordonnée à l'origine
    var zex=rf?A.racines(rf.n):null;
    R.zeros=racinesDom(F,dom).map(function(x){var v=valRac(x,zex);return {x:v,nom:nomRac(x,zex)};});
    R.y0=E.dansDomaine(dom,0)?F(0):null;
    // --- extremums
    R.extrema=crit.filter(function(c){return c.extremum;}).map(function(c){var y=F(c.x),r=E.reconnaitre(y,1e-8);return {x:c.x,nom:c.nom,type:c.extremum,y:y,yTxt:r.t,angle:c.type==='angle'};});
    // --- asymptotes
    var as=[];
    R.exclus.forEach(function(e){if(e.nature==='pôle')as.push({type:'verticale',x:e.x,eq:'x = '+e.nom,g:e.g,d:e.d});});
    dom.ivs.forEach(function(iv){[['a',iv.a,iv.ac,1],['b',iv.b,iv.bc,-1]].forEach(function(p){var x=p[1];if(!isFinite(x)||p[2])return;if(R.exclus.some(function(e){return Math.abs(e.x-x)<1e-9;}))return;
      var l=lim(x,p[3]);if(l.kind==='inf')as.push({type:'verticale',x:x,eq:'x = '+E.nom(x),g:p[3]<0?l:null,d:p[3]>0?l:null});});});
    function brancheInf(sign){
      var ok=sign>0?(droite===INF):(gauche===-INF);if(!ok)return;var l=E.limiteNum(F,sign*INF,1);
      if(l.kind==='fini'){var pos=posRel(function(x){return F(x)-l.val;},sign);as.push({type:'horizontale',y:l.val,eq:'y = '+l.txt,en:sign>0?'+∞':'−∞',pos:pos});}
      else if(l.kind==='inf'){var ra=E.limiteNum(function(x){return F(x)/x;},sign*INF,1);
        if(ra.kind==='fini'&&Math.abs(ra.val)>1e-9){var a=ra.val,rb=E.limiteNum(function(x){return F(x)-a*x;},sign*INF,1);
          if(rb.kind==='fini'){var av=a,bv=rb.val;if(rf){var qr=A.pdivmod(rf.n,rf.d).q;if(A.deg(qr)===1){av=A.qnum(qr[1]);bv=A.qnum(qr[0]);}}
            av=E.snap(av);bv=E.snap(bv);var pos2=posRel(function(x){return F(x)-(av*x+bv);},sign);
            as.push({type:'oblique',a:av,b:bv,eq:'y = '+eqOb(av,bv),en:sign>0?'+∞':'−∞',pos:pos2});}}}
    }
    function eqOb(a,b){var s=(a===1?'':a===-1?'−':E.nom(a)+(/[√π]|e/.test(E.nom(a))?'·':''))+'x';if(Math.abs(b)>1e-12)s+=(b>0?' + ':' − ')+E.nom(Math.abs(b));return s;}
    function posRel(h,sign){var s=null;                  // signe de l'écart, sur plusieurs valeurs de x (évite les dépassements de capacité)
      for(var i=0,ts=[10,30,100,1e3,1e4,1e5];i<ts.length;i++){var v=h(sign*ts[i]);if(!isFinite(v)||v===0)continue;var q=v>0?1:-1;if(s===null)s=q;else if(s!==q)return null;}
      return s===null?null:(s>0?'au-dessus':'au-dessous');}
    brancheInf(-1);brancheInf(1);
    // fusion des asymptotes horizontales/obliques identiques aux deux infinis
    var fus=[];as.forEach(function(a){var d=fus.filter(function(b){return b.type===a.type&&b.eq===a.eq;})[0];if(d){d.en2=a.en;d.pos2=a.pos;}else fus.push(a);});R.asympt=fus;
    // --- dérivée seconde, inflexions, convexité
    var d2Ast,d2c,d2F=function(){return NaN;};try{d2Ast=M.derivAst(dAst);d2c=M.compiler(d2Ast);d2F=function(x){return d2c(x,0,0,{});};}catch(e){d2Ast=null;}
    var infl=[];racinesDom(d2F,dom).forEach(function(x){var v=E.snap(x);if(!isFinite(F(v)))return;if(dom.ivs.some(function(iv){return (isFinite(iv.a)&&E.egal(v,iv.a))||(isFinite(iv.b)&&E.egal(v,iv.b));}))return;var sl=signeEn(d2F,v,-1,dom),sr=signeEn(d2F,v,1,dom);
      if(sl*sr<0)infl.push({x:v,nom:E.nom(v),y:F(v),yTxt:E.reconnaitre(F(v),1e-8).t,pente:dF(v)});});
    R.infl=infl;R.d2Txt=d2Ast?beau(M.aff(d2Ast)):'';
    var pts=[gauche].concat(infl.map(function(p){return p.x;}),dom.exclus.map(function(e){return e.x;}),[droite]).filter(function(x){return x>=gauche&&x<=droite;}).sort(function(p,q){return p-q;});
    pts=pts.filter(function(x,i){return i===0||Math.abs(x-pts[i-1])>1e-9;});var conv=[];
    for(var j=0;j<pts.length-1;j++){var a2=pts[j],b2=pts[j+1],m2=a2===-INF?b2-1:(b2===INF?a2+1:(a2+b2)/2);if(!dom.ivs.some(function(v){return m2>v.a&&m2<v.b;}))continue;
      var s=sg(d2F(m2));if(s)conv.push({a:a2,b:b2,sens:s>0?'convexe':'concave'});}
    R.conv=conv;
    // --- vue conseillée pour le dessin
    R.vue=vueConseillee(R,F);
    R.F=F;R.dF=dF;R.d2F=d2F;
    if(E._redige)E._redige(R);
    return R;
  };
  // ------------------------------------------------------------ fenêtre de dessin
  function vueConseillee(R,F){
    var xs=[0];R.zeros.forEach(function(z){xs.push(z.x);});R.crit.forEach(function(c){xs.push(c.x);});R.infl.forEach(function(c){xs.push(c.x);});R.exclus.forEach(function(e){xs.push(e.x);});
    R.dom.ivs.forEach(function(iv){if(isFinite(iv.a))xs.push(iv.a);if(isFinite(iv.b))xs.push(iv.b);});
    xs=xs.filter(isFinite);var lo=Math.min.apply(null,xs),hi=Math.max.apply(null,xs);var span=Math.max(hi-lo,2),pad=Math.max(1,span*0.45);
    var x0=lo-pad,x1=hi+pad;if(R.fen){if(isFinite(R.fen.a))x0=Math.min(x0,R.fen.a-0.3);if(isFinite(R.fen.b))x1=Math.max(x1,R.fen.b+0.3);}
    var ys=[];for(var i=0;i<=400;i++){var x=x0+(x1-x0)*i/400,y=F(x);if(isFinite(y)&&R.dom.ivs.some(function(v){return x>=v.a&&x<=v.b;}))ys.push(y);}
    R.crit.forEach(function(c){var y=F(c.x);if(isFinite(y))ys.push(y);});R.zeros.length&&ys.push(0);
    ys.sort(function(p,q){return p-q;});var y0=ys.length?ys[Math.floor(ys.length*0.04)]:-3,y1=ys.length?ys[Math.ceil(ys.length*0.96)-1]:3;
    R.crit.forEach(function(c){var y=F(c.x);if(isFinite(y)){y0=Math.min(y0,y);y1=Math.max(y1,y);}});
    if(y1-y0<1){var c=(y0+y1)/2;y0=c-1;y1=c+1;}var py=(y1-y0)*0.18;return {x0:x0,x1:x1,y0:y0-py,y1:y1+py};
  }
  function src(a){return a;}
  E._beau=beau;E._derivExacte=derivExacte;E._racinesDom=racinesDom;
})(ETU);

(function(E){
  var M=MOTEUR,A=ALG,INF=Infinity;
  var beau=E._beau;
  function ft(x){return x===INF?'+∞':x===-INF?'−∞':E.nom(x);}
  function mm(s){return '<span class="m">'+s+'</span>';}
  function b(s){return '<b>'+s+'</b>';}
  function p(s){return '<p>'+s+'</p>';}
  function ivTxt(a,bb,ac,bc){return (ac&&isFinite(a)?'[':']')+ft(a)+' ; '+ft(bb)+(bc&&isFinite(bb)?']':'[');}
  function eg(x,v){return Math.abs(x-v)<1e-9*Math.max(1,Math.abs(x));}
  function dans(R,x){return isFinite(x)&&E.dansDomaine(R.dom,x);}
  function fx(R,x){return E.reconnaitre(R.F(x),1e-8).t;}
  // ------------------------------------------------------------ justification d'une limite
  function ptDeg(q){return A.deg(q);}
  function raison(R,x,dir,l){
    var rf=A.versRF(R.ast);
    if(l.kind==='aucune')return 'Quand '+mm('x')+' varie, '+mm('f(x)')+' oscille sans se stabiliser : il n\'y a pas de limite.';
    if(rf&&(x===INF||x===-INF)){var N=rf.n,D=rf.d,dn=ptDeg(N),dd=ptDeg(D);
      if(dn<0)return 'Le numérateur est nul.';
      var an=A.qnum(N[dn]),bn=A.qnum(D[dd]);
      if(dn<dd)return 'Le degré du numérateur ('+dn+') est <b>inférieur</b> à celui du dénominateur ('+dd+') : le quotient tend vers 0.';
      if(dn===dd)return 'Les degrés sont égaux ('+dn+') : la limite est le quotient des coefficients dominants, '+mm(E.nom(an)+' / '+E.nom(bn))+' = '+mm(l.txt)+'.';
      var k=dn-dd;return 'En l\'infini, une fraction rationnelle se comporte comme le quotient de ses termes de plus haut degré : '+mm(beau('('+E.nom(an)+'x^'+dn+')/('+E.nom(bn)+'x^'+dd+')')+' = '+(an/bn===1?'':E.nom(an/bn))+(k===1?'x':beau('x^'+k)))+' → '+mm(l.txt)+'.';}
    if(rf){var xv=x;var Dx=A.peval(rf.d,xv),Nx=A.peval(rf.n,xv);
      if(l.kind==='inf'&&Math.abs(Dx)<1e-9){var sd=signe(function(t){return A.peval(rf.d,t);},xv,dir),sn=Nx>0?1:-1;
        return 'En '+mm(E.nom(xv))+', le numérateur vaut '+mm(E.nom(Nx))+' ('+(sn>0?'positif':'négatif')+') et le dénominateur tend vers 0 par valeurs '+(sd>0?'positives':'négatives')+' ('+mm('0'+(sd>0?'⁺':'⁻'))+'). Le quotient tend donc vers '+mm(l.txt)+'.';}
      if(l.kind==='fini'&&Math.abs(Dx)>1e-9)return 'La fonction est continue en '+mm(ft(xv))+' : on remplace '+mm('x')+' par '+mm(ft(xv))+'.';}
    var ast=R.ast,ex=E.contient(ast,['exp']),ln=E.contient(ast,['ln','log']),rac=E.contient(ast,['sqrt']);
    if((x===INF||x===-INF)&&(ex||(JSON.stringify(ast).indexOf('"nom":"e"')>=0)))return 'Par <b>croissances comparées</b>, l\'exponentielle l\'emporte sur toute puissance de '+mm('x')+' en +∞ (et '+mm('e')+'<sup>x</sup> tend vers 0 en −∞).';
    if(ln)return 'Par <b>croissances comparées</b>, '+mm('ln(x)')+' est négligeable devant toute puissance de '+mm('x')+' en +∞, et tend vers −∞ en 0⁺.';
    if(rac&&(x===INF||x===-INF))return 'On factorise par le terme dominant sous la racine : '+mm('√(x²·(…))=|x|·√(…)')+'.';
    return 'On calcule '+mm('f(x)')+' pour des valeurs de '+mm('x')+' de plus en plus '+((x===INF||x===-INF)?'grandes':'proches de '+ft(x))+' : '+(l.kind==='fini'?'elles se rapprochent de '+mm(l.txt)+'.':'elles deviennent de plus en plus '+(l.val>0?'grandes':'petites')+'.');
  }
  function signe(h,x,dir){var d=Math.max(1e-6,Math.abs(x)*1e-6),y=h(x+dir*d);return y>0?1:-1;}
  // ------------------------------------------------------------ groupes de monotonie
  function groupes(R){
    var g=[];R.cols.forEach(function(c){if(c.vide||c.signe===null||c.signe===0)return;
      var last=g[g.length-1];var pt=R.bp.filter(function(q){return Math.abs(q.x-c.a)<1e-9;})[0];
      if(last&&last.sens===c.signe&&eg(last.b,c.a)&&dans(R,c.a)&&!(pt&&pt.kinds.exclu))last.b=c.b;else g.push({a:c.a,b:c.b,sens:c.signe});});
    g.forEach(function(q){q.ac=isFinite(q.a)&&dans(R,q.a);q.bc=isFinite(q.b)&&dans(R,q.b);});return g;
  }
  function listeIv(l){return l.map(function(q){return mm(ivTxt(q.a,q.b,q.ac,q.bc));}).join(' et sur ');}
  // ------------------------------------------------------------ règle de dérivation
  function regle(ast){
    if(ast.t==='b'&&(ast.o==='+'||ast.o==='-'))return 'La fonction est une <b>somme</b> : on dérive terme à terme, '+mm('(u + v)′ = u′ + v′')+'.';
    if(ast.t==='b'&&ast.o==='*')return 'La fonction est un <b>produit</b> : '+mm('(u·v)′ = u′·v + u·v′')+'.';
    if(ast.t==='b'&&ast.o==='/')return 'La fonction est un <b>quotient</b> : '+mm('(u/v)′ = (u′·v − u·v′) / v²')+'.';
    if(ast.t==='b'&&ast.o==='^')return 'La fonction est une <b>puissance</b> : '+mm('(xⁿ)′ = n·xⁿ⁻¹')+' (et '+mm('(uⁿ)′ = n·u′·uⁿ⁻¹')+' si la base est une expression).';
    if(ast.t==='f')return 'La fonction est <b>composée</b> : '+mm('(g∘u)′ = u′·g′(u)')+'.';
    if(ast.t==='u')return 'On dérive l\'opposé : '+mm('(−u)′ = −u′')+'.';
    return 'On applique les formules de dérivation usuelles.';
  }
  // ------------------------------------------------------------ tableau de variations (modèle de données)
  function tableau(R){
    var pts=[],iv=R.cols;
    for(var i=0;i<iv.length;i++)pts.push(iv[i].a);pts.push(iv[iv.length-1].b);
    var cols=[];
    pts.forEach(function(x,k){
      var left=k>0?iv[k-1]:null,right=k<iv.length?iv[k]:null,pt=R.bp.filter(function(q){return Math.abs(q.x-x)<1e-9;})[0],crit=R.crit.filter(function(c){return Math.abs(c.x-x)<1e-9;})[0];
      var inf=!isFinite(x),dd=!inf&&dans(R,x),excl=R.exclus.filter(function(e){return Math.abs(e.x-x)<1e-9;})[0];
      var c={kind:'pt',x:x,txt:inf?(x>0?'+∞':'−∞'):E.nom(x),fp:'',gauche:null,droite:null,val:null};
      var ls=left&&!left.vide?left.signe:null,rs=right&&!right.vide?right.signe:null;
      if(!inf){if(crit)c.fp=crit.type==='angle'?'‖':'0';else if(!dd)c.fp='‖';}
      function posG(s){return s>0?'haut':s<0?'bas':'milieu';}function posD(s){return s>0?'bas':s<0?'haut':'milieu';}
      function lim(xx,dir){var L=R.lims.filter(function(q){return q.x===xx&&(isFinite(xx)?q.dir===dir:true);})[0];if(L)return L.l.txt;var e=E.limiteNum(R.F,xx,dir);return e.txt;}
      if(inf){var L=lim(x,x>0?-1:1);if(x<0)c.val={txt:L,pos:rs>0?'bas':'haut'};else c.val={txt:L,pos:ls>0?'haut':'bas'};}
      else if(dd){var vtxt=fx(R,x);
        if(ls!==null&&rs!==null)c.val={txt:vtxt,pos:ls>0&&rs<0?'haut':ls<0&&rs>0?'bas':'milieu'};
        else if(ls!==null)c.val={txt:vtxt,pos:ls>0?'haut':'bas'};else if(rs!==null)c.val={txt:vtxt,pos:rs>0?'bas':'haut'};else c.val={txt:vtxt,pos:'milieu'};}
      else{if(ls!==null)c.gauche={txt:lim(x,-1),pos:posG(ls)};if(rs!==null)c.droite={txt:lim(x,1),pos:posD(rs)};}
      cols.push(c);
      if(k<iv.length){var v=iv[k];cols.push({kind:'iv',vide:v.vide,signe:v.signe===null?'':(v.signe>0?'+':v.signe<0?'−':'0'),sens:v.vide||v.signe===null?'':(v.signe>0?'↗':v.signe<0?'↘':'→'),a:v.a,b:v.b});}
    });
    return cols;
  }
  // ------------------------------------------------------------ rédaction
  E._redige=function(R){
    var et=[],ast=R.ast;
    // 1. domaine
    var src=[];E.collecte(ast,src);var vus={},phr=[];
    src.forEach(function(s){var g=beau(M.aff(s.g)),k=s.src+g;if(vus[k])return;vus[k]=1;
      var z=R.dom.cands.filter(function(c){return true;});
      if(s.src==='denominateur')phr.push('Un dénominateur ne peut pas être nul : il faut '+mm(g+' ≠ 0')+'.');
      else if(s.src==='racine')phr.push('Sous une racine carrée, il faut '+mm(g+' ≥ 0')+'.');
      else if(s.src==='logarithme')phr.push('Le logarithme n\'existe que pour un nombre strictement positif : '+mm(g+' &gt; 0')+'.');
      else if(s.src==='tangente')phr.push('La tangente n\'existe pas quand '+mm('cos('+g+') = 0')+'.');
      else if(s.src==='arc')phr.push('Pour arcsin ou arccos, il faut '+mm('−1 ≤ '+g.replace(/ [−+] 1$/,'')+' ≤ 1')+'.');
      else if(s.src==='puissance')phr.push('Une puissance à exposant variable exige une base strictement positive : '+mm(g+' &gt; 0')+'.');});
    var h1='';if(!phr.length)h1+=p('Il n\'y a aucune division par une expression qui s\'annule, aucune racine ni logarithme : '+mm('f')+' est définie pour tous les réels.');else phr.forEach(function(t){h1+=p(t);});
    R.exclus.forEach(function(e){if(e.nature==='trou'){var rf=A.versRF(ast);h1+=p('En '+mm('x = '+e.nom)+', le numérateur et le dénominateur s\'annulent tous les deux : après simplification'+(rf?', '+mm('f(x) = '+beau(A.ptxt(rf.n))+(A.deg(rf.d)>0?' / '+beau(A.ptxt(rf.d)):''))+' pour '+mm('x ≠ '+e.nom):'')+'. La courbe a un <b>trou</b> en ce point (pas une asymptote).');}});
    if(R.fen)h1+=p(R.periode?'Comme '+mm('f')+' est périodique, on l\'étudie sur une seule période.':'On étudie '+mm('f')+' sur '+mm(ivTxt(R.fen.a,R.fen.b,true,true))+'.');
    h1+=p('Donc '+mm('D<sub>f</sub> = '+R.domTxt)+'.');
    et.push({id:'def',titre:'Ensemble de définition',html:h1});
    // 2. parité, période
    var h2='';
    if(R.periode)h2+=p(mm('f(x + '+E.nom(R.periode)+') = f(x)')+' : la fonction est <b>périodique</b> de période '+mm(E.nom(R.periode))+'. On l\'étudie sur '+mm(ivTxt(R.fen.a,R.fen.b,true,true))+' puis on prolonge la courbe par translation.');
    if(R.parite==='paire')h2+=p('Le domaine est symétrique par rapport à 0 et '+mm('f(−x) = f(x)')+' : '+mm('f')+' est <b>paire</b>. Sa courbe est symétrique par rapport à l\'axe des ordonnées.');
    else if(R.parite==='impaire')h2+=p('Le domaine est symétrique par rapport à 0 et '+mm('f(−x) = −f(x)')+' : '+mm('f')+' est <b>impaire</b>. Sa courbe est symétrique par rapport à l\'origine.');
    else h2+=p('On compare '+mm('f(−x)')+' avec '+mm('f(x)')+' : '+(isSym(R)?'ils ne sont ni égaux ni opposés, donc ':'le domaine n\'est pas symétrique par rapport à 0, donc ')+mm('f')+' n\'est <b>ni paire ni impaire</b>.');
    et.push({id:'sym',titre:'Parité et périodicité',html:h2});
    // 3. limites
    var h3='';
    R.lims.forEach(function(L){var lab=!isFinite(L.x)?(L.x>0?'+∞':'−∞'):ft(L.x)+(L.dir>0?'⁺':'⁻');
      h3+=p(mm('lim<sub>x→'+lab+'</sub> f(x) = '+L.l.txt)+'<br><span class="why">'+raison(R,L.x,L.dir,L.l.kind==='aucune'?L.l:L.l)+'</span>');});
    R.exclus.forEach(function(e){if(e.nature==='trou'){h3+=p(mm('lim<sub>x→'+e.nom+'</sub> f(x) = '+e.g.txt)+'<br><span class="why">Des deux côtés, '+mm('f(x)')+' se rapproche de '+mm(e.g.txt)+' : c\'est la valeur manquante du trou.</span>');return;}
      ['g','d'].forEach(function(k){var l=e[k],dir=k==='g'?-1:1;h3+=p(mm('lim<sub>x→'+e.nom+(dir>0?'⁺':'⁻')+'</sub> f(x) = '+l.txt)+'<br><span class="why">'+raison(R,e.x,dir,l)+'</span>');});});
    if(!h3)h3=p('Le domaine est un intervalle fermé et borné : aucune limite à calculer.');
    et.push({id:'lim',titre:'Limites aux bornes',html:h3});
    // 4. dérivée
    var h4=p(regle(ast))+p(mm('f′(x) = '+R.deriveeTxt));
    if(!R.deriveeExacte)h4+=p('<span class="why">Forme obtenue par le calcul formel (pas toujours factorisée). Pour étudier son signe, on cherche ses zéros puis on teste chaque intervalle.</span>');
    else h4+=p('<span class="why">Le signe de '+mm('f′')+' est celui de son numérateur (le dénominateur'+(R.deriveeTxt.indexOf('/')>=0?' est un carré, donc positif':' ')+').</span>');
    et.push({id:'der',titre:'Dérivée',html:h4});
    // 5. variations
    var h5='',zs=R.crit.filter(function(c){return c.type==='critique';});
    if(zs.length)h5+=p(mm('f′(x) = 0')+' pour '+zs.map(function(c){return mm('x = '+c.nom);}).join(', ')+'.');else h5+=p(mm('f′')+' ne s\'annule jamais sur le domaine.');
    R.crit.filter(function(c){return c.type==='angle';}).forEach(function(c){h5+=p('En '+mm('x = '+c.nom)+', '+mm('f')+' n\'est <b>pas dérivable</b> : la courbe a un point anguleux (pente à gauche '+mm(E.nom(c.gauche))+', pente à droite '+mm(E.nom(c.droite))+').');});
    var gr=groupes(R),cr=gr.filter(function(q){return q.sens>0;}),de=gr.filter(function(q){return q.sens<0;});
    if(cr.length)h5+=p(mm('f′ &gt; 0')+' sur '+listeIv(cr)+' : '+mm('f')+' est <b>croissante</b>.');
    if(de.length)h5+=p(mm('f′ &lt; 0')+' sur '+listeIv(de)+' : '+mm('f')+' est <b>décroissante</b>.');
    R.extrema.forEach(function(e){h5+=p('<b>'+(e.type==='maximum'?'Maximum':'Minimum')+' local</b> en '+mm('x = '+e.nom)+' : '+mm('f('+e.nom+') = '+e.yTxt)+(e.yTxt!==E.dec(e.y)&&!/^[−\d]/.test(e.yTxt)?' ≈ '+E.dec(e.y):(/[√πe/]/.test(e.yTxt)?' ≈ '+E.dec(e.y):''))+'.');});
    zs.forEach(function(c){if(!c.extremum)h5+=p('<span class="why">En '+mm('x = '+c.nom)+', '+mm('f′')+' s\'annule sans changer de signe : ce n\'est pas un extremum.</span>');});
    et.push({id:'var',titre:'Signe de f′ et variations',html:h5});
    // 6. tableau
    R.tab=tableau(R);
    et.push({id:'tab',titre:'Tableau de variations',html:p('On résume le signe de '+mm('f′')+' et les variations de '+mm('f')+' dans un tableau. Les flèches montrent le sens de variation ; les valeurs aux bornes sont les limites calculées plus haut.')});
    // 7. asymptotes
    var h7='';
    R.asympt.forEach(function(a){
      if(a.type==='verticale'){var g=a.g?a.g.txt:null,d=a.d?a.d.txt:null;h7+=p('<b>Asymptote verticale</b> '+mm(a.eq)+' : '+(g?mm('lim<sub>x→'+E.nom(a.x)+'⁻</sub> f(x) = '+g):'')+(g&&d?' et ':'')+(d?mm('lim<sub>x→'+E.nom(a.x)+'⁺</sub> f(x) = '+d):'')+'. La courbe se rapproche de la droite sans la toucher.');}
      else if(a.type==='horizontale'){h7+=p('<b>Asymptote horizontale</b> '+mm(a.eq)+' en '+mm(a.en+(a.en2&&a.en2!==a.en?' et '+a.en2:''))+' : '+mm('lim f(x) = '+E.nom(a.y))+'.'+(a.pos?' La courbe est <b>'+a.pos+'</b> de cette droite.':''));}
      else if(a.type==='oblique'){h7+=p('<b>Asymptote oblique</b> '+mm(a.eq)+' en '+mm(a.en+(a.en2&&a.en2!==a.en?' et '+a.en2:''))+' : '+mm('lim [f(x) − ('+a.eq.replace('y = ','')+')] = 0')+'.'+(R.rationnelle?' On l\'obtient par la <b>division euclidienne</b> du numérateur par le dénominateur.':'')+(a.pos?' La courbe est <b>'+a.pos+'</b> de cette droite en '+a.en+(a.pos2&&a.en2&&a.pos2!==a.pos?', <b>'+a.pos2+'</b> en '+a.en2:'')+'.':''));}
    });
    if(!h7)h7=p('Aucune asymptote : pas de limite infinie en un point fini, et pas de comportement rectiligne à l\'infini.');
    et.push({id:'asy',titre:'Asymptotes',html:h7});
    // 8. convexité
    var h8='';
    if(R.d2Txt)h8+=p(mm('f″(x) = '+R.d2Txt));
    if(R.infl.length)R.infl.forEach(function(q){h8+=p('<b>Point d\'inflexion</b> en '+mm('x = '+q.nom)+' : '+mm('f″')+' s\'annule en changeant de signe, et '+mm('f('+q.nom+') = '+q.yTxt)+'. La tangente (pente '+mm(E.nom(q.pente))+') traverse la courbe.');});
    else h8+=p('<span class="why">'+mm('f″')+' ne change pas de signe : pas de point d\'inflexion.</span>');
    var cv=R.conv.filter(function(q){return q.sens==='convexe';}),cc=R.conv.filter(function(q){return q.sens==='concave';});
    if(cv.length)h8+=p('<b>Convexe</b> (la courbe est au-dessus de ses tangentes) sur '+cv.map(function(q){return mm(ivTxt(q.a,q.b,dans(R,q.a),dans(R,q.b)));}).join(' et sur ')+'.');
    if(cc.length)h8+=p('<b>Concave</b> (la courbe est au-dessous de ses tangentes) sur '+cc.map(function(q){return mm(ivTxt(q.a,q.b,dans(R,q.a),dans(R,q.b)));}).join(' et sur ')+'.');
    et.push({id:'cvx',titre:'Convexité et inflexions',html:h8});
    // 9. points remarquables et courbe
    var h9='';
    if(R.y0!==null)h9+=p('<b>Ordonnée à l\'origine</b> : '+mm('f(0) = '+E.reconnaitre(R.y0,1e-8).t)+'.');
    h9+=p(R.zeros.length?'<b>Intersections avec l\'axe des abscisses</b> ('+mm('f(x) = 0')+') : '+R.zeros.map(function(z){return mm('x = '+z.nom);}).join(', ')+'.':'La courbe <b>ne coupe pas</b> l\'axe des abscisses.');
    h9+=p('On place les asymptotes, les points remarquables, puis on trace la courbe en suivant le tableau de variations.');
    et.push({id:'cb',titre:'Courbe représentative',html:h9});
    R.etapes=et;
  };
  E._raison=raison;
  function isSym(R){return !R.dom.ivs.length?true:(function(){var ok=true;for(var k=1;k<=30;k++){var x=k*0.317+0.05;if(E.dansDomaine(R.dom,x)!==E.dansDomaine(R.dom,-x)){ok=false;break;}}return ok;})();}
})(ETU);

var ENO=(function(){
  var M=MOTEUR,A=ALG,E=ETU,INF=Infinity,beau=E._beau;
  function mm(s){return '<span class="m">'+s+'</span>';}function p(s){return '<p>'+s+'</p>';}
  function sansAcc(s){return s.normalize('NFD').replace(/[\u0300-\u036f]/g,'');}
  // ---------------------------------------------------------------- normalisation (texte tapé, collé ou lu par OCR)
  function norm(t){
    t=String(t||'').replace(/\r/g,'\n');
    for(var j=0;j<3;j++)t=t.replace(/\^\{([^{}]*)\}/g,'^($1)');
    for(var i=0;i<4;i++)t=t.replace(/\\frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}/g,'(($1)/($2))');
    t=t.replace(/\\sqrt\s*\{([^{}]*)\}/g,'sqrt($1)').replace(/\\left|\\right/g,'').replace(/\\cdot|\\times/g,'*').replace(/\\infty/g,'∞').replace(/\\pi/g,'π').replace(/\\leq?\b/g,'<=').replace(/\\geq?\b/g,'>=')
      .replace(/\^\{([^{}]*)\}/g,'^($1)').replace(/\\([a-zA-Z]+)/g,'$1').replace(/\{/g,'(').replace(/\}/g,')');
    t=t.replace(/[×·⋅]/g,'*').replace(/÷/g,'/').replace(/[−–—‑]/g,'-').replace(/＝/g,'=').replace(/≤/g,'<=').replace(/≥/g,'>=').replace(/[′’ʼ]/g,"'")
      .replace(/²/g,'^2').replace(/³/g,'^3').replace(/⁴/g,'^4').replace(/√\s*\(/g,'sqrt(').replace(/√\s*([A-Za-z0-9.]+)/g,'sqrt($1)').replace(/[ \t\u00a0]+/g,' ');
    return t;
  }
  function virg(s){return s.replace(/(\d),(\d)/g,'$1.$2');}
  function valeur(s){s=virg(String(s).trim()).replace(/\+?\s*∞|inf(?:ini)?/gi,function(m){return m.replace(/∞|inf(?:ini)?/i,'1e99');});
    try{var v=M.compiler(M.parse(s))(0,0,0,{});return Math.abs(v)>=1e90?(v>0?INF:-INF):v;}catch(e){return NaN;}}
  function lireFen(s){var m=/(?:sur|dans|pour\s+x\s*(?:∈|dans|appartenant\s+a))\s*([\[\]])\s*([^;\[\]]+?)\s*[;,]\s*([^;\[\]]+?)\s*([\[\]])/i.exec(sansAcc(s).length===s.length?s:s);
    if(!m)return null;var a=valeur(m[2]),b=valeur(m[3]);if(isNaN(a)||isNaN(b)||a>=b)return null;if(a===-INF&&b===INF)return null;return {a:a,b:b};}
  // ---------------------------------------------------------------- extraction de l'expression
  var JET=/^(?:[0-9x+\-*\/^()=<>.,π∞|!y]|sin|cos|tan|asin|acos|atan|sinh|cosh|tanh|exp|ln|log|sqrt|abs|pi|e|f|g|h)+$/;
  function exprDe(seg){
    var toks=seg.replace(/\s+/g,' ').trim().split(' '),best='',cur=[];
    function fin(){var s=cur.join(' ').trim();if(s&&/[x0-9]/.test(s)&&/[+\-*\/^=<>()]|\d/.test(s)&&s.length>best.length&&!/^[\d.,]+$/.test(s)||(s&&/^[\d.,]+$/.test(s)&&!best&&false))best=s;cur=[];}
    toks.forEach(function(t){var u=t.replace(/[.;:?!]+$/,'');var ponct=t!==u;if(u&&JET.test(u)){cur.push(u);if(ponct)fin();}else fin();});fin();
    return best;
  }
  function nettoyer(s){return virg(String(s)).replace(/\s*[.;]\s*$/,'').replace(/^\s*[a-z]\s*\(\s*x\s*\)\s*=\s*/i,'').replace(/^\s*y\s*=\s*/i,'').trim();}
  function defFonction(t){var m=/(^|[^'a-zA-Z])([a-hk-z])\s*\(\s*x\s*\)\s*=\s*([^\n]+)/.exec(t);if(!m)return null;var e=m[3];e=e.replace(/\s+(sur|pour|dans|avec|ou|et|ou bien|definie|où)\s+.*$/i,'');
    var q=exprDe(e)||e;return {nom:m[2],expr:nettoyer(q)};}
  // ---------------------------------------------------------------- reconnaissance de la tâche
  var VERBES=[
    ['signe',/signe de|tableau de signes?|etudier le signe|etude du signe/],
    ['etude',/etudi(er|e|ez)\b.*(fonction|\bf\b|\bg\b|\bh\b)|etude (complete |entiere )?(de|d')\s*(la )?(fonction|\bf\b)|tableau de variations?|sens de variation|variations? de/],
    ['limite',/\blimites?\b|\blim\b|tend vers|aux bornes/],
    ['deriver',/deriv(er|ee|ez|e)\b|f\s*'\s*\(x\)/],
    ['inequation',/inequation|resou(dre|s|dez).*(<|>)|\bsolutions? de\b.*(<|>)/],
    ['resoudre',/resou(dre|s|dez)|resolution|solutions? de|trouver (les )?(valeurs? de )?x|determiner (les )?(solutions?|racines?)|equation/],
    ['factoriser',/factoris/],['developper',/develop|reduire|simplifi/],
    ['integrale',/integrale|primitive|∫/],['tracer',/tracer|representer|courbe|graphique/],['calculer',/calcul(er|ez)|evaluer|combien (vaut|font)|determiner la valeur/]
  ];
  var LIB={etude:'Étudier la fonction',signe:'Étudier le signe',limite:'Calculer une limite',deriver:'Dériver',inequation:'Résoudre l\'inéquation',resoudre:'Résoudre l\'équation',factoriser:'Factoriser',developper:'Développer / réduire',integrale:'Intégrale / primitive',tracer:'Tracer la courbe',calculer:'Calculer'};
  function typeDe(seg,expr){var s=sansAcc(seg.toLowerCase());for(var i=0;i<VERBES.length;i++)if(VERBES[i][1].test(s))return VERBES[i][0];
    if(expr&&/^\s*[a-hk-z]\s*\(\s*x\s*\)\s*=/.test(expr))return null;
    if(expr){if(/<=|>=|<|>/.test(expr))return 'inequation';if(/=/.test(expr)&&/x/.test(expr))return 'resoudre';}return null;}
  function cibles(seg){var s=seg,out=[];
    var re=/(?:en|vers|→|->)\s*(?:l'?\s*)?([+-]?\s*(?:∞|infini|inf|[0-9.,π]+))\s*([+-])?/gi,m;
    while((m=re.exec(s))){var raw=m[1].replace(/\s+/g,'');var inf=/∞|inf/i.test(raw);var x=inf?(raw[0]==='-'?-INF:INF):valeur(raw);if(isNaN(x))continue;
      var dir=m[2]==='+'?1:m[2]==='-'?-1:0;out.push({x:x,dir:dir});}
    return out;}
  // analyse complète d'un énoncé -> {fonction, taches:[{id,type,libelle,expr,fen,cibles,brut}], incertain}
  function analyser(texte){
    var T=norm(texte),res={brut:texte,fonction:null,taches:[],incertain:false};
    var fen=lireFen(T),def=defFonction(T);if(def)res.fonction=def;
    var lignes=T.split('\n').map(function(l){return l.trim();}).filter(Boolean),segs=[],cur=null;
    lignes.forEach(function(l){if(/^(\d+\s*[\).]|[a-z]\s*\)|[-•*]\s|question\s*\d+|exercice\s*\d*)/i.test(l)){cur={t:l};segs.push(cur);}else if(cur&&segs.length)cur.t+=' '+l;else segs.push({t:l,entete:true});});
    var corps=segs.filter(function(s){return !s.entete;});if(!corps.length)corps=[{t:lignes.join(' ')}];
    corps.forEach(function(sg,i){
      var seg=sg.t.replace(/^(\d+\s*[\).]|[a-z]\s*\)|[-•*]|question\s*\d+|exercice\s*\d*)\s*/i,'');
      var ex=exprDe(seg),t=typeDe(seg,ex),devine=!typeDe(seg,'');      // devine : aucun verbe reconnu, la tâche est une supposition
      var lf=lireFen(seg)||fen;
      var utilF=res.fonction&&seg.indexOf(res.fonction.expr)<0;                          // f est définie ailleurs (en-tête) : on la remplace
      var exS=ex||'';
      if(utilF&&/(^|[^a-zA-Z])[a-hk-z]\s*'\s*\(\s*x\s*\)/.test(seg)&&['signe','resoudre','inequation','limite','etude','tracer'].indexOf(t||'')>=0){      // f'(x) : on dérive f
        try{exS=M.aff(M.derivAst(M.parse(res.fonction.expr)));}catch(e){}}
      else if(utilF&&exS)exS=exS.replace(new RegExp('(^|[^A-Za-z])'+res.fonction.nom+'\\s*\\(\\s*x\\s*\\)','g'),function(m,a){return a+'('+res.fonction.expr+')';});
      var fx=nettoyer(exS);
      if(!t&&res.fonction){t='etude';devine=true;}
      if(!t)return;
      var needF=['etude','signe','limite','deriver','tracer','integrale'].indexOf(t)>=0;
      var e=(fx&&(!needF||/x/.test(fx)))?fx:(res.fonction?res.fonction.expr:fx);
      if(!e)return;
      if(devine)res.incertain=true;
      res.taches.push({id:i+1,type:t,libelle:LIB[t],expr:e,fen:lf,cibles:cibles(seg),brut:seg});
    });
    if(!res.taches.length){res.incertain=true;var g=res.fonction?res.fonction.expr:(exprDe(T.replace(/\n/g,' '))?nettoyer(exprDe(T.replace(/\n/g,' '))):'');
      if(g){res.taches.push({id:1,type:/=/.test(g)&&!res.fonction?'resoudre':'etude',libelle:'',expr:g,fen:fen,cibles:[],brut:T});res.taches[0].libelle=LIB[res.taches[0].type];}}
    else if(!res.taches.some(function(t){return t.type;}))res.incertain=true;
    var seuls=corps.length===1&&!def&&res.taches.length&&!typeDe(corps[0].t,'');if(seuls)res.incertain=true;
    return res;
  }
  // ================================================================ exécution des tâches
  function ptxt(q){return beau(A.ptxt(q));}
  function ivs(parts){return parts.length?parts.join(' ∪ '):'∅';}
  // ---- résoudre une équation
  function resoudre(expr){
    var ast;try{ast=M.parse(expr);}catch(e){return {err:e.message};}
    if(ast.t!=='eq')return {err:'Je n\'ai pas trouvé de signe « = » : écris une équation, par exemple x^2 - 5x + 6 = 0.'};
    var vs=M.vars(ast);if(vs.some(function(v){return v!=='x';}))return {err:'Je résous les équations d\'inconnue x seulement.'};
    var diff={t:'b',o:'-',l:ast.l,r:ast.r},rf=A.versRF(diff),h='',sol=[];
    h+=p('Équation : '+mm(beau(M.aff(ast.l))+' = '+beau(M.aff(ast.r))));
    if(rf){
      var N=rf.n,D=rf.d,dn=A.deg(N);
      var F0=M.compiler(diff),dm0=E.domaine(diff,function(x){return F0(x,0,0,{});},null),inter={};
      if(dm0.exclus.length){dm0.exclus.forEach(function(e){inter[e.x.toFixed(9)]=1;});h+=p('<b>Valeurs interdites</b> (un dénominateur s\'annule) : '+dm0.exclus.map(function(e){return mm('x ≠ '+E.nom(e.x));}).join(', ')+'. On les écarte des solutions.');}
      h+=p('On se ramène à '+mm(ptxt(N)+' = 0')+(A.deg(D)>0?' (une fraction est nulle quand son numérateur est nul)':'')+'.');
      if(dn<0)return {html:h+p('Tous les réels sont solutions (l\'équation est une identité).'),sol:'ℝ'};
      if(dn===0)return {html:h+p('Cette égalité est impossible : <b>aucune solution</b>.'),sol:'∅'};
      var R=A.racines(N);
      if(dn===1){var a=N[1],b=N[0];h+=p('Équation du 1er degré : '+mm('a x + b = 0')+' avec '+mm('a = '+A.qtxt(a)+'  et  b = '+A.qtxt(b))+'.')+p(mm('x = −b / a = '+A.qtxt(A.qdiv(A.qsub(A.Q(0),b),a))));}
      else if(dn===2){var qa=N[2],qb=N[1],qc=N[0],qd=A.qsub(A.qmul(qb,qb),A.qmul(A.Q(4),A.qmul(qa,qc)));
        h+=p('Trinôme du 2ᵈ degré '+mm('a x² + b x + c = 0')+' avec '+mm('a = '+A.qtxt(qa)+', b = '+A.qtxt(qb)+', c = '+A.qtxt(qc))+'.')+p('Discriminant : '+mm('Δ = b² − 4ac = '+A.qtxt(qd)));
        h+=p(qd.n>0?'Δ &gt; 0 : deux solutions réelles, '+mm('x = (−b ± √Δ) / (2a)')+'.':qd.n===0?'Δ = 0 : une solution double, '+mm('x = −b / (2a)')+'.':'Δ &lt; 0 : <b>aucune solution réelle</b>.');}
      else{h+=p('Équation de degré '+dn+' : on cherche d\'abord les <b>racines rationnelles</b> (diviseurs du terme constant sur diviseurs du coefficient dominant), puis on factorise.');}
      R.forEach(function(z){if(inter[z.x.toFixed(9)])return;sol.push(z);});
      if(!sol.length)h+=p('<b>Aucune solution réelle.</b>');
      else{h+=p('<b>Solutions</b> : '+sol.map(function(z){return mm('x = '+(z.txt||E.nom(z.x))+(z.txt&&!/^−?\d+$/.test(z.txt)?' ≈ '+E.dec(z.x):''))+(z.mult>1?' (racine d\'ordre '+z.mult+')':'');}).join(' ; ')+'.');
        var ff=M.compiler(diff),ok=sol.every(function(z){var v=ff(z.x,0,0,{});return !isFinite(v)||Math.abs(v)<1e-8;});h+=p('<span class="why">Vérification en remplaçant '+mm('x')+' dans l\'équation : '+(ok?'✔ les deux côtés sont égaux.':'à contrôler.')+'</span>');}
      return {html:h,sol:sol.length?'{'+sol.map(function(z){return z.txt||E.nom(z.x);}).join(' ; ')+'}':'∅'};
    }
    // équation non polynomiale : résolution numérique
    var f=M.compiler(diff),F=function(x){return f(x,0,0,{});},z=E.racinesNum(F,-100,100,20000).map(E.snap).filter(function(x){return isFinite(F(x))||true;});
    h+=p('Cette équation n\'est pas polynomiale : je la résous <b>numériquement</b> sur '+mm('[−100 ; 100]')+' en cherchant les valeurs où '+mm('f(x) = gauche − droite')+' s\'annule.');
    h+=z.length?p('<b>Solutions</b> : '+z.map(function(x){return mm('x = '+E.nom(x)+(E.reconnaitre(x).exact?'':'')) ;}).join(' ; ')+'.'):p('<b>Aucune solution</b> trouvée sur cet intervalle.');
    return {html:h,sol:z.length?'{'+z.map(E.nom).join(' ; ')+'}':'∅'};
  }
  // ---- inéquation et signe
  function signeTable(F,dom,racs){
    var pts=[-INF].concat(racs,[INF]).sort(function(a,b){return a-b;}),out=[];
    for(var i=0;i<pts.length-1;i++){var a=pts[i],b=pts[i+1],m=a===-INF?b-1:b===INF?a+1:(a+b)/2;var v=F(m);out.push({a:a,b:b,s:isFinite(v)?(v>0?1:v<0?-1:0):null});}
    return out;}
  function inequation(expr,mode){
    var m=/^(.*?)(<=|>=|<|>)(.*)$/.exec(expr),op,l,r;
    if(m){l=m[1];op=m[2];r=m[3];}else if(mode==='signe'){l=expr;op='>';r='0';}else return {err:'Je n\'ai pas trouvé de signe < ou > : écris par exemple x^2 - 3x + 2 > 0.'};
    var ast;try{ast=M.parse('('+l.replace(/^\s*[a-z]\s*\(\s*x\s*\)\s*=\s*/i,'')+')-('+r+')');}catch(e){return {err:e.message};}
    var vs=M.vars(ast);if(vs.some(function(v){return v!=='x';}))return {err:'Je résous les inéquations d\'inconnue x seulement.'};
    var f=M.compiler(ast),F=function(x){return f(x,0,0,{});},dom=E.domaine(ast,F,null),racs=[];
    E._racinesDom(F,dom).forEach(function(x){racs.push(E.snap(x));});dom.exclus.forEach(function(e){if(racs.every(function(q){return Math.abs(q-e.x)>1e-9;}))racs.push(e.x);});racs.sort(function(a,b){return a-b;});
    var tab=signeTable(F,dom,racs),h='';
    h+=p('On étudie le signe de '+mm('f(x) = '+beau(M.aff(M.simpAst(ast))))+(mode==='signe'?'':', puis on lit les solutions de '+mm('f(x) '+op.replace('<=','≤').replace('>=','≥')+' 0')+'.'));
    if(racs.length)h+=p('Valeurs où le signe peut changer : '+racs.map(function(x){return mm('x = '+E.nom(x));}).join(', ')+'.');
    h+='<ul>'+tab.map(function(q){return '<li>sur '+mm(']'+E.nom(q.a)+' ; '+E.nom(q.b)+'[')+' : '+(q.s===null?'non défini':q.s>0?'<b>f(x) &gt; 0</b>':q.s<0?'<b>f(x) &lt; 0</b>':'f(x) = 0')+'</li>';}).join('')+'</ul>';
    if(mode==='signe')return {html:h,sol:''};
    var strict=op==='<'||op==='>',veut=op[0]==='>'?1:-1,pieces=[];
    tab.forEach(function(q,i){if(q.s===veut)pieces.push({a:q.a,b:q.b,ac:false,bc:false});});
    racs.forEach(function(x){var ok=!strict&&isFinite(F(x))&&Math.abs(F(x))<1e-9&&E.dansDomaine(dom,x);if(!ok)return;
      var g=pieces.filter(function(q){return Math.abs(q.b-x)<1e-9;})[0],d=pieces.filter(function(q){return Math.abs(q.a-x)<1e-9;})[0];
      if(g&&d){g.b=d.b;g.bc=d.bc;pieces.splice(pieces.indexOf(d),1);}else if(g)g.bc=true;else if(d)d.ac=true;else pieces.push({a:x,b:x,ac:true,bc:true});});
    pieces.sort(function(a,b){return a.a-b.a;});
    var txt=ivs(pieces.map(function(q){return q.a===q.b?'{'+E.nom(q.a)+'}':(q.ac?'[':']')+E.nom(q.a)+' ; '+E.nom(q.b)+(q.bc?']':'[');}));
    h+=p('<b>Ensemble des solutions</b> : '+mm('S = '+txt)+'.');return {html:h,sol:txt};
  }
  // ---- dériver, avec la règle utilisée
  function deriver(expr){
    var ast;try{ast=M.parse(expr);}catch(e){return {err:e.message};}
    if(ast.t==='eq')return {err:'Écris la fonction sans « = ».'};
    var d;try{d=M.derivAst(ast);}catch(e){return {err:e.message};}
    var h=p('Fonction : '+mm('f(x) = '+beau(M.aff(ast))));
    function dd(n){return beau(M.aff(M.derivAst(n)));}
    function aff(n){return beau(M.aff(n));}
    if(ast.t==='b'&&(ast.o==='+'||ast.o==='-'))h+=p('<b>Somme</b> : on dérive chaque terme.')+p(mm('u = '+aff(ast.l)+',  u′ = '+dd(ast.l)))+p(mm('v = '+aff(ast.r)+',  v′ = '+dd(ast.r)))+p(mm('(u '+ast.o+' v)′ = u′ '+ast.o+' v′'));
    else if(ast.t==='b'&&ast.o==='*')h+=p('<b>Produit</b> : '+mm('(u·v)′ = u′v + uv′')+'.')+p(mm('u = '+aff(ast.l)+',  u′ = '+dd(ast.l)))+p(mm('v = '+aff(ast.r)+',  v′ = '+dd(ast.r)));
    else if(ast.t==='b'&&ast.o==='/')h+=p('<b>Quotient</b> : '+mm('(u/v)′ = (u′v − uv′) / v²')+'.')+p(mm('u = '+aff(ast.l)+',  u′ = '+dd(ast.l)))+p(mm('v = '+aff(ast.r)+',  v′ = '+dd(ast.r)));
    else if(ast.t==='f')h+=p('<b>Fonction composée</b> : '+mm('(g(u))′ = u′ · g′(u)')+'.')+p(mm('u = '+aff(ast.a[0])+',  u′ = '+dd(ast.a[0])));
    else if(ast.t==='b'&&ast.o==='^')h+=p('<b>Puissance</b> : '+mm('(uⁿ)′ = n u′ uⁿ⁻¹')+' (ou '+mm('(aᵘ)′ = u′ ln(a) aᵘ')+' si l\'exposant contient x).');
    else h+=p('On applique les formules usuelles.');
    var ex=E._derivExacte(ast);h+=p('<b>Résultat</b> : '+mm('f′(x) = '+(ex?ex.txt:beau(M.aff(d)))));
    if(ex&&ex.txt!==beau(M.aff(d)))h+=p('<span class="why">Forme brute du calcul formel : '+mm(beau(M.aff(d)))+'.</span>');
    return {html:h,sol:ex?ex.txt:beau(M.aff(d))};
  }
  // ---- limite
  function limite(expr,cibles){
    var ast;try{ast=M.parse(expr);}catch(e){return {err:e.message};}
    var f=M.compiler(ast),F=function(x){return f(x,0,0,{});},R={ast:ast},h=p('Fonction : '+mm('f(x) = '+beau(M.aff(ast)))),sol=[];
    var cs=cibles&&cibles.length?cibles:[{x:INF,dir:0},{x:-INF,dir:0}];
    cs.forEach(function(c){var dirs=c.dir?[c.dir]:(isFinite(c.x)?[-1,1]:[1]);dirs.forEach(function(d){var l=E.limiteNum(F,c.x,d),lab=!isFinite(c.x)?(c.x>0?'+∞':'−∞'):E.nom(c.x)+(c.dir?(d>0?'⁺':'⁻'):(dirs.length>1?(d>0?'⁺':'⁻'):''));
      h+=p(mm('lim<sub>x→'+lab+'</sub> f(x) = '+l.txt)+'<br><span class="why">'+E._raison(R,c.x,d,l)+'</span>');sol.push(lab+': '+l.txt);});});
    return {html:h,sol:sol.join(' ; ')};
  }
  // ---- factoriser, développer
  function polyDe(expr){var ast;try{ast=M.parse(expr);}catch(e){return null;}if(ast.t==='eq')return null;var rf=A.versRF(ast);return rf?{ast:ast,rf:rf}:null;}
  function factoriser(expr){
    var o=polyDe(expr);if(!o)return {err:'Je factorise les polynômes et fractions rationnelles en x.'};
    var N=o.rf.n,D=o.rf.d,dn=A.deg(N),h=p('Expression : '+mm(beau(M.aff(o.ast))));
    if(dn<1)return {html:h+p('C\'est déjà une constante ou un monôme : rien à factoriser.'),sol:ptxt(N)};
    var R=A.racines(N),rat=R.filter(function(z){return z.exact&&!/√/.test(z.txt||'');}),lead=N[dn],rest=N.slice(),fac=[];
    rat.forEach(function(z){var r=A.versQ(z.x);if(!r)return;for(var k=0;k<z.mult;k++)rest=A.pdivmod(rest,[A.qsub(A.Q(0),r),A.Q(1)]).q;fac.push({r:r,m:z.mult});});
    var out=(lead.n===1&&lead.d===1&&!fac.length?'':'');
    var c=rest.length?rest[rest.length-1]:A.Q(1),pref=(c.n===1&&c.d===1)?'':(c.n===-1&&c.d===1?'−':'('+A.qtxt(c)+')');
    var parts=fac.map(function(f){var s='(x '+(f.r.n<0?'+ ':'− ')+A.qtxt(A.Q(Math.abs(f.r.n),f.r.d))+')';return f.m>1?s+beau('^'+f.m):s;});
    var tail=A.deg(rest)>0?rest.slice():[];if(tail.length){var cc=tail[tail.length-1];tail=A.pdivmod(tail,[cc]).q;}
    if(tail.length&&A.deg(tail)>0)parts.push('('+ptxt(tail)+')');
    var s=pref+parts.join('');if(!parts.length)s=ptxt(N);
    h+=p('Racines rationnelles du numérateur : '+(rat.length?rat.map(function(z){return mm(z.txt);}).join(', '):'aucune')+' (théorème des racines rationnelles).');
    if(A.deg(rest)===2){var dq=A.qsub(A.qmul(rest[1],rest[1]),A.qmul(A.Q(4),A.qmul(rest[2],rest[0])));h+=p('Le trinôme restant '+mm(ptxt(rest))+' a pour discriminant '+mm('Δ = '+A.qtxt(dq))+(dq.n<0?' &lt; 0 : il ne se factorise plus dans ℝ.':dq.n===0?' = 0.':' &gt; 0 (racines irrationnelles).'));}
    var res=A.deg(D)>0?'('+s+')/('+ptxt(D)+')':s;h+=p('<b>Forme factorisée</b> : '+mm(res));
    return {html:h,sol:res};
  }
  function developper(expr){
    var o=polyDe(expr);if(!o)return {err:'Je développe les polynômes et fractions rationnelles en x.'};
    var h=p('Expression : '+mm(beau(M.aff(o.ast))));
    if(A.deg(o.rf.d)===0&&o.rf.d[0].n===1&&o.rf.d[0].d===1){h+=p('<b>Forme développée et réduite</b> : '+mm(ptxt(o.rf.n)));return {html:h,sol:ptxt(o.rf.n)};}
    var s='('+ptxt(o.rf.n)+') / ('+ptxt(o.rf.d)+')';h+=p('<b>Forme réduite</b> (numérateur et dénominateur développés, fraction simplifiée) : '+mm(s));return {html:h,sol:s};
  }
  // ---- intégrale / primitive
  function integrale(expr,seg){
    var ast;try{ast=M.parse(expr);}catch(e){return {err:e.message};}var rf=A.versRF(ast),h=p('Fonction : '+mm('f(x) = '+beau(M.aff(ast))));
    var bm=/de\s*([-+]?[\d.,π]+|[-+]?\w+)\s*(?:a|à)\s*([-+]?[\d.,π]+|[-+]?\w+)/i.exec(seg||'');
    var poly=rf&&A.deg(rf.d)===0&&rf.d[0].n===1&&rf.d[0].d===1,F=null;
    if(poly){F=rf.n.length?[A.Q(0)].concat(rf.n.map(function(c,i){return A.qdiv(c,A.Q(i+1));})):[];
      h+=p('<b>Primitive</b> (on augmente chaque exposant de 1 et on divise par le nouvel exposant) : '+mm('F(x) = '+ptxt(F)+' + C'));}
    else h+=p('Cette fonction n\'a pas de primitive polynomiale : je calcule l\'intégrale <b>numériquement</b> si des bornes sont données.');
    var sol=poly?'F(x) = '+ptxt(F)+' + C':'';
    if(bm){var a=valeur(bm[1]),b=valeur(bm[2]);if(isFinite(a)&&isFinite(b)){var v;
      if(poly){var qa=A.versQ(a),qb=A.versQ(b);if(qa&&qb){var ex=A.qsub(A.evalQ(F,qb),A.evalQ(F,qa));v=A.qnum(ex);h+=p('<b>Intégrale</b> : '+mm('F('+E.nom(b)+') − F('+E.nom(a)+') = '+A.qtxt(ex)));sol='∫ = '+A.qtxt(ex);}}
      if(v===undefined){var r=M.calculer('int('+expr+';x;'+a+';'+b+')');v=r.v;h+=p('<b>Intégrale</b> (calcul numérique) : '+mm('∫<sub>'+E.nom(a)+'</sub><sup>'+E.nom(b)+'</sup> f(x) dx ≈ '+E.dec(v)+(E.reconnaitre(v,1e-6).exact?' = '+E.nom(v):'')));sol='∫ ≈ '+E.dec(v);}}}
    return {html:h,sol:sol};
  }
  function calculer(expr){
    var r;try{r=M.calculer(expr);}catch(e){return {err:e.message};}var n=E.reconnaitre(r.v,1e-9);
    return {html:p(mm(beau(expr)+' = '+n.t)+(n.exact&&!/^−?\d+$/.test(n.t)?' ≈ '+E.dec(r.v):'')),sol:n.t};
  }
  // ---------------------------------------------------------------- point d'entrée
  function executer(t){
    var e=t.expr,r;
    switch(t.type){
      case 'resoudre':return resoudre(e);case 'inequation':return inequation(e,'ineq');case 'signe':return inequation(e,'signe');
      case 'deriver':return deriver(e);case 'limite':return limite(e,t.cibles);case 'factoriser':return factoriser(e);case 'developper':return developper(e);
      case 'integrale':return integrale(e,t.brut);case 'calculer':return calculer(e);
      case 'etude':case 'tracer':return {delegue:t.type};
    }
    return {err:'Je n\'ai pas compris ce qui est demandé.'};
  }
  return {norm:norm,analyser:analyser,executer:executer,exprDe:exprDe,lireFen:lireFen,defFonction:defFonction,LIB:LIB,_valeur:valeur};
})();

var ETP=(function(){
  var E=ETU,N=ENO,M=MOTEUR,INF=Infinity;
  var S={hist:[],texte:'',ana:null,vue:'saisie',R:null,k:0,t:0,play:false,vit:1,res:null,libre:[],msg:''},cv=null,cx=null,W=0,H=0,dpr=1,raf=0,last=0,pause=0,svT=0;
  var ORD={def:0,sym:1,lim:2,der:3,var:4,tab:5,asy:6,cvx:7,cb:8};
  var C={curve:'#00f0ff',up:'#39ff88',down:'#ff3b5c',asy:'#ff2bd6',pt:'#ffd400',conv:'#4dabff',conc:'#ffb000',grid:'#1f1a3c',axe:'#6a5fa8',txt:'#c9c5f5'};
  function $(i){return document.getElementById(i);}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function sauver(){clearTimeout(svT);svT=setTimeout(function(){try{LK.ev({a:'etu',k:'save',d:JSON.stringify({hist:S.hist.slice(0,10)})});}catch(e){}},300);}
  // ================================================================ écran
  var EXEMPLES=['Étudier la fonction f(x) = (x^2 - 1)/(x - 2)','Étudier f(x) = x*exp(-x)','Résoudre x^2 - 5x + 6 = 0','Dériver f(x) = x^2 * ln(x)','Calculer la limite de ln(x)/x en +∞','Résoudre l\'inéquation x^2 - 3x + 2 > 0','Factoriser x^3 - x'];
  function rendre(){
    cancelAnimationFrame(raf);raf=0;
    var h='<div class="etu-in"><textarea id="etuIn" rows="3" placeholder="Tape ou colle un énoncé : « Étudier la fonction f(x) = … », « Résoudre … », « Dériver … »">'+esc(S.texte)+'</textarea>'+
      '<div class="atl-row"><div class="atl-add" style="flex:1;padding:12px" onclick="ETP.analyser()">▶ ANALYSER</div><div class="atl-add" style="background:#1b1738;color:var(--cy);border-color:var(--cy)" onclick="ETP.scanner()">📷</div><div class="atl-add" style="background:#1b1738;color:var(--cy);border-color:var(--cy)" onclick="ETP.vider()">✕</div></div></div>';
    if(S.msg)h+='<div class="atl-msg ko" style="display:block">'+esc(S.msg)+'</div>';
    if(S.vue==='saisie'){
      h+='<div class="atl-sec">Exemples</div><div class="gra-ex">'+EXEMPLES.map(function(t,i){return '<span onclick="ETP.exemple('+i+')">'+esc(t)+'</span>';}).join('')+'</div>';
      if(S.hist.length){h+='<div class="atl-sec">Récents</div>';S.hist.slice(0,6).forEach(function(t,i){h+='<div class="atl-mod" onclick="ETP.recent('+i+')"><b>'+esc(t.length>70?t.slice(0,70)+'…':t)+'</b></div>';});}
    }else if(S.vue==='taches'){h+=tachesHtml();}
    else if(S.vue==='resultat'){h+='<div class="etu-res">'+S.res.html+'</div><div class="atl-big sec" style="text-align:center" onclick="ETP.versTaches()">‹ AUTRES ACTIONS</div>';}
    else if(S.vue==='etude'){h+=viewerHtml();}
    $('etuCorps').innerHTML=h;
    if(S.vue==='etude')montrerEtude();
  }
  function tachesHtml(){
    var a=S.ana,h='';
    if(!a.taches.length)return '<div class="atl-vide">Je n\'ai rien trouvé à faire dans ce texte. Écris par exemple « Étudier la fonction f(x) = x^2 - 3x + 2 » ou « Résoudre 2x + 3 = 11 ».</div>';
    h+='<div class="atl-sec">'+(a.incertain?'Que veux-tu faire ?':'Ce que j\'ai compris')+'</div>';
    if(a.fonction)h+='<div class="etu-fn">Fonction : <b>'+esc(a.fonction.nom+'(x) = '+a.fonction.expr)+'</b></div>';
    a.taches.forEach(function(t,i){h+='<div class="atl-card" onclick="ETP.faire('+i+')"><div class="atl-ci">'+icone(t.type)+'</div><div class="atl-cb"><b>'+esc(t.libelle)+'</b><small>'+esc(t.expr)+(t.fen?' · sur '+esc(E.txtDomaine({ivs:[{a:t.fen.a,b:t.fen.b,ac:isFinite(t.fen.a),bc:isFinite(t.fen.b)}]})):'')+'</small></div><span class="atl-tag">▶</span></div>';});
    if(a.incertain&&a.taches.length){var e=a.taches[0].expr;h+='<div class="atl-sec">Autres actions possibles</div><div class="gra-ex">'+autres(e).map(function(t){return '<span onclick="ETP.autre(\''+t[0]+'\')">'+esc(t[1])+'</span>';}).join('')+'</div>';}
    return h;
  }
  function autres(e){if(/<=|>=|<|>/.test(e))return [['inequation','Résoudre l\'inéquation']];if(/=/.test(e)&&!/^\s*[a-z]\s*\(\s*x\s*\)\s*=/.test(e))return [['resoudre','Résoudre l\'équation']];
    if(!/x/.test(e))return [['calculer','Calculer']];return [['etude','Étudier la fonction'],['deriver','Dériver'],['limite','Limites'],['signe','Signe'],['tracer','Tracer'],['factoriser','Factoriser'],['developper','Développer'],['integrale','Primitive']];}
  function icone(t){return {etude:'📈',signe:'±',limite:'→',deriver:'f′',resoudre:'x=',inequation:'<>',factoriser:'( )',developper:'✦',integrale:'∫',tracer:'🖊',calculer:'='}[t]||'•';}
  // ================================================================ actions
  function analyser(forced){
    var t=(typeof forced==='string'?forced:($('etuIn')?$('etuIn').value:S.texte)).trim();S.texte=t;S.msg='';
    if(!t){S.msg='Écris ou colle un énoncé.';rendre();return;}
    S.hist=[t].concat(S.hist.filter(function(x){return x!==t;})).slice(0,10);sauver();
    S.ana=N.analyser(t);
    if(S.ana.taches.length===1&&!S.ana.incertain){faireTache(S.ana.taches[0]);return;}
    S.vue='taches';rendre();
  }
  function faireTache(t){
    S.msg='';
    if(t.type==='etude'){var R=E.etudier(t.expr,{fen:t.fen||null});if(R.err){S.msg=R.err;S.vue='taches';if(!S.ana)S.ana={taches:[t],incertain:false};rendre();return;}
      S.R=R;S.k=0;S.t=0;S.play=true;S.vue='etude';rendre();return;}
    if(t.type==='tracer'){try{LK.ev({a:'etu',k:'graphe',expr:t.expr});}catch(e){}return;}
    var o=N.executer(t);if(o.err){S.msg=o.err;S.vue='taches';if(!S.ana)S.ana={taches:[t],incertain:false};rendre();return;}
    S.res={html:'<h4>'+esc(t.libelle)+'</h4>'+o.html};S.vue='resultat';rendre();
  }
  // ================================================================ lecteur animé de l'étude
  function viewerHtml(){
    var R=S.R,K=R.etapes.length,h='<div class="etu-v"><div class="etu-fn">'+esc('f(x) = '+R.expr)+(R.fen?' · sur '+esc(E.txtDomaine({ivs:[{a:R.fen.a,b:R.fen.b,ac:isFinite(R.fen.a),bc:isFinite(R.fen.b)}]})):'')+'</div>'+
      '<canvas id="etuCv"></canvas><div class="etu-ctl"><span onclick="ETP.aller(0)">⏮</span><span onclick="ETP.pas(-1)">◀</span><span id="etuPl" class="pl" onclick="ETP.lecture()">⏸</span><span onclick="ETP.pas(1)">▶</span><span onclick="ETP.aller(KFIN)">⏭</span><span id="etuVit" onclick="ETP.vitesse()">×1</span></div><div class="etu-dots" id="etuDots"></div><div id="etuNar" class="etu-nar"></div><div id="etuTab" class="etu-tab"></div></div>'+
      '<div class="atl-big sec" style="text-align:center" onclick="ETP.versTaches()">‹ AUTRES ACTIONS</div>';
    return h.replace('KFIN',String(K-1));
  }
  function montrerEtude(){
    cv=$('etuCv');if(!cv)return;var r=cv.getBoundingClientRect();W=Math.max(200,Math.round(r.width||cv.parentNode.clientWidth||340));H=Math.round(W*0.72);dpr=window.devicePixelRatio||1;
    cv.width=Math.round(W*dpr);cv.height=Math.round(H*dpr);cv.style.width=W+'px';cv.style.height=H+'px';cx=cv.getContext('2d');
    prepare();maj();last=0;dessiner();if(S.play)raf=requestAnimationFrame(boucle);
  }
  function maj(){
    var R=S.R,K=R.etapes.length,e=R.etapes[S.k];
    $('etuNar').innerHTML='<h4>'+(S.k+1)+' / '+K+' — '+esc(e.titre)+'</h4>'+e.html;
    var d='';for(var i=0;i<K;i++)d+='<i class="'+(i===S.k?'on':i<S.k?'fait':'')+'" onclick="ETP.aller('+i+')"></i>';$('etuDots').innerHTML=d;
    $('etuPl').textContent=S.play?'⏸':'▶';$('etuVit').textContent='×'+S.vit;
    tabRendre();
  }
  function dur(k){var R=S.R,id=R.etapes[k].id;if(id==='lim')return Math.min(9000,2200+1500*(R.lims.length+R.exclus.length));if(id==='var')return 4200;if(id==='cb')return 4500;if(id==='der')return 4200;return 3200;}
  function boucle(ts){
    raf=0;if(!S.play||S.vue!=='etude')return;if(!last)last=ts;var dt=ts-last;last=ts;
    if(pause>0){pause-=dt;}else{S.t+=dt*S.vit/dur(S.k);
      if(S.t>=1){S.t=1;if(S.k<S.R.etapes.length-1){S.k++;S.t=0;pause=600/S.vit;maj();}else{S.play=false;$('etuPl').textContent='▶';}}}
    dessiner();tabRendre();if(S.play)raf=requestAnimationFrame(boucle);
  }
  // ---- données du dessin
  var V=null;
  function prepare(){
    var R=S.R,v=R.vue;V={x0:v.x0,x1:v.x1,y0:v.y0,y1:v.y1,segs:[]};
    var n=Math.round(W*0.9);
    R.dom.ivs.forEach(function(iv){if(iv.point)return;var a=Math.max(iv.a,v.x0),b=Math.min(iv.b,v.x1);if(a>=b)return;var seg=[],prev=null;
      for(var i=0;i<=n;i++){var x=a+(b-a)*i/n,y=R.F(x);if(i===0&&iv.ac===false)continue;if(!isFinite(y)){if(seg.length>1)V.segs.push(seg);seg=[];prev=null;continue;}
        var yy=Math.max(v.y0-3*(v.y1-v.y0),Math.min(v.y1+3*(v.y1-v.y0),y));
        if(prev!==null&&Math.abs(yy-prev)>(v.y1-v.y0)*1.2){if(seg.length>1)V.segs.push(seg);seg=[];}
        seg.push({x:x,y:yy,d:R.dF(x),s:R.d2F(x)});prev=yy;}
      if(seg.length>1)V.segs.push(seg);});
  }
  function X(x){return (x-V.x0)/(V.x1-V.x0)*W;}function Y(y){return H-(y-V.y0)/(V.y1-V.y0)*H;}
  function pg(i){return S.k>i?1:S.k===i?S.t:0;}
  function ease(t){return t<0?0:t>1?1:t*t*(3-2*t);}
  function pt(x,y,r,col,fill){cx.beginPath();cx.arc(X(x),Y(y),r,0,6.2832);if(fill){cx.fillStyle=col;cx.fill();}else{cx.strokeStyle=col;cx.lineWidth=2;cx.stroke();}}
  function txt(s,x,y,col,al){cx.fillStyle=col||C.txt;cx.textAlign=al||'left';cx.fillText(s,x,y);}
  function courbe(col,rev,fonc,alpha){
    cx.lineWidth=2.4;cx.lineJoin='round';cx.globalAlpha=alpha===undefined?1:alpha;
    var xr=V.x0+(V.x1-V.x0)*rev;
    V.segs.forEach(function(sg){var cur=null;cx.beginPath();var pen=false;
      for(var i=0;i<sg.length;i++){var q=sg[i];if(q.x>xr)break;
        if(fonc){var c=fonc(q);if(c!==cur&&pen){cx.strokeStyle=cur;cx.stroke();cx.beginPath();cx.moveTo(X(sg[i-1].x),Y(sg[i-1].y));}cur=c;}
        if(!pen){cx.moveTo(X(q.x),Y(q.y));pen=true;}else cx.lineTo(X(q.x),Y(q.y));}
      cx.strokeStyle=fonc?(cur||col):col;cx.stroke();});
    cx.globalAlpha=1;
  }
  function dessiner(){
    if(!cx||!V)return;var R=S.R;cx.setTransform(dpr,0,0,dpr,0,0);cx.fillStyle='#07060f';cx.fillRect(0,0,W,H);cx.font='11px ui-monospace,monospace';
    // grille et axes
    var pas=pasNice((V.x1-V.x0)/7),pasy=pasNice((V.y1-V.y0)/6);cx.lineWidth=1;cx.strokeStyle=C.grid;cx.beginPath();
    for(var x=Math.ceil(V.x0/pas)*pas;x<=V.x1;x+=pas){cx.moveTo(Math.round(X(x))+.5,0);cx.lineTo(Math.round(X(x))+.5,H);}
    for(var y=Math.ceil(V.y0/pasy)*pasy;y<=V.y1;y+=pasy){cx.moveTo(0,Math.round(Y(y))+.5);cx.lineTo(W,Math.round(Y(y))+.5);}cx.stroke();
    cx.strokeStyle=C.axe;cx.lineWidth=1.4;cx.beginPath();if(V.x0<=0&&0<=V.x1){cx.moveTo(X(0),0);cx.lineTo(X(0),H);}if(V.y0<=0&&0<=V.y1){cx.moveTo(0,Y(0));cx.lineTo(W,Y(0));}cx.stroke();
    cx.fillStyle='#8f89c4';cx.textAlign='center';for(x=Math.ceil(V.x0/pas)*pas;x<=V.x1;x+=pas){if(Math.abs(x)<pas*1e-6)continue;cx.fillText(E.dec(x).replace(',0',''),X(x),Math.min(H-3,Math.max(11,Y(0)+12)));}
    // 0 déf : zones interdites et valeurs exclues
    var p0=ease(pg(0));
    if(p0>0){cx.fillStyle='rgba(255,59,92,'+(0.13*p0)+')';var gx=V.x0;R.dom.ivs.concat([{a:V.x1,b:V.x1}]).forEach(function(iv){var a=Math.max(iv.a,V.x0);if(a>gx){cx.fillRect(X(gx),0,X(Math.min(a,V.x1))-X(gx),H);}gx=Math.max(gx,Math.min(iv.b,V.x1));});
      cx.strokeStyle='rgba(255,59,92,'+(0.8*p0)+')';cx.setLineDash([5,4]);R.exclus.forEach(function(e){if(e.x<V.x0||e.x>V.x1)return;cx.beginPath();cx.moveTo(X(e.x),0);cx.lineTo(X(e.x),H*p0);cx.stroke();});cx.setLineDash([]);
      cx.fillStyle='rgba(255,140,160,'+p0+')';R.exclus.forEach(function(e){if(e.x>=V.x0&&e.x<=V.x1)txt('x ≠ '+E.nom(e.x),X(e.x)+4,13,'rgba(255,170,185,'+p0+')');});}
    // courbe discrète
    if(S.k>=0)courbe(C.curve,1,null,S.k<8?Math.max(0.2,0.3*pg(0)):1);
    // 1 sym
    var p1=pg(1);if(p1>0&&S.k===1||S.k>1&&(R.parite||R.periode)){var q=S.k===1?ease(p1):1;cx.lineWidth=2;
      if(R.parite==='paire'){cx.strokeStyle='rgba(255,43,214,'+q+')';cx.beginPath();cx.moveTo(X(0),0);cx.lineTo(X(0),H);cx.stroke();var a=Math.max(0.2,(V.x1-V.x0)*0.35*q),ya=R.F(a),yb=R.F(-a);if(isFinite(ya)&&isFinite(yb)){pt(a,ya,5,C.pt,true);pt(-a,yb,5,C.pt,true);cx.strokeStyle='rgba(255,212,0,.6)';cx.setLineDash([4,4]);cx.beginPath();cx.moveTo(X(-a),Y(yb));cx.lineTo(X(a),Y(ya));cx.stroke();cx.setLineDash([]);}}
      else if(R.parite==='impaire'){pt(0,0,8*q,C.asy,false);var a2=Math.max(0.2,(V.x1-V.x0)*0.3*q),y1=R.F(a2),y2=R.F(-a2);if(isFinite(y1)&&isFinite(y2)){pt(a2,y1,5,C.pt,true);pt(-a2,y2,5,C.pt,true);cx.strokeStyle='rgba(255,212,0,.6)';cx.setLineDash([4,4]);cx.beginPath();cx.moveTo(X(-a2),Y(y2));cx.lineTo(X(a2),Y(y1));cx.stroke();cx.setLineDash([]);}}
      if(R.periode&&R.fen){cx.strokeStyle='rgba(77,171,255,'+q+')';cx.setLineDash([3,4]);[R.fen.a,R.fen.b].forEach(function(x){cx.beginPath();cx.moveTo(X(x),0);cx.lineTo(X(x),H);cx.stroke();});cx.setLineDash([]);txt('période '+E.nom(R.periode),X(0),H-6,'rgba(120,190,255,'+q+')','center');}}
    // 2 limites : un point glisse le long de la courbe vers chaque borne
    var lims=R.lims.map(function(L){return {x:L.x,dir:L.dir,l:L.l};});R.exclus.forEach(function(e){if(e.nature!=='trou'){lims.push({x:e.x,dir:-1,l:e.g});lims.push({x:e.x,dir:1,l:e.d});}else lims.push({x:e.x,dir:-1,l:e.g});});
    var p2=pg(2);if(p2>0&&lims.length){var nL=lims.length,idx=Math.min(nL-1,Math.floor(p2*nL)),loc=S.k>2?1:(p2*nL-idx);
      lims.forEach(function(L,i){if(S.k===2&&i>idx)return;var f=(S.k===2&&i===idx)?ease(loc):1,xv;
        var cible=isFinite(L.x)?L.x:(L.x>0?V.x1:V.x0),dep=isFinite(L.x)?(L.x+L.dir*(V.x1-V.x0)*0.3):(L.x>0?V.x0+(V.x1-V.x0)*0.55:V.x0+(V.x1-V.x0)*0.45);
        xv=dep+(cible-dep)*f;if(isFinite(L.x))xv=L.x+L.dir*Math.abs(dep-L.x)*(1-f)+L.dir*1e-3;
        var yv=R.F(xv);if(!isFinite(yv))return;var yc=Math.max(V.y0-(V.y1-V.y0),Math.min(V.y1+(V.y1-V.y0),yv));
        pt(xv,yc,5,C.pt,true);cx.strokeStyle='rgba(255,212,0,.35)';cx.beginPath();cx.moveTo(X(xv),Y(yc));cx.lineTo(X(xv),Y(0));cx.stroke();
        if(f>0.7||S.k>2){var lab=(isFinite(L.x)?'x→'+E.nom(L.x)+(L.dir>0?'⁺':'⁻'):'x→'+(L.x>0?'+∞':'−∞'))+' : '+L.l.txt;var bx=Math.max(4,Math.min(W-6,X(xv)));txt(lab,bx,Math.max(14,Math.min(H-4,Y(yc)-9)),C.pt,bx>W*0.6?'right':'left');}});}
    // 3 dérivée : tangente qui glisse
    var p3=pg(3);if(S.k===3&&p3>0){var xs=tangX(p3);if(xs!==null){var y3=R.F(xs),d3=R.dF(xs);if(isFinite(y3)&&isFinite(d3)){var col=d3>1e-9?C.up:d3<-1e-9?C.down:'#fff',L2=0.12*(V.x1-V.x0),a1=X(xs-L2),a2=Y(y3-d3*L2),b1=X(xs+L2),b2=Y(y3+d3*L2);
        cx.strokeStyle=col;cx.lineWidth=2.6;cx.beginPath();cx.moveTo(a1,a2);cx.lineTo(b1,b2);cx.stroke();pt(xs,y3,5,col,true);txt('f′('+E.dec(xs).replace(',0','')+') = '+E.dec(d3)+(d3>1e-9?'  ↗':d3<-1e-9?'  ↘':'  →'),6,H-6,col);}}}
    // 4 variations : courbe colorée selon le signe de f′, extremums
    if(S.k>=4){var rv=S.k===4?ease(pg(4)):1;courbe(C.curve,rv,function(q){return q.d>1e-9?C.up:q.d<-1e-9?C.down:C.curve;},1);
      R.extrema.forEach(function(e){if(e.x<V.x0||e.x>V.x1||V.x0+(V.x1-V.x0)*rv<e.x)return;cx.strokeStyle='rgba(255,255,255,.5)';cx.lineWidth=1.5;cx.beginPath();cx.moveTo(X(e.x)-14,Y(e.y));cx.lineTo(X(e.x)+14,Y(e.y));cx.stroke();pt(e.x,e.y,6,C.pt,true);
        txt((e.type==='maximum'?'max ':'min ')+'('+e.nom+' ; '+e.yTxt+')',Math.max(4,Math.min(W-4,X(e.x))),Y(e.y)+(e.type==='maximum'?-10:18),C.pt,X(e.x)>W*0.65?'right':'left');});}
    // 6 asymptotes
    if(S.k>=6){var q6=S.k===6?ease(pg(6)):1;cx.lineWidth=2;R.asympt.forEach(function(a){cx.strokeStyle='rgba(255,43,214,'+(0.9*q6)+')';cx.setLineDash([7,5]);cx.beginPath();
        if(a.type==='verticale'){cx.moveTo(X(a.x),0);cx.lineTo(X(a.x),H*q6);cx.stroke();txt(a.eq,X(a.x)+4,H-6,'rgba(255,120,230,'+q6+')');}
        else{var xa=V.x0,xb=V.x0+(V.x1-V.x0)*q6,f=a.type==='horizontale'?function(){return a.y;}:function(x){return a.a*x+a.b;};cx.moveTo(X(xa),Y(f(xa)));cx.lineTo(X(xb),Y(f(xb)));cx.stroke();
          if(q6>0.6)txt(a.eq,6,Math.max(14,Math.min(H-4,Y(f(V.x0))-6)),'rgba(255,120,230,'+q6+')');}
        cx.setLineDash([]);});}
    // 7 convexité
    if(S.k>=7){var r7=S.k===7?ease(pg(7)):1;courbe(C.curve,r7,function(q){return q.s>1e-9?C.conv:q.s<-1e-9?C.conc:C.curve;},1);
      R.infl.forEach(function(q){if(q.x<V.x0||q.x>V.x1||V.x0+(V.x1-V.x0)*r7<q.x)return;var L3=0.1*(V.x1-V.x0);cx.strokeStyle='rgba(255,255,255,.55)';cx.lineWidth=1.5;cx.beginPath();cx.moveTo(X(q.x-L3),Y(q.y-q.pente*L3));cx.lineTo(X(q.x+L3),Y(q.y+q.pente*L3));cx.stroke();pt(q.x,q.y,6,C.asy,true);txt('inflexion',X(q.x)+8,Y(q.y)-8,C.asy);});}
    // 8 points remarquables et courbe finale
    if(S.k>=8){var q8=S.k===8?ease(pg(8)):1;courbe(C.curve,Math.min(1,q8*1.4),null,1);
      R.zeros.forEach(function(z){if(z.x>=V.x0&&z.x<=V.x1){pt(z.x,0,6*q8,C.pt,true);if(q8>0.6)txt(z.nom,X(z.x),Y(0)+(Y(0)>H-22?-8:15),C.pt,'center');}});
      if(R.y0!==null&&V.x0<=0&&0<=V.x1&&isFinite(R.y0)){pt(0,R.y0,6*q8,C.up,true);if(q8>0.6)txt('(0 ; '+E.reconnaitre(R.y0,1e-8).t+')',X(0)+8,Y(R.y0)-8,C.up);}}
  }
  function tangX(p){var R=S.R,iv=R.dom.ivs.filter(function(v){return !v.point&&Math.min(v.b,V.x1)>Math.max(v.a,V.x0);}),tot=0,L=[];
    iv.forEach(function(v){var a=Math.max(v.a,V.x0),b=Math.min(v.b,V.x1),m=(b-a)*0.01;L.push({a:a+m,b:b-m});tot+=b-a-2*m;});if(!L.length)return null;var s=p*tot;
    for(var i=0;i<L.length;i++){var l=L[i].b-L[i].a;if(s<=l)return L[i].a+s;s-=l;}return L[L.length-1].b;}
  function pasNice(b){var m=Math.pow(10,Math.floor(Math.log10(b))),r=b/m;return (r<=1?1:r<=2?2:r<=5?5:10)*m;}
  // ---- tableau de variations (HTML)
  function tabRendre(){
    var el=$('etuTab');if(!el)return;var R=S.R,tb=R.tab;
    if(S.k<5){el.innerHTML='';el.style.display='none';return;}el.style.display='block';
    var prog=S.k===5?Math.min(1,S.t*1.15):1,n=tb.length,vis=Math.ceil(prog*n);
    var cols=tb.map(function(c){return c.kind==='pt'?'minmax(34px,auto)':'minmax(38px,1fr)';}).join(' ');
    var h='<div class="etu-g" style="grid-template-columns:36px '+cols+'">';
    function cell(i,cl,inner){return '<div class="'+cl+(i>=vis?' off':'')+'">'+inner+'</div>';}
    h+='<div class="lab">x</div>';tb.forEach(function(c,i){h+=cell(i,'c x',c.kind==='pt'?esc(c.txt):'');});
    h+='<div class="lab">f′(x)</div>';tb.forEach(function(c,i){h+=cell(i,'c d',c.kind==='pt'?esc(c.fp):(c.vide?'':esc(c.signe)));});
    h+='<div class="lab">f(x)</div>';
    tb.forEach(function(c,i){
      if(c.kind==='iv'){h+=cell(i,'c f iv'+(c.vide?' vide':''),c.vide?'':'<span class="fl">'+(c.sens==='↗'?'↗':c.sens==='↘'?'↘':'')+'</span>');return;}
      var inner='';function put(v,cls){if(!v)return '';return '<span class="v '+v.pos+cls+'">'+esc(v.txt)+'</span>';}
      if(c.val)inner=put(c.val,'');else inner=put(c.gauche,' g')+put(c.droite,' dr');
      h+=cell(i,'c f pt'+(c.fp==='‖'?' bar':''),inner);});
    h+='</div>';el.innerHTML=h;
  }
  // ================================================================ interface publique
  return {
    charger:function(d,init){
      try{S.hist=(d&&Array.isArray(d.hist)?d.hist:[]).filter(function(t){return typeof t==='string';}).slice(0,10);}catch(e){S.hist=[];}
      S.vue='saisie';S.msg='';S.texte='';S.ana=null;S.play=false;S.k=0;S.t=0;
      if(init&&init.texte){S.texte=String(init.texte);rendre();analyser(S.texte);return;}rendre();},
    afficher:function(){},
    fermer:function(){S.play=false;cancelAnimationFrame(raf);LK.fermer();},
    retour:function(){if(S.vue==='saisie')ETP.fermer();else{S.play=false;cancelAnimationFrame(raf);S.vue=S.vue==='etude'||S.vue==='resultat'?'taches':'saisie';if(S.vue==='taches'&&(!S.ana||!S.ana.taches.length))S.vue='saisie';rendre();}},
    scanner:function(){try{LK.ev({a:'etu',k:'scanner'});}catch(e){}},analyser:analyser,vider:function(){S.texte='';S.vue='saisie';S.msg='';rendre();},
    exemple:function(i){S.texte=EXEMPLES[i];rendre();analyser(S.texte);},recent:function(i){S.texte=S.hist[i];rendre();analyser(S.texte);},
    faire:function(i){faireTache(S.ana.taches[i]);},
    autre:function(type){var t0=S.ana.taches[0];faireTache({type:type,libelle:N.LIB[type]||type,expr:t0.expr,fen:t0.fen,cibles:[],brut:t0.brut});},
    versTaches:function(){S.play=false;cancelAnimationFrame(raf);S.vue=S.ana&&S.ana.taches.length?'taches':'saisie';rendre();},
    lecture:function(){if(S.play){S.play=false;}else{if(S.k===S.R.etapes.length-1&&S.t>=1){S.k=0;}S.t=S.t>=1?0:S.t;S.play=true;last=0;raf=requestAnimationFrame(boucle);}$('etuPl').textContent=S.play?'⏸':'▶';},
    aller:function(k){var K=S.R.etapes.length;S.play=false;cancelAnimationFrame(raf);S.k=Math.max(0,Math.min(K-1,k));S.t=1;pause=0;maj();dessiner();},
    pas:function(d){ETP.aller(S.k+d);},
    vitesse:function(){S.vit=S.vit===1?2:S.vit===2?0.5:1;$('etuVit').textContent='×'+S.vit;},
    _t:{S:function(){return S;},dessiner:dessiner,prepare:prepare,V:function(){return V;},tabRendre:tabRendre,boucle:boucle,mesure:function(w){W=w;H=Math.round(w*0.72);}}
  };
})();
"""
