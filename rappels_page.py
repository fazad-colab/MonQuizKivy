# -*- coding: utf-8 -*-
"""
rappels_page.py — feuille « Rappels » (mode partagé : elle s'ouvre par-dessus l'Espace Défis ou les missions du primaire).
Le choix de l'élève (activer, heure) part vers Python (événement a:'rap'), qui programme les notifications Android.
"""

CSS = r"""
#rapBack{display:none;position:fixed;inset:0;z-index:60;background:rgba(0,0,0,.6)}
#rapBack.on{display:block}
#rapSheet{position:fixed;left:0;right:0;bottom:0;z-index:61;max-height:85%;overflow-y:auto;padding:14px;border-top:2px solid var(--or);background:linear-gradient(180deg,#130a24,#07060f);transform:translateY(105%);transition:transform .28s;box-shadow:0 -10px 40px rgba(0,0,0,.6);font-size:13px;line-height:1.55;color:#e0e2ff}
#rapSheet.on{transform:none}
#rapSheet h4{margin:0 0 8px;font-size:12px;letter-spacing:.2em;color:var(--or)}
#rapSheet p{margin:0 0 8px}
.rap-ch{display:flex;gap:6px;margin:10px 0}
.rap-ch span{flex:1;padding:12px 2px;text-align:center;font:800 14px ui-monospace,monospace;color:var(--mut);border:1px solid #3a2f63;border-radius:8px;touch-action:manipulation}
.rap-ch span.on{color:#06130b;background:linear-gradient(135deg,#ffd400,#ffb000);border-color:#ffd400}
.rap-no{padding:10px;color:#ffd36a;border:1px dashed var(--or);border-radius:8px}
.prm-rap{display:flex;gap:10px;align-items:center;padding:11px 12px;margin:8px 0;border:1px solid var(--or);border-radius:12px;background:rgba(255,176,0,.08);touch-action:manipulation}
.prm-rap i{font-style:normal;font-size:24px}.prm-rap b{display:block;font-size:13px;color:#fff}.prm-rap span{font-size:11px;line-height:1.4;color:var(--mut)}
"""

HTML = r"""
<div id="rapBack" onclick="RAP.fermer()"></div>
<div id="rapSheet"></div>
"""

JS = r"""
var RAP=(function(){
  var S={actif:false,h:18,dispo:false};
  function $(i){return document.getElementById(i);}
  function resume(){
    if(!S.dispo)return 'Disponible dans l\'application Android installée';
    return S.actif?('Chaque soir à '+S.h+' h, seulement si ta mission n\'est pas faite'):'Désactivés : tu choisis quand être prévenu';
  }
  function rendre(){
    var el=$('rapSheet');if(!el)return;
    var h='<h4>🔔 RAPPELS</h4><p>Un petit rappel le soir, <b>seulement si tu n\'as pas encore fait ta mission</b>, pour garder ta série 🔥.</p>'+
      '<p>Tu es aussi prévenu quand une de tes solutions est vérifiée ou retenue, et 2 jours avant la fin conseillée d\'un grand défi. <b>Jamais la nuit</b> (entre 8 h et 21 h 30 seulement).</p>';
    if(!S.dispo){h+='<p class="rap-no">Les rappels marchent sur le téléphone, dans l\'application installée.</p>';}
    else{
      h+='<div class="rap-ch">'+[17,18,19,20].map(function(x){return '<span class="'+(S.h===x?'on':'')+'" onclick="RAP.heure('+x+')">'+x+' h</span>';}).join('')+'</div>';
      h+=S.actif?'<div class="atl-big" onclick="RAP.set(true)">✔ ACTIFS À '+S.h+' H</div><div class="atl-big sec" onclick="RAP.set(false)">DÉSACTIVER</div>':'<div class="atl-big" onclick="RAP.set(true)">ACTIVER LES RAPPELS</div>';
    }
    h+='<div class="atl-big sec" onclick="RAP.fermer()">FERMER</div>';
    el.innerHTML=h;
  }
  function rafraichir(){[window.ATL,window.PRM].forEach(function(m){try{if(m&&m.rafraichir)m.rafraichir();}catch(e){}});}
  function envoyer(){try{LK.ev({a:'rap',k:'set',actif:S.actif,h:S.h});}catch(e){}}
  return {
    etat:function(s){if(s){for(var k in s)S[k]=s[k];}rendre();rafraichir();},
    actif:function(){return S.actif&&S.dispo;},
    h:function(){return S.h;},
    resume:resume,
    ouvrir:function(){rendre();$('rapBack').classList.add('on');$('rapSheet').classList.add('on');},
    fermer:function(){$('rapBack').classList.remove('on');$('rapSheet').classList.remove('on');},
    heure:function(x){S.h=x;if(S.actif)envoyer();rendre();rafraichir();},
    set:function(a){S.actif=!!a;envoyer();rendre();rafraichir();}
  };
})();
"""
