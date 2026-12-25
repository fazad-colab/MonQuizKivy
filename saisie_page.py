# -*- coding: utf-8 -*-
"""
saisie_page.py — la page ne « monte » plus quand le clavier s'ouvre (défis, atelier, graphes, étude, formulaires… TOUTES les saisies).

Cause : dans une WebView, donner le focus à un champ fait défiler le document (même avec overflow:hidden) pour montrer le champ, et Android
rétrécit / décale la fenêtre quand le clavier apparaît : l'en-tête sort de l'écran et toute la page glisse vers le haut.

Correctif (CSS + JS, commun à toutes les pages de la surcouche) :
  1. html/body sont FIXES et prennent exactement la hauteur VISIBLE (visualViewport) : l'en-tête reste en haut, seul le bas se réduit ;
  2. le document ne défile JAMAIS : tout retour de scroll est annulé immédiatement ;
  3. focus() ne fait plus défiler la page (preventScroll) ; c'est le conteneur défilant le plus proche (.corps, dock…) qui amène le champ
     à l'écran, au millimètre près, après que le clavier a fini de s'ouvrir ;
  4. valable pour input, textarea, select et contenteditable, quel que soit inputmode (text, numeric, none + clavier maison).
"""

CSS = r"""
html,body{position:fixed;top:var(--vvt,0px);left:0;width:100%;height:var(--vvh,100%);overflow:hidden;overscroll-behavior:none}
input,textarea,select,[contenteditable]{scroll-margin:84px 0 84px 0}
textarea{overscroll-behavior:contain}
"""

JS = r"""
(function(){
  var root=document.documentElement,vv=window.visualViewport,pend=null;
  function mesure(){
    var h=vv?vv.height:window.innerHeight,top=vv?vv.offsetTop:0;
    root.style.setProperty('--vvh',Math.round(h)+'px');
    root.style.setProperty('--vvt',Math.round(top)+'px');
    root.style.setProperty('--kb',Math.max(0,Math.round(window.innerHeight-h-top))+'px');   /* hauteur du clavier si la fenêtre n'a pas été rétrécie */
  }
  function calme(){
    var l=[document.scrollingElement,document.documentElement,document.body];
    for(var i=0;i<l.length;i++){var e=l[i];if(e){if(e.scrollTop)e.scrollTop=0;if(e.scrollLeft)e.scrollLeft=0;}}
    if(window.scrollY||window.scrollX)window.scrollTo(0,0);
  }
  function defilable(e){
    while(e&&e!==document.body&&e!==root){
      var s=getComputedStyle(e),o=s.overflowY;
      if((o==='auto'||o==='scroll')&&e.scrollHeight>e.clientHeight+2)return e;
      e=e.parentElement;
    }
    return null;
  }
  /* amène le champ dans la zone visible, en ne faisant défiler que SON conteneur (jamais la page) */
  function montrer(el){
    if(!el||!el.getBoundingClientRect)return;
    var bas=(vv?vv.height+vv.offsetTop:window.innerHeight),haut=vv?vv.offsetTop:0,r=el.getBoundingClientRect(),m=12,c=defilable(el.parentElement);
    var dy=0;if(r.bottom>bas-m)dy=r.bottom-(bas-m);else if(r.top<haut+m)dy=r.top-(haut+m);
    if(c&&dy)c.scrollTop+=dy;
    calme();
  }
  var estChamp=function(e){return e&&e.tagName&&(/^(INPUT|TEXTAREA|SELECT)$/.test(e.tagName)||e.isContentEditable);};
  /* focus() ne fait plus défiler le document (les claviers maison de l'atelier / des graphes appellent focus() à chaque touche) */
  var f0=HTMLElement.prototype.focus;
  HTMLElement.prototype.focus=function(o){o=o||{};if(o.preventScroll===undefined)o.preventScroll=true;return f0.call(this,o);};
  document.addEventListener('focusin',function(e){
    if(!estChamp(e.target))return;
    calme();mesure();var t=e.target;
    [40,160,340,600].forEach(function(d){setTimeout(function(){mesure();if(document.activeElement===t)montrer(t);else calme();},d);});
  },true);
  document.addEventListener('focusout',function(){setTimeout(function(){mesure();calme();},120);},true);
  document.addEventListener('scroll',calme,true);
  window.addEventListener('scroll',calme);
  window.addEventListener('resize',function(){mesure();calme();var a=document.activeElement;if(estChamp(a))setTimeout(function(){montrer(a);},60);});
  if(vv){vv.addEventListener('resize',function(){mesure();calme();var a=document.activeElement;if(estChamp(a))setTimeout(function(){montrer(a);},60);});
    vv.addEventListener('scroll',function(){mesure();calme();});}
  mesure();
})();

/* ---- erreurs JavaScript -> signalement automatique au développeur (5 par minute au plus, jamais deux fois la même) ---- */
(function(){
  var vus={},n=0,t0=Date.now();
  function envoyer(msg,src,l,c,pile){
    try{
      if(Date.now()-t0>60000){t0=Date.now();n=0;}
      var cle=String(msg)+'|'+l;if(vus[cle]||n>=5)return;vus[cle]=1;n++;
      var pg=(document.body&&document.body.className)||'';
      if(window.LK&&LK.ev)LK.ev({a:'bug',msg:String(msg).slice(0,200),src:String(src||'').slice(-80),ligne:l||0,col:c||0,pile:String(pile||'').slice(0,3000),page:pg.slice(0,30)});
    }catch(e){}
  }
  window.addEventListener('error',function(e){if(e.target&&e.target!==window)return;envoyer(e.message||'Erreur JS',e.filename,e.lineno,e.colno,e.error&&e.error.stack);});
  window.addEventListener('unhandledrejection',function(e){var r=e.reason;envoyer('Promesse rejetée : '+(r&&r.message||r),'',0,0,r&&r.stack);});
})();
"""
