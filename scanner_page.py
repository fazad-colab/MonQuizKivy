# -*- coding: utf-8 -*-
"""
scanner_page.py — Scanner d'énoncés (page HTML/JS de la surcouche de Locky, mode « scn »), lecture 100 % hors ligne.

 * OCR : reconstruit les maths à partir de la sortie de l'OCR (texte + boîtes) : exposants (éléments plus petits et relevés),
         fractions (deux lignes centrées autour d'une ligne « f(x) = »), recollage des morceaux d'une même ligne,
         corrections des erreurs de lecture classiques (O/0, l/1, X/x, V/√, In/ln…) et caractères douteux ;
 * SCN : écran : prise de photo ou galerie (via Python), recadrage au doigt (poignées, déplacement), rotation, contraste,
         cadrage automatique, envoi de l'image par morceaux, résultat corrigeable, puis ouverture de l'Étude de fonctions.
Dépend de ENO (etude_page.py) : ce module vient donc APRÈS etude_page dans l'assemblage de locky_page.py.
"""

CSS = r"""
#scn{display:none;position:absolute;inset:0}
body.m-scn #scn{display:block}
#scnCorps{padding:10px 12px 16px}
.scn-hero{padding:18px 14px;margin-bottom:12px;text-align:center;border:1px solid var(--cy);border-radius:12px;background:linear-gradient(160deg,rgba(0,240,255,.12),rgba(255,43,214,.06))}
.scn-hero b{display:block;font-size:16px;color:#fff;margin:6px 0}.scn-hero p{margin:0;font-size:12.5px;line-height:1.55;color:#e0e2ff}
.scn-ic{font-size:44px;line-height:1.1}.scn-ic.spin{animation:scnspin 1.2s linear infinite;display:inline-block}
@keyframes scnspin{to{transform:rotate(360deg)}}
.scn-conseils{margin:0 0 12px;padding-left:18px;font-size:12.5px;line-height:1.6;color:#e0e2ff}
.scn-aide{margin-bottom:8px;font-size:12.5px;color:var(--mut)}
#scnCorps canvas{display:block;width:100%;border:1px solid #3a2f63;border-radius:8px;background:#07060f;touch-action:none;margin-bottom:8px}
.scn-ap{display:block;max-width:100%;max-height:120px;margin:0 auto 8px;border:1px solid #3a2f63;border-radius:6px}
#scnTxt{width:100%;box-sizing:border-box;padding:10px;font:14px/1.5 ui-monospace,Menlo,Consolas,monospace;color:#fff;background:#0b0818;border:1px solid var(--cy);border-radius:8px;outline:none;margin-bottom:8px;-webkit-user-select:text;user-select:text}
.scn-notes{margin:6px 0;font-size:11.5px;line-height:1.5;color:var(--mut)}.scn-notes b{color:#fff}
"""

HTML = r"""
<div id="scn" class="cadre"><div class="int">
  <div class="tete"><div class="bt" onclick="SCN.retour()">‹</div><div class="t">SCANNER <small>UN ÉNONCÉ</small></div><div class="bt" style="visibility:hidden"></div></div>
  <div class="corps" id="scnCorps"></div>
</div></div>
"""

