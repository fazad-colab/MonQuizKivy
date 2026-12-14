# -*- coding: utf-8 -*-
"""
pages_page.py — page « menu » générique : chaque menu / sous-menu de l'appli est une page plein écran
(en-tête, bandeau joueur facultatif, sections, grandes cartes). L'appli envoie les données, la page les affiche ;
un appui sur une carte renvoie son numéro à Python qui exécute la bonne action.
"""

CSS = r"""
#pg{display:none;position:absolute;inset:0}
body.m-pg #pg{display:block}
#pg .corps{padding:12px 14px 28px}
.pgsous{font-size:13px;color:#cfd2f5;line-height:1.5;margin:2px 2px 12px}
.pgsous b{color:#fff}

/* bandeau joueur (accueil) */
.pghero{position:relative;display:flex;gap:14px;align-items:center;padding:14px;margin-bottom:14px;border:1px solid var(--pc);border-radius:6px;overflow:hidden;
 background:linear-gradient(135deg,rgba(255,255,255,.05),transparent 60%),#0f0d20}
.pghero::before{content:"";position:absolute;inset:-60%;background:conic-gradient(from 0deg,transparent 0 72%,var(--pc) 86%,transparent 100%);opacity:.14;animation:tourne 8s linear infinite}
.pghero>*{position:relative}
.pgb{flex:none;width:86px;height:86px;display:grid;place-items:center}
.pgb img,.pgb .emb{width:100%;height:100%;object-fit:contain;filter:drop-shadow(0 0 10px var(--pc))}
.pgn{font-size:20px;font-weight:900;color:#fff;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pgrg{font-size:14px;font-weight:800;color:var(--pc);text-shadow:0 0 10px var(--pc)}
.pgst{font-size:11px;color:#b4b8dc;margin-top:2px}

/* cartes */
.pgsec{font-size:10px;letter-spacing:.26em;color:var(--mg);margin:18px 2px 8px;text-transform:uppercase}
.pgsec::before{content:"// ";color:var(--cy)}
.pgsec:first-of-type{margin-top:4px}
.pgl2{display:grid;grid-template-columns:1fr;gap:10px}
.pgl2.c2{grid-template-columns:1fr 1fr}
.pgc{position:relative;display:flex;align-items:center;gap:14px;padding:16px 14px;min-height:84px;border:1px solid rgba(255,255,255,.12);border-left:4px solid var(--c);
 border-radius:6px;background:linear-gradient(100deg,rgba(255,255,255,.05),transparent 55%),#0f0d20;touch-action:manipulation;
 opacity:0;animation:pgentre .45s ease-out forwards;animation-delay:calc(var(--k)*55ms)}
@keyframes pgentre{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
.pgc:active{transform:scale(.985);background:#1a1740}
.pgc::after{content:"";position:absolute;left:0;right:0;bottom:0;height:2px;background:linear-gradient(90deg,var(--c),transparent);opacity:.7}
.pgi{flex:none;width:58px;height:58px;display:grid;place-items:center;border-radius:10px;background:rgba(255,255,255,.06);font-size:30px;box-shadow:inset 0 0 14px color-mix(in srgb,var(--c) 30%,transparent)}
.pgi img,.pgi .emb{width:100%;height:100%;object-fit:contain}
.pgt{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px}
.pgt b{font-size:17px;color:#fff;line-height:1.2}
.pgt small{font-size:12px;color:#aab0d8;line-height:1.35}
.pgr{flex:none;display:flex;flex-direction:column;align-items:flex-end;gap:6px}
.pgch{font-size:26px;color:var(--c);line-height:1}
.pgl{font-size:20px}
.pgtag{font-size:10px;letter-spacing:.1em;padding:2px 7px;border:1px solid var(--c);color:var(--c);border-radius:3px;white-space:nowrap}
.pgc.lock{opacity:.6;border-left-color:#4a4780}
.pgc.lock .pgi img,.pgc.lock .pgi .emb{filter:grayscale(1) brightness(.6)}
.pgc.lock .pgt b{color:#aab0d8}
.pgc.new::before{content:"NOUVEAU";position:absolute;top:6px;right:8px;font-size:9px;letter-spacing:.14em;color:#06130b;background:var(--ok);padding:1px 6px;border-radius:2px}
.pgl2.c2 .pgc{flex-direction:column;text-align:center;justify-content:center;padding:18px 10px}
.pgl2.c2 .pgr{flex-direction:row;align-items:center}
.pgl2.c2 .pgt{align-items:center}
.pgsk{animation:secoue .3s}
#pgToast{position:absolute;left:14px;right:14px;bottom:18px;z-index:5;padding:12px 14px;border:1px solid var(--or);background:#1b1208;color:#ffd98a;font-size:13px;line-height:1.4;border-radius:6px;opacity:0;pointer-events:none;transition:opacity .2s}
#pgToast.on{opacity:1}
#pgBtns{display:flex;gap:8px}

/* page de texte (aide…) */
.pgbloc{border:1px solid rgba(255,43,214,.35);border-radius:6px;margin-bottom:10px;background:#0f0d20}
.pgbloc summary{padding:14px;font-size:14px;font-weight:800;color:var(--or);list-style:none;letter-spacing:.04em}
.pgbloc summary::-webkit-details-marker{display:none}
.pgbloc summary::before{content:"▸ ";color:var(--cy)}
.pgbloc[open] summary::before{content:"▾ "}
.pgbloc .tx{padding:0 14px 14px;font-size:13px;line-height:1.65;color:#d6d8f5}
.pgbloc .tx p{margin:0 0 10px}.pgbloc .tx b{color:#fff}.pgbloc .tx i{color:#7ff7ff;font-style:normal;font-weight:700}
.pgfin{display:block;width:100%;margin-top:14px;padding:16px;text-align:center;font:800 15px ui-monospace,monospace;letter-spacing:.14em;color:#fff;border:1px solid var(--cy);border-radius:6px;
 background:linear-gradient(90deg,rgba(0,240,255,.22),rgba(255,43,214,.22));touch-action:manipulation}

/* fond animé discret + transition d'entrée */
#pg .int,#evo .int,#param .int{background-image:linear-gradient(160deg,#16092a,#07060f 55%,#091226),linear-gradient(rgba(0,240,255,.045) 1px,transparent 1px),linear-gradient(90deg,rgba(255,43,214,.04) 1px,transparent 1px);
 background-size:auto,34px 34px,34px 34px;animation:grille 24s linear infinite}
@keyframes grille{to{background-position:0 0,0 34px,34px 0}}
.pgtrans{animation:pgtrans .38s cubic-bezier(.2,.9,.3,1) both}
@keyframes pgtrans{from{opacity:0;transform:translateX(26px)}to{opacity:1;transform:none}}
body.m-pg .corps,body.m-evo .corps,body.m-param .corps{padding-bottom:108px}
#pgDock{position:absolute;left:0;right:0;bottom:0;display:none;align-items:stretch;justify-content:space-around;height:60px;z-index:30;
 background:linear-gradient(180deg,rgba(10,8,28,.82),rgba(6,5,16,.97));border-top:1px solid rgba(0,240,255,.28);box-shadow:0 -6px 22px rgba(0,0,0,.45);padding-bottom:env(safe-area-inset-bottom,0)}
#pgDock .dk{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;color:#cfd2f5;font-size:10px;font-weight:700;letter-spacing:.4px;position:relative;
 -webkit-tap-highlight-color:transparent;transition:transform .12s}
#pgDock .dk:active{transform:scale(.9);color:#fff}
#pgDock .dk .di{font-size:21px;line-height:22px;filter:drop-shadow(0 0 6px rgba(0,240,255,.35))}
#pgDock .dk.q{color:#ff8a9a}
#pgDock .dk .dn{position:absolute;top:4px;left:calc(50% + 6px);min-width:16px;height:16px;border-radius:8px;background:#ff2bd6;color:#fff;font-size:10px;line-height:16px;text-align:center;padding:0 4px;box-shadow:0 0 8px #ff2bd6}
#pgConfirm{position:absolute;inset:0;z-index:60;display:none;align-items:center;justify-content:center;background:rgba(3,2,10,.72)}
#pgConfirm.on{display:flex}
#pgConfirm .bx{width:min(86%,340px);background:linear-gradient(160deg,#1b0f33,#0b0a1c);border:1px solid rgba(255,43,214,.5);border-radius:16px;padding:18px;box-shadow:0 0 28px rgba(255,43,214,.25)}
#pgConfirm .ct{font-size:17px;font-weight:800;color:#fff;margin-bottom:6px}
#pgConfirm .cs{font-size:13px;color:#cfd2f5;line-height:1.45;margin-bottom:14px}
#pgConfirm .cb{display:flex;gap:10px}
#pgConfirm button{flex:1;border:0;border-radius:12px;padding:12px 8px;font-size:14px;font-weight:800;color:#fff}
#pgConfirm .non{background:linear-gradient(135deg,#00b3c2,#0a7fd1)}
#pgConfirm .oui{background:linear-gradient(135deg,#d6275a,#8e1450)}

/* formulaires */
.pgform{display:grid;gap:12px;margin-top:4px}
.fl{display:block;position:relative}
.fl>span{display:block;font-size:10px;letter-spacing:.18em;text-transform:uppercase;color:#8a8fb8;margin-bottom:6px}
.fl input,.fl select,.fl textarea{width:100%;padding:15px 14px;font:16px ui-monospace,Menlo,monospace;color:#e9eaff;background:#0b0a1a;border:1px solid #2b2650;border-radius:6px;outline:none;-webkit-appearance:none;appearance:none}
.fl textarea{min-height:130px;resize:none}
.fl input:focus,.fl select:focus,.fl textarea:focus{border-color:#00f0ff;box-shadow:0 0 0 1px #00f0ff,0 0 18px rgba(0,240,255,.25)}
.fl select{background-image:linear-gradient(45deg,transparent 50%,#00f0ff 50%),linear-gradient(135deg,#00f0ff 50%,transparent 50%);background-position:calc(100% - 20px) 55%,calc(100% - 14px) 55%;background-size:6px 6px;background-repeat:no-repeat}
.oeil{position:absolute;right:6px;bottom:6px;width:42px;height:42px;font-size:18px;color:#00f0ff;background:none;border:0}
.pgnote{font-size:12px;line-height:1.5;color:#aab0d8;padding:10px;border:1px dashed rgba(0,240,255,.35);border-radius:6px}
#pgMsg{min-height:20px;font-size:13px;line-height:1.4}
#pgMsg.ok{color:#39ff88}#pgMsg.ko{color:#ff5d7a}
.pgbtn{display:block;width:100%;padding:17px;text-align:center;font:800 15px ui-monospace,monospace;letter-spacing:.12em;color:#fff;border:1px solid var(--cy);border-radius:6px;background:linear-gradient(90deg,rgba(0,240,255,.22),rgba(255,43,214,.22));box-shadow:0 0 18px rgba(0,240,255,.2);touch-action:manipulation}
.pgbtn:active{transform:scale(.98)}
.pgbtn.ok{border-color:#39ff88;background:linear-gradient(90deg,rgba(57,255,136,.28),rgba(0,240,255,.18));box-shadow:0 0 18px rgba(57,255,136,.25)}
.pgbtn.ko{border-color:#ff3b5c;background:rgba(255,59,92,.12);box-shadow:none}
.pgbtn.off{opacity:.5}
.pgbtn.lien{background:none;border:0;box-shadow:none;color:#00f0ff;text-decoration:underline;font:600 14px ui-monospace,monospace;letter-spacing:.02em;padding:12px 4px}
.pginfo{border:1px solid rgba(0,240,255,.3);border-radius:6px;background:#0b0a1a;margin-bottom:12px}
.pginfo div{display:flex;justify-content:space-between;gap:12px;padding:12px 14px;border-bottom:1px dashed rgba(255,255,255,.08);font-size:13px}
.pginfo div:last-child{border:0}
.pginfo span{color:#8a8fb8}.pginfo b{color:#fff;text-align:right;word-break:break-all}
.pgid{text-align:center;font-size:30px;font-weight:900;color:#ffc93c;text-shadow:0 0 18px #ffc93c;letter-spacing:.06em;margin:14px 0;word-break:break-all}

/* menu latéral (assistant IA) */
#pgDrawer{position:absolute;inset:0;z-index:40;display:none}
#pgDrawer.on{display:block}
#pgDrawer .voile{position:absolute;inset:0;background:rgba(3,2,10,.72);animation:fondu .2s both}
#pgDrawer .pan{position:absolute;left:0;top:0;bottom:0;width:82%;max-width:340px;padding:14px;overflow-y:auto;background:linear-gradient(180deg,#160a26,#07060f);border-right:2px solid var(--mg);box-shadow:0 0 40px rgba(255,43,214,.35);animation:glisse .28s cubic-bezier(.2,.9,.3,1) both}
@keyframes glisse{from{transform:translateX(-100%)}to{transform:none}}
@keyframes fondu{from{opacity:0}to{opacity:1}}
#pgDrawer h4{margin:2px 0 14px;font-size:12px;letter-spacing:.26em;color:var(--mg)}
.dr-item{display:flex;align-items:center;gap:12px;padding:14px 12px;margin-bottom:8px;border:1px solid rgba(255,255,255,.12);border-left:3px solid var(--cy);border-radius:6px;background:#0f0d20;color:#fff;font-weight:800;font-size:14px;touch-action:manipulation}
.dr-item span{font-size:22px}

/* Locky flottant sur toutes les pages */
#lkflot{display:none;position:absolute;right:8px;bottom:8px;z-index:30;align-items:flex-end;gap:6px;pointer-events:none}
body.m-pg #lkflot,body.m-evo #lkflot,body.m-param #lkflot{display:flex}
#lkflot img{height:76px;pointer-events:auto;filter:drop-shadow(0 0 10px rgba(0,240,255,.8));animation:flotte 3.2s ease-in-out infinite;touch-action:manipulation}
#lkfb{max-width:170px;font-size:11px;line-height:1.3;color:#39ff88;font-weight:700;text-align:center;padding:6px 8px;background:rgba(7,6,15,.94);border:1px solid rgba(0,240,255,.55);
 clip-path:polygon(8px 0,100% 0,100% calc(100% - 8px),calc(100% - 8px) 100%,0 100%,0 8px);margin-bottom:34px}
#lkfb.vide{display:none}

/* calculatrice en pleine page (ouverte depuis un menu) */
html[data-plein] #calc .k{min-height:58px;font-size:19px}
html[data-plein] #calc .aff{padding:16px 16px}
html[data-plein] #expr{font-size:17px;max-height:30px}
html[data-plein] #res{font-size:44px;min-height:54px;line-height:54px}
html[data-plein] #calc .keys{gap:8px}
html[data-plein] #calc .pane{padding:14px}
html[data-plein] #calc .tab{padding:9px 0;font-size:12px}
/* bannières défilantes du primaire */
.pgban{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;-webkit-overflow-scrolling:touch;margin:0 -2px 6px;padding:2px;scrollbar-width:none}
.pgban::-webkit-scrollbar{display:none}
.pgbs{position:relative;flex:0 0 88%;scroll-snap-align:center;display:flex;gap:12px;align-items:center;padding:16px 14px;border-radius:16px;background:linear-gradient(135deg,var(--c1),var(--c2));color:#fff;overflow:hidden;box-shadow:0 6px 18px rgba(0,0,0,.45);touch-action:pan-x;-webkit-user-select:none;user-select:none}
.pgbs::before{content:"";position:absolute;right:-30px;top:-40px;width:140px;height:140px;border-radius:50%;background:rgba(255,255,255,.16)}
.pgbs::after{content:"";position:absolute;left:30%;bottom:-60px;width:110px;height:110px;border-radius:50%;background:rgba(255,255,255,.1)}
.pgbs:active{transform:scale(.985)}
.pgbi{position:relative;z-index:1;flex:none;font-size:48px;line-height:1;filter:drop-shadow(0 3px 6px rgba(0,0,0,.4));animation:pgflot 3s ease-in-out infinite}
.pgbt{position:relative;z-index:1;min-width:0}
.pgbt b{display:block;font-size:15.5px;line-height:1.25;text-shadow:0 1px 4px rgba(0,0,0,.45)}
.pgbt span{display:block;margin:3px 0 9px;font-size:12px;line-height:1.35;opacity:.96}
.pgbt i{display:inline-block;font-style:normal;font-weight:800;font-size:11px;letter-spacing:.06em;padding:5px 12px;border-radius:14px;background:rgba(0,0,0,.3);border:1px solid rgba(255,255,255,.55)}
.pgbd{display:flex;gap:6px;justify-content:center;margin-bottom:12px}
.pgbd span{width:7px;height:7px;border-radius:4px;background:#3a2f63;transition:all .25s}
.pgbd span.on{width:20px;background:var(--cy)}
@keyframes pgflot{50%{transform:translateY(-6px) rotate(-5deg)}}
@media (prefers-reduced-motion:reduce){.pgbi{animation:none}}

"""

