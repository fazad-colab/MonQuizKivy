# -*- coding: utf-8 -*-
"""
rappels_page.py — feuille « Rappels » (mode partagé : elle s'ouvre par-dessus l'Espace Défis ou les missions du primaire).
Le choix de l'élève (activer, types, heure et répétitions du rappel du jour) part vers Python (événement a:'rap'), qui programme les notifications Android.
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
.rap-ty{display:flex;gap:10px;align-items:center;padding:10px 11px;margin:7px 0;border:1px solid #3a2f63;border-radius:10px;background:rgba(255,255,255,.03);touch-action:manipulation}
.rap-ty.on{border-color:var(--or);background:rgba(255,176,0,.07)}
.rap-ty>i{font-style:normal;font-size:22px;flex:none}.rap-ty>div{flex:1;min-width:0}.rap-ty b{display:block;font-size:13px;color:#fff}.rap-ty span{display:block;font-size:11px;line-height:1.4;color:var(--mut)}
.rap-sw{flex:none;width:42px;height:24px;border-radius:12px;background:#2a2347;position:relative;transition:background .2s}.rap-sw:after{content:'';position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%;background:#8b86b0;transition:.2s}
.rap-ty.on .rap-sw{background:#ffb000}.rap-ty.on .rap-sw:after{left:21px;background:#fff}
.rap-reg{margin:-2px 0 8px;padding:10px;border:1px dashed var(--or);border-radius:10px}.rap-reg label{display:block;margin:0 0 6px;font-size:11px;color:var(--mut)}
.rap-hm{display:flex;align-items:center;gap:8px;margin-bottom:10px}.rap-hm span{flex:1;text-align:center;font:800 22px ui-monospace,monospace;color:#ffd400}.rap-hm em{flex:none;font-style:normal;padding:9px 12px;border:1px solid var(--or);border-radius:8px;font:700 12px ui-monospace,monospace;color:var(--or);touch-action:manipulation}
.rap-ch.p span{padding:9px 2px}
.prm-rap{display:flex;gap:10px;align-items:center;padding:11px 12px;margin:8px 0;border:1px solid var(--or);border-radius:12px;background:rgba(255,176,0,.08);touch-action:manipulation}
.prm-rap i{font-style:normal;font-size:24px}.prm-rap b{display:block;font-size:13px;color:#fff}.prm-rap span{font-size:11px;line-height:1.4;color:var(--mut)}
"""

HTML = r"""
<div id="rapBack" onclick="RAP.fermer()"></div>
<div id="rapSheet"></div>
"""

JS = r"""
var RAP=(function(){
  var S={actif:false,h:18,m:0,rep:2,types:{quotidien:true,opp:true,retour:true,duel:true,message:true,vote:true},dispo:false};
  var LIGNES=[
    ['quotidien','⏰','Défi du jour','Un rappel à l’heure que tu choisis, répété si ta mission n’est pas faite'],
    ['opp','🏅','Trophées et récompenses','Quand un trophée ou une récompense est à portée de main, au bon moment pour toi'],
    ['retour','🌅','Reconnexion','Si tu ne t’es pas connecté depuis 1 jour ou plus'],
    ['duel','⚔️','Défis reçus','Quand un joueur te défie en duel'],
    ['message','📩','Nouveaux messages','Quand un message t’attend dans la boîte'],
    ['vote','👍','👍 reçus','Quand quelqu’un aime l’une de tes solutions']];
  function $(i){return document.getElementById(i);}
  function hm(){return S.h+' h '+(S.m<10?'0':'')+S.m;}
  function resume(){
    if(!S.dispo)return 'Disponible dans l’application Android installée';
    if(!S.actif)return 'Désactivées : tu choisis ce qui te prévient';
    var t=S.types,n=0,k;for(k in t)if(t[k]&&k!=='quotidien')n++;
    return (t.quotidien?('Défi du jour à '+hm()+' · '+S.rep+' rappel'+(S.rep>1?'s':'')+' au plus'):'Rappel du jour coupé')+(n?' · '+n+' autre'+(n>1?'s':'')+' type'+(n>1?'s':''):'');
  }
  function rendre(){
    var el=$('rapSheet');if(!el)return;
    var h='<h4>🔔 NOTIFICATIONS</h4><p>Choisis ce qui te prévient. Seul le <b>rappel du défi du jour</b> a une heure à régler : les autres arrivent au bon moment, sans t’envahir. <b>Jamais la nuit</b> (entre 8 h et 21 h 30 seulement).</p>';
    if(!S.dispo){h+='<p class="rap-no">Les notifications marchent sur le téléphone, dans l’application installée.</p>';}
    else{
      h+=S.actif?'<div class="atl-big" onclick="RAP.set(true)">✔ NOTIFICATIONS ACTIVÉES</div>':'<div class="atl-big" onclick="RAP.set(true)">ACTIVER LES NOTIFICATIONS</div>';
      if(S.actif){
        LIGNES.forEach(function(l){
          var on=!!S.types[l[0]];
          h+='<div class="rap-ty'+(on?' on':'')+'" onclick="RAP.type(\''+l[0]+'\')"><i>'+l[1]+'</i><div><b>'+l[2]+'</b><span>'+l[3]+'</span></div><em class="rap-sw"></em></div>';
          if(l[0]==='quotidien'&&on){
            h+='<div class="rap-reg"><label>À quelle heure ?</label><div class="rap-hm"><em onclick="RAP.ajuste(-15)">− 15 min</em><span>'+hm()+'</span><em onclick="RAP.ajuste(15)">+ 15 min</em></div>'+
               '<label>Combien de rappels au plus, si la mission n’est pas faite ? (un par heure)</label><div class="rap-ch p">'+[1,2,3,4,5].map(function(x){return '<span class="'+(S.rep===x?'on':'')+'" onclick="RAP.rep('+x+')">'+x+'</span>';}).join('')+'</div></div>';
          }
        });
        h+='<div class="atl-big sec" onclick="RAP.set(false)">TOUT DÉSACTIVER</div>';
      }
    }
    h+='<div class="atl-big sec" onclick="RAP.fermer()">FERMER</div>';
    el.innerHTML=h;
  }
  function rafraichir(){[window.ATL,window.PRM].forEach(function(m){try{if(m&&m.rafraichir)m.rafraichir();}catch(e){}});}
  function envoyer(){try{LK.ev({a:'rap',k:'set',actif:S.actif,h:S.h,m:S.m,rep:S.rep,types:S.types});}catch(e){}}
  return {
    etat:function(s){if(s){for(var k in s){if(k==='types'&&s.types){for(var t in s.types)S.types[t]=!!s.types[t];}else S[k]=s[k];}}rendre();rafraichir();},
    actif:function(){return S.actif&&S.dispo;},
    h:function(){return S.h;},
    resume:resume,
    ouvrir:function(){rendre();$('rapBack').classList.add('on');$('rapSheet').classList.add('on');},
    fermer:function(){$('rapBack').classList.remove('on');$('rapSheet').classList.remove('on');},
    ajuste:function(dm){var t=Math.max(480,Math.min(21*60+30,S.h*60+S.m+dm));S.h=Math.floor(t/60);S.m=t%60;if(S.actif)envoyer();rendre();rafraichir();},
    rep:function(n){S.rep=n;if(S.actif)envoyer();rendre();rafraichir();},
    type:function(t){S.types[t]=!S.types[t];if(S.actif)envoyer();rendre();rafraichir();},
    set:function(a){S.actif=!!a;envoyer();rendre();rafraichir();}
  };
})();
"""