JS = r"""
var OCR=(function(){
  // ================================================================ sortie de l'OCR (texte + boîtes) -> texte mathématique
  function cadre(b){b=b||[0,0,0,0];return {x:b[0],y:b[1],w:b[2],h:b[3],cx:b[0]+b[2]/2,cy:b[1]+b[3]/2,r:b[0]+b[2],b:b[1]+b[3]};}
  function median(a){a=a.slice().sort(function(p,q){return p-q;});return a.length?a[Math.floor(a.length/2)]:0;}
  var MATH=/^[0-9a-zA-Z x+\-*\/^()=<>.,²³√π∞|!'’:;×÷−–—]+$/;
  function mathlike(t){t=t.trim();if(!t||t.length>48)return false;if(!MATH.test(t))return false;var l=(t.match(/[a-zA-Z]{4,}/g)||[]);return l.length===0||/^(sin|cos|tan|exp|ln|log|sqrt)$/.test(l[0]);}
  function lignes(j){
    var out=[];(j&&j.lignes||[]).forEach(function(l){var b=cadre(l.b),el=(l.el&&l.el.length?l.el:[{t:l.t,b:l.b}]).map(function(e){var c=cadre(e.b);c.t=String(e.t||'');return c;}).filter(function(e){return e.t.length;});
      if(!String(l.t||'').trim())return;b.t=String(l.t);b.el=el;out.push(b);});
    return out;
  }
  // regroupe les morceaux d'une même ligne visuelle (l'OCR coupe souvent « f(x) = » et l'expression)
  function rangees(L){
    L=L.slice().sort(function(a,b){return a.cy-b.cy;});var R=[];
    L.forEach(function(l){var r=R.filter(function(q){var ov=Math.min(q.b,l.b)-Math.max(q.y,l.y);return ov>0.55*Math.min(q.h,l.h)&&(l.x>=q.r-0.4*Math.min(q.h,l.h)||l.r<=q.x+0.4*Math.min(q.h,l.h));})[0];
      if(r){r.el=r.el.concat(l.el);r.x=Math.min(r.x,l.x);r.r=Math.max(r.r,l.r);r.y=Math.min(r.y,l.y);r.b=Math.max(r.b,l.b);r.w=r.r-r.x;r.h=r.b-r.y;r.cx=(r.x+r.r)/2;r.cy=(r.y+r.b)/2;}
      else R.push({x:l.x,y:l.y,r:l.r,b:l.b,w:l.w,h:l.h,cx:l.cx,cy:l.cy,el:l.el.slice()});});
    R.forEach(function(r){r.el.sort(function(a,b){return a.x-b.x;});});return R;
  }
  // une rangée -> texte, avec exposants (éléments plus petits et relevés)
  function texteRangee(r,opts){
    var hs=r.el.map(function(e){return e.h;}).filter(function(h){return h>0;}).sort(function(p,q){return p-q;}),href=hs.length?hs[Math.ceil(0.8*(hs.length-1))]:r.h,s='',prev=null,sup='';
    var base=median(r.el.filter(function(e){return e.h>=0.74*href;}).map(function(e){return e.cy;}));if(!base)base=r.cy;
    function fermeSup(){if(sup){s+='^'+(sup.length>1?'('+sup+')':sup);sup='';}}
    r.el.forEach(function(e){
      var haut=e.h>0&&e.h<0.74*href&&e.cy<base-0.18*href&&prev&&opts.exposants;
      if(haut){sup+=e.t.replace(/\s+/g,'');prev=prev;return;}
      fermeSup();
      var sep=prev&&(e.x-prev.r>0.3*href)?' ':'';s+=sep+e.t;prev=e;});
    fermeSup();return s;
  }
  function chevauche(a,b){var ov=Math.min(a.r,b.r)-Math.max(a.x,b.x);return ov/Math.max(1,Math.min(a.w,b.w));}
  function depuisBoites(j,opts){
    opts=opts||{};if(opts.exposants===undefined)opts.exposants=true;if(opts.fractions===undefined)opts.fractions=true;
    var R=rangees(lignes(j)),utilisee={},sorties=[],fr=[];
    R.forEach(function(r){r.t=texteRangee(r,opts);});
    function essai(i,j){
      var A=R[i],B=R[j];if(!B||utilisee[i]||utilisee[j])return false;
      if(!mathlike(A.t)||!mathlike(B.t))return false;
      var gap=B.y-A.b,hmax=Math.max(A.h,B.h),larg=Math.max(A.w,B.w);
      if(chevauche(A,B)<0.7)return false;if(Math.abs(A.cx-B.cx)>0.2*larg)return false;
      var hote=-1;R.forEach(function(H,k){if(k===i||k===j||utilisee[k])return;if(H.cy>A.cy&&H.cy<B.cy&&(H.r<=Math.min(A.x,B.x)+0.25*Math.min(A.w,B.w)))hote=k;});
      if(gap>(hote>=0?2.5*hmax+R[hote].h:1.0*hmax)||gap<-0.3*Math.min(A.h,B.h))return false;
      if(hote<0&&(Math.abs(A.x-B.x)<=0.1*larg&&Math.abs(A.w-B.w)<=0.1*larg))return false;       // deux lignes alignées à gauche et de même largeur : une liste, pas une fraction
      if(hote<0&&j!==i+1)return false;
      var f='('+A.t.trim()+')/('+B.t.trim()+')';fr.push(f);utilisee[j]=true;
      if(hote>=0){utilisee[i]=true;utilisee[hote]=false;R[hote].t=R[hote].t.replace(/\s*$/,'')+' '+f;R[hote].fait=true;}else{A.t=f;A.fraction=true;}
      return true;
    }
    if(opts.fractions)for(var i=0;i<R.length-1;i++){if(!essai(i,i+1))essai(i,i+2);}
    R.forEach(function(r,k){if(utilisee[k]&&!r.fait&&!r.fraction)return;sorties.push(r.t);});
    var brut=sorties.join('\n'),n=corriger(brut);
    return {texte:n.texte,brut:brut,notes:n.notes,fractions:fr,douteux:douteux(n.texte)};
  }
  // ================================================================ corrections d'erreurs de lecture classiques
  function corriger(t){
    var notes=[],c0=String(t||'');
    function ap(re,rep,msg){var avant=c0;c0=c0.replace(re,rep);if(c0!==avant&&notes.indexOf(msg)<0)notes.push(msg);}
    ap(/[‒–—−]/g,'-','tirets remplacés par « - »');
    ap(/(\d)[Oo](?=\d)/g,'$10','« O » lu à la place de « 0 »');ap(/(\d)[Oo]\b/g,'$10','« O » lu à la place de « 0 »');ap(/\b[Oo](?=\d)/g,'0','« O » lu à la place de « 0 »');
    ap(/(\d)[lI|](?=\d)/g,'$11','« l » ou « I » lu à la place de « 1 »');ap(/(\d)[lI|]\b/g,'$11','« l » ou « I » lu à la place de « 1 »');
    ap(/(\d)S(?=\d)/g,'$15','« S » lu à la place de « 5 »');ap(/(\d)B(?=\d)/g,'$18','« B » lu à la place de « 8 »');ap(/(\d)Z(?=\d)/g,'$12','« Z » lu à la place de « 2 »');
    ap(/\bf\s+\(\s*[xX]\s*\)/g,'f(x)','espace dans f(x)');ap(/\(\s*X\s*\)/g,'(x)','« X » majuscule lu à la place de « x »');
    ap(/(\d|\))\s*X\b/g,'$1x','« X » majuscule lu à la place de « x »');ap(/\bX(?=\s*[\^+\-*\/=)<>]|\s*\d)/g,'x','« X » majuscule lu à la place de « x »');
    ap(/(\d)\s+[xX×]\s+(\d)/g,'$1*$2','« x » entre deux nombres lu comme une multiplication');
    ap(/(\d)\s*[÷:]\s*(\d)/g,'$1/$2','division ÷ ou : remplacée par « / »');
    ap(/\bIn\s*\(/g,'ln(','« In » lu à la place de « ln »');ap(/\bIog\s*\(/g,'log(','« Iog » lu à la place de « log »');ap(/\b5in\s*\(/g,'sin(','« 5in » lu à la place de « sin »');ap(/\bcos\s*\(/gi,'cos(','cos');
    ap(/(^|[\s(=+\-*\/])V(?=[\d(])/g,'$1√','« V » lu à la place de « √ »');ap(/(^|[\s(=+\-*\/])✓(?=[\d(])/g,'$1√','« ✓ » lu à la place de « √ »');
    ap(/[{]/g,'(','accolades remplacées par des parenthèses');ap(/[}]/g,')','accolades remplacées par des parenthèses');
    ap(/(^|\n)[ \t]*[.,;:|_~`'"-]+[ \t]*(?=\n|$)/g,'$1','lignes de bruit supprimées');
    ap(/[ \t]{2,}/g,' ','espaces multiples');ap(/^[ \t]+|[ \t]+$/gm,'','espaces en début et fin de ligne');ap(/\n{3,}/g,'\n\n','lignes vides');
    c0=c0.split('\n').map(function(l){return l.trim();}).filter(Boolean).join('\n');
    return {texte:c0.trim(),notes:notes.filter(function(n){return n!=='cos'&&n!=='espaces multiples'&&n!=='espaces en début et fin de ligne'&&n!=='lignes vides';})};
  }
  function douteux(t){var s={},out=[];String(t||'').replace(/[?@#§~`\\_¿¡°•·£€$¢¥©®™±¶«»]/g,function(c){if(!s[c]){s[c]=1;out.push(c);}return c;});return out;}
  return {depuisBoites:depuisBoites,corriger:corriger,douteux:douteux,mathlike:mathlike,_rangees:rangees,_lignes:lignes};
})();

var SCN=(function(){
  var S={vue:'accueil',dispo:{android:false,camera:false,galerie:false,ocr:false},src:null,rect:null,contraste:true,fract:true,msg:'',res:null,json:null,apercu:'',tampon:[],attente:0};
  var cv=null,cx=null,W=0,H=0,dpr=1,drag=null;
  function $(i){return document.getElementById(i);}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  var MIN=24,MAXC=1600,TAILLE_MORCEAU=90000;
  // ================================================================ géométrie (testée)
  function ajuster(cw,ch,iw,ih){var m=10,k=Math.min((cw-2*m)/iw,(ch-2*m)/ih);return {k:k,ox:(cw-iw*k)/2,oy:(ch-ih*k)/2};}
  function versImg(v,x,y){return {x:(x-v.ox)/v.k,y:(y-v.oy)/v.k};}
  function versEcran(v,x,y){return {x:x*v.k+v.ox,y:y*v.k+v.oy};}
  function borner(r,iw,ih){var w=Math.max(MIN,Math.min(iw,r.w)),h=Math.max(MIN,Math.min(ih,r.h));return {x:Math.max(0,Math.min(iw-w,r.x)),y:Math.max(0,Math.min(ih-h,r.y)),w:w,h:h};}
  function deplacer(r,dx,dy,iw,ih){return borner({x:r.x+dx,y:r.y+dy,w:r.w,h:r.h},iw,ih);}
  function redimensionner(r,poignee,dx,dy,iw,ih){
    var x0=r.x,y0=r.y,x1=r.x+r.w,y1=r.y+r.h;
    if(poignee.indexOf('w')>=0)x0=Math.min(x1-MIN,Math.max(0,x0+dx));if(poignee.indexOf('e')>=0)x1=Math.max(x0+MIN,Math.min(iw,x1+dx));
    if(poignee.indexOf('n')>=0)y0=Math.min(y1-MIN,Math.max(0,y0+dy));if(poignee.indexOf('s')>=0)y1=Math.max(y0+MIN,Math.min(ih,y1+dy));
    return {x:x0,y:y0,w:x1-x0,h:y1-y0};
  }
  function poigneeEn(v,r,px,py){                          // poignée ou « déplacement » sous le doigt (coordonnées écran)
    var a=versEcran(v,r.x,r.y),b=versEcran(v,r.x+r.w,r.y+r.h),t=30;
    var gx=Math.abs(px-a.x)<t?'w':Math.abs(px-b.x)<t?'e':'',gy=Math.abs(py-a.y)<t?'n':Math.abs(py-b.y)<t?'s':'';
    var dansX=px>a.x-t&&px<b.x+t,dansY=py>a.y-t&&py<b.y+t;
    if(gx&&gy&&dansX&&dansY)return gy+gx;if(gx&&py>a.y-t&&py<b.y+t)return gx;if(gy&&px>a.x-t&&px<b.x+t)return gy;
    if(px>a.x&&px<b.x&&py>a.y&&py<b.y)return 'move';return null;
  }
  // ================================================================ amélioration du contraste (testée)
  function etirer(d,w,h){                                  // niveaux de gris + étirement entre les centiles 2 % et 98 %
    var n=w*h,hist=new Uint32Array(256),i,g;
    for(i=0;i<n;i++){g=(d[i*4]*299+d[i*4+1]*587+d[i*4+2]*114)/1000|0;d[i*4]=g;hist[g]++;}
    var c=0,lo=0,hi=255,t1=n*0.02,t2=n*0.98;for(i=0;i<256;i++){c+=hist[i];if(c<t1)lo=i;if(c<=t2)hi=i;}
    if(hi-lo<20){lo=Math.max(0,lo-10);hi=Math.min(255,lo+60);}
    var k=255/(hi-lo);for(i=0;i<n;i++){var v=(d[i*4]-lo)*k;v=v<0?0:v>255?255:v|0;d[i*4]=d[i*4+1]=d[i*4+2]=v;d[i*4+3]=255;}
    return {lo:lo,hi:hi};
  }
  function otsu(g){var h=new Uint32Array(256),n=g.length,i;for(i=0;i<n;i++)h[g[i]]++;var s=0;for(i=0;i<256;i++)s+=i*h[i];var sb=0,wb=0,mx=0,seuil=127;
    for(i=0;i<256;i++){wb+=h[i];if(!wb)continue;var wf=n-wb;if(!wf)break;sb+=i*h[i];var mb=sb/wb,mf=(s-sb)/wf,v=wb*wf*(mb-mf)*(mb-mf);if(v>mx){mx=v;seuil=i;}}return seuil;}
  function boiteTexte(g,w,h){                              // rectangle englobant l'écriture (fractions de l'image), pour le bouton « Auto »
    var s=otsu(g),lig=new Uint32Array(h),col=new Uint32Array(w),x,y;
    for(y=0;y<h;y++)for(x=0;x<w;x++)if(g[y*w+x]<=s){lig[y]++;col[x]++;}
    var tl=Math.max(2,w*0.004),tc=Math.max(2,h*0.004),y0=-1,y1=-1,x0=-1,x1=-1;
    for(y=0;y<h;y++)if(lig[y]>=tl){if(y0<0)y0=y;y1=y;}for(x=0;x<w;x++)if(col[x]>=tc){if(x0<0)x0=x;x1=x;}
    if(y0<0||x0<0||(x1-x0)<w*0.05||(y1-y0)<h*0.02)return null;
    var mx=w*0.03,my=h*0.03;x0=Math.max(0,x0-mx);y0=Math.max(0,y0-my);x1=Math.min(w-1,x1+mx);y1=Math.min(h-1,y1+my);
    return {x:x0/w,y:y0/h,w:(x1-x0)/w,h:(y1-y0)/h};
  }
  // ================================================================ écran
  function rendre(){
    var h='';
    if(S.msg)h+='<div class="atl-msg ko" style="display:block">'+esc(S.msg)+'</div>';
    if(S.vue==='accueil'){
      h+='<div class="scn-hero"><div class="scn-ic">📷</div><b>Scanner un énoncé</b><p>Prends en photo un exercice (imprimé ou écrit proprement). Je lis le texte <b>sans internet</b>, tu le vérifies, puis je corrige l\'exercice entier, question par question : calculs, géométrie, statistiques, étude de fonction, dériver, résoudre…</p></div>';
      if(S.dispo.camera)h+='<div class="atl-big" onclick="SCN.camera()">📷 PRENDRE UNE PHOTO</div>';
      if(S.dispo.galerie)h+='<div class="atl-big sec" onclick="SCN.galerie()">🖼 CHOISIR DANS LA GALERIE</div>';
      if(!S.dispo.camera&&!S.dispo.galerie)h+='<div class="atl-vide">La photo n\'est disponible que sur le téléphone, dans l\'application installée. Tu peux quand même taper ou coller ton énoncé.</div>';
      if(S.dispo.camera&&!S.dispo.ocr)h+='<div class="atl-vide">La lecture automatique n\'est pas disponible dans cette version : tu pourras recadrer la photo puis recopier l\'énoncé.</div>';
      h+='<div class="atl-sec">Pour une bonne lecture</div><ul class="scn-conseils"><li>Bonne lumière, sans ombre ni reflet.</li><li>Tu peux photographier <b>un exercice entier</b> (plusieurs questions) : cadre-le bien droit, de près.</li><li>Écriture <b>imprimée</b> ou très lisible (l\'écriture manuscrite est plus difficile).</li></ul>';
      h+='<div class="atl-big sec" onclick="SCN.saisie()">⌨ TAPER OU COLLER UN ÉNONCÉ</div>';
    }else if(S.vue==='recadrage'){
      h+='<div class="scn-aide">Cadre <b>l\'énoncé</b> : glisse les coins ou les côtés, déplace le cadre.</div><canvas id="scnCv"></canvas>'+
        '<div class="atl-tools"><div onclick="SCN.tourner()">↻ Tourner</div><div onclick="SCN.auto()">✦ Auto</div><div class="'+(S.contraste?'on':'')+'" onclick="SCN.contrasteSw()">◐ Contraste</div><div onclick="SCN.accueil()">✕</div></div>'+
        '<div class="atl-big" onclick="SCN.lire()">🔍 LIRE LE TEXTE</div>';
    }else if(S.vue==='lecture'){
      h+='<div class="scn-hero"><div class="scn-ic spin">⏳</div><b>Lecture en cours…</b><p>Tout se passe sur ton téléphone.</p></div>';
    }else if(S.vue==='resultat'){
      var r=S.res||{texte:'',notes:[],fractions:[],douteux:[]};
      if(S.apercu)h+='<img class="scn-ap" src="'+S.apercu+'">';
      h+='<div class="atl-sec">'+(S.dispo.ocr?'Texte lu (corrige-le si besoin)':'Recopie l\'énoncé')+'</div><textarea id="scnTxt" rows="11" spellcheck="false">'+esc(r.texte)+'</textarea>';
      if(r.douteux.length)h+='<div class="atl-msg cq" style="display:block">⚠ Caractères douteux : <b>'+esc(r.douteux.join(' '))+'</b>. Vérifie ces endroits.</div>';
      if(r.fractions.length)h+='<div class="atl-msg cq" style="display:block">J\'ai lu une fraction : <b>'+esc(r.fractions.join(' ; '))+'</b>. <span class="atl-ins" onclick="SCN.fractions(false)">lire sans fraction</span></div>';
      else if(S.json&&!S.fract)h+='<div class="atl-msg cq" style="display:block">Lecture sans fraction. <span class="atl-ins" onclick="SCN.fractions(true)">détecter les fractions</span></div>';
      if(r.notes.length)h+='<div class="scn-notes">Corrections automatiques : '+r.notes.map(esc).join(' · ')+'</div>';
      h+=apercuQuestions(r.texte);
      h+='<div class="atl-big" onclick="SCN.analyser()">▶ CORRIGER L\'ÉNONCÉ</div><div class="atl-tools"><div onclick="SCN.recadrer()">✂ Recadrer</div><div onclick="SCN.accueil()">📷 Nouvelle photo</div></div>';
    }
    $('scnCorps').innerHTML=h;
    if(S.vue==='recadrage')montrerCadre();
  }
  function apercuQuestions(t){
    t=String(t||'');if(!t.trim())return '';
    var n=(t.match(/(^|\n)\s*\d{1,2}\s*[.)]\s+\S/g)||[]).length,f=/f\s*\(\s*x\s*\)/.test(t)&&/(étud|variation|limite|dérivée|asymptote)/i.test(t);
    return '<div class="scn-notes">'+(f?'J\'ai reconnu <b>une étude de fonction</b> : je l\'étudierai avec le tableau de variations et la courbe.':'J\'ai repéré <b>'+(n||1)+' question'+(n>1?'s':'')+'</b> : je les corrigerai une par une, en réutilisant les données de l\'énoncé (points, longueurs, tableau…).')+'</div>';
  }
  function apercuTaches(t){
    if(typeof ENO==='undefined'||!t)return '';var a=ENO.analyser(t);if(!a.taches.length)return '<div class="scn-notes">Je ne vois pas encore ce qu\'il faut faire : ajoute le verbe (« Étudier la fonction… », « Résoudre… »).</div>';
    return '<div class="scn-notes">J\'ai compris : '+a.taches.slice(0,4).map(function(x){return '<b>'+esc(x.libelle)+'</b> '+esc(x.expr.length>28?x.expr.slice(0,28)+'…':x.expr);}).join(' · ')+(a.incertain?' <i>(à confirmer)</i>':'')+'</div>';
  }
  function montrerCadre(){
    cv=$('scnCv');if(!cv||!S.src)return;var r=cv.getBoundingClientRect();W=Math.max(200,Math.round(r.width||340));H=Math.round(Math.min(W*1.15,Math.max(220,W*S.src.height/S.src.width+20)));
    dpr=window.devicePixelRatio||1;cv.width=Math.round(W*dpr);cv.height=Math.round(H*dpr);cv.style.width=W+'px';cv.style.height=H+'px';cx=cv.getContext('2d');
    cv.onpointerdown=function(e){var v=ajuster(W,H,S.src.width,S.src.height),p=pos(e),m=poigneeEn(v,S.rect,p.x,p.y);if(!m)return;try{cv.setPointerCapture(e.pointerId);}catch(x){}drag={m:m,x:p.x,y:p.y,r:{x:S.rect.x,y:S.rect.y,w:S.rect.w,h:S.rect.h}};if(e.preventDefault)e.preventDefault();};
    cv.onpointermove=function(e){if(!drag)return;var v=ajuster(W,H,S.src.width,S.src.height),p=pos(e),dx=(p.x-drag.x)/v.k,dy=(p.y-drag.y)/v.k,iw=S.src.width,ih=S.src.height;
      S.rect=drag.m==='move'?deplacer(drag.r,dx,dy,iw,ih):redimensionner(drag.r,drag.m,dx,dy,iw,ih);dessiner();if(e.preventDefault)e.preventDefault();};
    cv.onpointerup=cv.onpointercancel=function(){drag=null;};dessiner();
  }
  function pos(e){var r=cv.getBoundingClientRect();return {x:e.clientX-r.left,y:e.clientY-r.top};}
  function dessiner(){
    if(!cx||!S.src)return;var v=ajuster(W,H,S.src.width,S.src.height),r=S.rect;cx.setTransform(dpr,0,0,dpr,0,0);cx.fillStyle='#07060f';cx.fillRect(0,0,W,H);
    cx.drawImage(S.src,v.ox,v.oy,S.src.width*v.k,S.src.height*v.k);
    var a=versEcran(v,r.x,r.y),b=versEcran(v,r.x+r.w,r.y+r.h);
    cx.fillStyle='rgba(5,4,15,.62)';cx.fillRect(0,0,W,a.y);cx.fillRect(0,b.y,W,H-b.y);cx.fillRect(0,a.y,a.x,b.y-a.y);cx.fillRect(b.x,a.y,W-b.x,b.y-a.y);
    cx.strokeStyle='#00f0ff';cx.lineWidth=2;cx.strokeRect(a.x,a.y,b.x-a.x,b.y-a.y);cx.fillStyle='#00f0ff';
    [[a.x,a.y],[b.x,a.y],[a.x,b.y],[b.x,b.y],[(a.x+b.x)/2,a.y],[(a.x+b.x)/2,b.y],[a.x,(a.y+b.y)/2],[b.x,(a.y+b.y)/2]].forEach(function(p){cx.fillRect(p[0]-5,p[1]-5,10,10);});
  }
  // ================================================================ image reçue (par morceaux) et préparation pour la lecture
  function creerCanvas(w,h){var c=document.createElement('canvas');c.width=w;c.height=h;return c;}
  function image(url){
    var im=new Image();im.onload=function(){var c=creerCanvas(im.width,im.height);c.getContext('2d').drawImage(im,0,0);S.src=c;S.rect={x:im.width*0.04,y:im.height*0.04,w:im.width*0.92,h:im.height*0.92};S.msg='';S.vue='recadrage';rendre();};
    im.onerror=function(){S.msg='Image illisible. Réessaie avec une autre photo.';S.vue='accueil';rendre();};im.src=url;
  }
  function preparer(){
    var r=S.rect,plus=Math.max(r.w,r.h),k=plus>MAXC?MAXC/plus:(plus<900?Math.min(3,900/plus):1),w=Math.max(1,Math.round(r.w*k)),h=Math.max(1,Math.round(r.h*k)),c=creerCanvas(w,h),x=c.getContext('2d');
    x.fillStyle='#fff';x.fillRect(0,0,w,h);x.drawImage(S.src,r.x,r.y,r.w,r.h,0,0,w,h);
    if(S.contraste){var d=x.getImageData(0,0,w,h);etirer(d.data,w,h);x.putImageData(d,0,0);}
    return c.toDataURL('image/jpeg',0.9);
  }
  function envoyer(url){var n=Math.ceil(url.length/TAILLE_MORCEAU);for(var i=0;i<n;i++){try{LK.ev({a:'scn',k:'ocr_part',i:i,n:n,s:url.slice(i*TAILLE_MORCEAU,(i+1)*TAILLE_MORCEAU)});}catch(e){}}return n;}
  function calculer(j){var o=OCR.depuisBoites(j,{fractions:S.fract});S.res=o;}
  return {
    charger:function(dispo){S.dispo=dispo||S.dispo;S.vue='accueil';S.msg='';S.res=null;S.src=null;rendre();},
    afficher:function(){},
    fermer:function(){LK.fermer();},
    retour:function(){if(S.vue==='accueil')SCN.fermer();else if(S.vue==='resultat'&&S.src){S.vue='recadrage';rendre();}else{S.vue='accueil';S.msg='';rendre();}},
    camera:function(){S.msg='';try{LK.ev({a:'scn',k:'camera'});}catch(e){}},galerie:function(){S.msg='';try{LK.ev({a:'scn',k:'galerie'});}catch(e){}},
    saisie:function(){try{LK.ev({a:'scn',k:'saisie'});}catch(e){}},
    saisieLibre:function(){S.res={texte:'',notes:[],fractions:[],douteux:[]};S.json=null;S.src=null;S.apercu='';S.msg='';S.vue='resultat';rendre();},
    morceau:function(i,n,s){if(i===0)S.tampon=[];S.tampon[i]=s;if(i===n-1){var url=S.tampon.join('');S.tampon=[];image(url);}},
    image:image,annule:function(){S.vue=S.src?'recadrage':'accueil';rendre();},erreur:function(m){S.msg=m;S.vue='accueil';rendre();},
    tourner:function(){var s=S.src,c=creerCanvas(s.height,s.width),x=c.getContext('2d');x.translate(c.width,0);x.rotate(Math.PI/2);x.drawImage(s,0,0);S.src=c;S.rect={x:S.rect.y>=0?(s.height-S.rect.y-S.rect.h):0,y:S.rect.x,w:S.rect.h,h:S.rect.w};S.rect=borner(S.rect,c.width,c.height);rendre();},
    auto:function(){try{var s=S.src,k=Math.min(1,320/Math.max(s.width,s.height)),w=Math.max(8,Math.round(s.width*k)),h=Math.max(8,Math.round(s.height*k)),c=creerCanvas(w,h),x=c.getContext('2d');x.drawImage(s,0,0,w,h);
      var d=x.getImageData(0,0,w,h).data,g=new Uint8Array(w*h);for(var i=0;i<w*h;i++)g[i]=(d[i*4]*299+d[i*4+1]*587+d[i*4+2]*114)/1000|0;
      var b=boiteTexte(g,w,h);if(!b){S.msg='Je n\'ai pas trouvé d\'écriture : cadre à la main.';rendre();return;}S.msg='';S.rect=borner({x:b.x*s.width,y:b.y*s.height,w:b.w*s.width,h:b.h*s.height},s.width,s.height);rendre();}catch(e){S.msg='Cadrage automatique impossible.';rendre();}},
    contrasteSw:function(){S.contraste=!S.contraste;rendre();},
    lire:function(){
      var url=preparer();S.apercu=url.length<400000?url:'';
      if(!S.dispo.ocr){S.res={texte:'',notes:[],fractions:[],douteux:[]};S.json=null;S.vue='resultat';rendre();return;}
      S.vue='lecture';rendre();envoyer(url);},
    ocrRes:function(j){
      if(!j||j.erreur){S.msg='Lecture impossible'+(j&&j.erreur?' ('+j.erreur+')':'')+'. Recadre de plus près, ou recopie l\'énoncé.';S.res={texte:'',notes:[],fractions:[],douteux:[]};S.json=null;S.vue='resultat';rendre();return;}
      S.json=j;S.msg=j.lignes&&j.lignes.length?'':'Je n\'ai rien lu : recadre de plus près ou améliore la lumière.';calculer(j);S.vue='resultat';rendre();},
    fractions:function(o){S.fract=o;if($('scnTxt')&&S.res)S.res.texte=$('scnTxt').value;if(S.json)calculer(S.json);rendre();},
    recadrer:function(){if(S.src){S.vue='recadrage';rendre();}},accueil:function(){S.vue='accueil';S.msg='';rendre();},
    analyser:function(){var t=($('scnTxt')?$('scnTxt').value:'').trim();if(!t){S.msg='Écris ou corrige l\'énoncé d\'abord.';rendre();return;}try{LK.ev({a:'scn',k:'etudier',texte:t});}catch(e){}},
    _g:{ajuster:ajuster,versImg:versImg,versEcran:versEcran,borner:borner,deplacer:deplacer,redimensionner:redimensionner,poigneeEn:poigneeEn,etirer:etirer,otsu:otsu,boiteTexte:boiteTexte},
    _t:{S:function(){return S;},preparer:preparer}
  };
})();
"""