HTML = r"""
<div id="pg" class="cadre"><div class="int">
  <div class="tete"><div class="bt" id="pgBack" onclick="PG.retour()">‹</div><div class="bt" id="pgMenuBtn" style="display:none" onclick="PG.drawer(true)">☰</div><div class="t" id="pgTitre">MENU</div><div id="pgBtns"></div></div>
  <div class="corps" id="pgcorps"></div>
  <div id="pgDock"></div>
  <div id="pgToast"></div>
  <div id="pgConfirm"><div class="bx"><div class="ct">Quitter l'application ?</div><div class="cs">Ta progression est sauvegardée automatiquement. À bientôt !</div><div class="cb"><button class="non" onclick="PG.confirm(false)">Rester</button><button class="oui" onclick="PG.confirm(true)">Quitter</button></div></div></div>
  <div id="pgDrawer"><div class="voile" onclick="PG.drawer(false)"></div><div class="pan"><h4>MENU RAPIDE</h4><div id="pgDrawerItems"></div></div></div>
</div></div>
<div id="lkflot"><div id="lkfb" class="vide"></div><img alt="Locky" onclick="LK.ev({a:'tap'})"></div>
"""

JS = r"""
document.addEventListener('focusin',function(e){
  if(!e.target||!/INPUT|TEXTAREA|SELECT/.test(e.target.tagName))return;
  setTimeout(function(){try{e.target.scrollIntoView({block:'center',behavior:'smooth'});}catch(x){}},320);
});
if(window.visualViewport){window.visualViewport.addEventListener('resize',function(){
  var c=document.getElementById('pgcorps');if(!c)return;
  var bas=Math.max(0,window.innerHeight-window.visualViewport.height);c.style.paddingBottom=(108+bas)+'px';
});}
var PG=(function(){
  var P=null,tm=null;
  function $(i){return document.getElementById(i);}
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function emb(col,txt,px){return '<div class="emb" style="--pc:'+col+';width:'+px+'px;height:'+px+'px;font-size:'+Math.round(px*.34)+'px">'+esc(txt||'★')+'</div>';}
  function badge(r,px){
    if(!r.b)return emb(r.col||'#00f0ff',r.v,px);
    return '<img src="'+esc(r.b)+'" alt="" onerror="PG.err(this,\''+esc(r.col||'#00f0ff')+'\',\''+esc(r.v||'')+'\','+px+')">';
  }
  function err(img,col,txt,px){var d=document.createElement('div');d.innerHTML=emb(col,txt,px);img.parentNode.replaceChild(d.firstChild,img);}

  /* [b]..[/b] et [i]..[/i] (balisage Kivy) -> HTML sûr */
  function balises(t){
    return esc(t).replace(/\[b\]/g,'<b>').replace(/\[\/b\]/g,'</b>').replace(/\[i\]/g,'<i>').replace(/\[\/i\]/g,'</i>');
  }

  function carte(it,k){
    var col=it.col||'#00f0ff';
    var ico=it.rang?badge(it.rang,46):'<span>'+esc(it.i||'•')+'</span>';
    var cls='pgc'+(it.etat==='lock'?' lock':'')+(it.etat==='new'?' new':'');
    return '<div class="'+cls+'" style="--c:'+col+';--pc:'+col+';--k:'+k+'" onclick="PG.item('+it.n+',this)">'+
      '<div class="pgi">'+ico+'</div><div class="pgt"><b>'+esc(it.t)+'</b>'+(it.d?'<small>'+esc(it.d)+'</small>':'')+
      (it.bar!=null?pal(it.bar,'pt',20,'s'):'')+'</div>'+
      '<div class="pgr">'+(it.tag?'<span class="pgtag">'+esc(it.tag)+'</span>':'')+(it.etat==='lock'?'<span class="pgl">🔒</span>':'<span class="pgch">›</span>')+'</div></div>';
  }

  function champ(c){
    var t=c.t||'text',v=c.v==null?'':c.v,id='f_'+c.id;
    if(t==='select')return '<label class="fl"><span>'+esc(c.l)+'</span><select id="'+id+'"><option value="">Choisir</option>'+(c.opts||[]).map(function(o){return '<option'+(o===v?' selected':'')+'>'+esc(o)+'</option>';}).join('')+'</select></label>';
    if(t==='area')return '<label class="fl"><span>'+esc(c.l)+'</span><textarea id="'+id+'" placeholder="'+esc(c.ph||'')+'" maxlength="'+(c.max||1500)+'">'+esc(v)+'</textarea></label>';
    return '<label class="fl"><span>'+esc(c.l)+'</span><input id="'+id+'" type="'+(t==='password'?'password':t)+'" value="'+esc(v)+'" placeholder="'+esc(c.ph||'')+'" autocomplete="'+(c.ac||'off')+'" autocapitalize="off"'+(c.inp?' inputmode="'+c.inp+'"':'')+(c.max?' maxlength="'+c.max+'"':'')+(c.chiffres?' pattern="[0-9]*" oninput="this.value=this.value.replace(/[^0-9]/g,\'\')"':'')+'>'+(t==='password'?'<button type="button" class="oeil" onclick="PG.oeil(\''+id+'\')">👁</button>':'')+'</label>';
  }
  function dockRendre(){
    var dk=$('pgDock');if(!dk)return;
    if(P.dock===false||!(P.dockb&&P.dockb.length)){dk.style.display='none';return;}
    dk.style.display='flex';
    dk.innerHTML=P.dockb.map(function(b){return '<div class="dk'+(b.k==='quitter'?' q':'')+'" onclick="PG.dock(\''+b.k+'\')"><span class="di">'+b.i+'</span><span>'+esc(b.l)+'</span>'+(b.n?'<span class="dn">'+b.n+'</span>':'')+'</div>';}).join('');
  }
  function rendre(){
    $('pgTitre').textContent=(P.titre||'').toUpperCase();
    $('pgMenuBtn').style.display=(P.drawer&&P.drawer.length)?'':'none';
    $('pgDrawerItems').innerHTML=(P.drawer||[]).map(function(d,i){return '<div class="dr-item" onclick="PG.dItem('+i+')"><span>'+esc(d.i)+'</span>'+esc(d.t)+'</div>';}).join('');
    $('pgBack').style.display=P.retour?'':'none';
    $('pgBtns').innerHTML=(P.btns||[]).map(function(b){return '<div class="bt" onclick="PG.btn(\''+b.k+'\')">'+b.i+'</div>';}).join('');
    var h='';
    if(P.sous)h+='<div class="pgsous">'+balises(P.sous)+'</div>';
    if(P.ban&&P.ban.length){
      h+='<div class="pgban" id="pgBan">'+P.ban.map(function(b,i){return '<div class="pgbs" style="--c1:'+esc(b.c1)+';--c2:'+esc(b.c2)+'" onclick="PG.ban('+i+')"><div class="pgbi">'+esc(b.i)+'</div><div class="pgbt"><b>'+esc(b.t)+'</b><span>'+esc(b.d)+'</span><i>ESSAYER ▶</i></div></div>';}).join('')+'</div>'+
        '<div class="pgbd" id="pgBanD">'+P.ban.map(function(b,i){return '<span'+(i===0?' class="on"':'')+'></span>';}).join('')+'</div>';
    }
    if(P.hero){var o=P.hero;
      h+='<div class="pghero" style="--pc:'+o.col+'"><div class="pgb">'+badge({b:o.b,col:o.col,v:o.v},86)+'</div><div style="min-width:0;flex:1">'+
        '<div class="pgn">'+esc(o.nom)+'</div><div class="pgrg">'+esc(o.rang)+'</div>'+pal(o.pct,'pt',20,'g')+
        '<div class="pgst">'+esc(o.stat)+'</div></div></div>';}
    var k=0;
    (P.secs||[]).forEach(function(s){
      if(s.t)h+='<div class="pgsec">'+esc(s.t)+'</div>';
      h+='<div class="pgl2'+(P.cols===2?' c2':'')+'">'+s.items.map(function(it){return carte(it,k++);}).join('')+'</div>';
    });
    if(P.infos&&P.infos.length)h+='<div class="pginfo">'+P.infos.map(function(r){return '<div><span>'+esc(r[0])+'</span><b>'+esc(r[1])+'</b></div>';}).join('')+'</div>';
    if(P.gros)h+='<div class="pgid">'+esc(P.gros)+'</div>';
    if(P.form){
      h+='<div class="pgform">'+P.form.champs.map(champ).join('')+(P.form.note?'<div class="pgnote">'+esc(P.form.note)+'</div>':'')+'<div id="pgMsg"></div>'+
        P.form.boutons.map(function(b){return '<div class="pgbtn '+(b.c||'')+'" onclick="PG.soumettre(\''+b.k+'\',this)">'+esc(b.l)+'</div>';}).join('')+'</div>';
    }
    if(P.blocs){
      P.blocs.forEach(function(b,i){h+='<details class="pgbloc"'+(i===0?' open':'')+'><summary>'+esc(b.t)+'</summary><div class="tx">'+
        b.h.split('\n').filter(function(x){return x.trim();}).map(function(x){return '<p>'+balises(x)+'</p>';}).join('')+'</div></details>';});
      h+='<div class="pgfin" onclick="PG.retour()">J\'AI COMPRIS</div>';
    }
    var sc=$('pgcorps');sc.classList.remove('pgtrans');void sc.offsetWidth;sc.classList.add('pgtrans');sc.innerHTML=h;sc.scrollTop=0;banInit();dockRendre();
  }
  var banT=null;
  function banInit(){                      // défilement à la main (glisser) ; avance doucement toute seule jusqu'au premier toucher
    if(banT){clearInterval(banT);banT=null;}
    var b=$('pgBan');if(!b||!b.firstChild)return;
    var n=(P.ban||[]).length,touche=false;
    function pas(){return b.firstChild.offsetWidth+10;}
    b.addEventListener('scroll',function(){var i=Math.round(b.scrollLeft/pas()),d=$('pgBanD');if(d)[].forEach.call(d.children,function(s,k){s.className=k===i?'on':'';});},{passive:true});
    b.addEventListener('touchstart',function(){touche=true;},{passive:true});
    if(!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)){
      banT=setInterval(function(){if(touche||!$('pgBan')){clearInterval(banT);banT=null;return;}
        var i=Math.round(b.scrollLeft/pas())+1;if(i>=n)i=0;b.scrollTo({left:i*pas(),behavior:'smooth'});},5500);}
  }

  function toast(m){
    var t=$('pgToast');t.textContent=m;t.classList.add('on');
    if(tm)clearTimeout(tm);tm=setTimeout(function(){t.classList.remove('on');},3200);
  }
  return {
    ouvrir:function(p){P=p;rendre();},
    err:err,
    item:function(n,el){
      var it=null;(P.secs||[]).forEach(function(s){s.items.forEach(function(x){if(x.n===n)it=x;});});
      if(!it)return;
      if(it.etat==='lock'){if(el){el.classList.remove('pgsk');void el.offsetWidth;el.classList.add('pgsk');}toast(it.msg||'Pas encore disponible.');return;}
      LK.ev({a:'pg',k:'item',i:n});
    },
    retour:function(){LK.ev({a:'pg',k:'retour'});},
    dock:function(k){if(k==='quitter'){$('pgConfirm').classList.add('on');return;}LK.ev({a:'pg',k:'dock',v:k});},
    confirm:function(o){$('pgConfirm').classList.remove('on');if(o)LK.ev({a:'pg',k:'dock',v:'quitter_ok'});},
    ban:function(i){LK.ev({a:'pg',k:'ban',i:i});},
    btn:function(k){LK.ev({a:'pg',k:'btn',v:k});},
    toast:toast,
    msg:function(t,ok){var m=$('pgMsg');if(m){m.textContent=t||'';m.className=t?(ok?'ok':'ko'):'';}},
    oeil:function(id){var e=$(id);if(e)e.type=e.type==='password'?'text':'password';},
    soumettre:function(k,el){
      var d={};(P.form.champs||[]).forEach(function(c){var e=$('f_'+c.id);d[c.id]=e?e.value:'';});
      PG.msg('',true);LK.ev({a:'pg',k:'form',v:k,d:d});
    },
    drawer:function(o){$('pgDrawer').classList.toggle('on',!!o);},
    dItem:function(i){PG.drawer(false);LK.ev({a:'pg',k:'drawer',i:i});}
  };
})();
"""
