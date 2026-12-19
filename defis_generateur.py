# -*- coding: utf-8 -*-
"""
defis_generateur.py — Générateur illimité de défis pour l'Espace Défis (JavaScript, 100 % hors ligne).

Ce bloc JS est inséré dans la page « atl » par atelier_page.py, entre le contenu fixe (CONTENU) et le journal de bord (ATL).
Aucune dépendance serveur : tout est calculé sur le téléphone, avec une graine → un même défi se reconstruit à l'identique.

    GEN.classeNorm("1ére")            -> "1ère"       ('' si inconnue)
    GEN.niveauDe("4ème")              -> "college"    (college / lycee / univ)
    GEN.flash(niv, classe, date, n)   -> question flash n° n du jour (n = 0, 1, 2 … : un nouveau flash dès que le précédent est réussi)
    GEN.probleme(niv, classe, seed)   -> problème de la semaine (histoire à étapes, chiffres tirés au hasard)
    GEN.grand(niv, classe, seed)      -> grand défi de 30 jours : 20 questions (mission + 3 chapitres du programme de la classe) + rapport

Chaque question : {c: énoncé, rep: {type:'num'|'expr'|'eq'|'set', …}, sol: réponse attendue, expl: explication, ind: [indices], ch: chapitre}
et se vérifie avec CONTENU.verifier(rep, texte) comme les défis d'origine.
Les chapitres suivent programme_officiel.py (6ème … 2ème année).
"""

JS_GEN = r"""
var GEN=(function(){
  var M=MOTEUR;
  function hash(s){var h=2166136261;s=String(s);for(var i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619);}return h>>>0;}
  function rng(seed){var a=seed>>>0;return function(){a=(a+0x6D2B79F5)|0;var t=Math.imul(a^(a>>>15),1|a);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296;};}
  function ent(r,a,b){return a+Math.floor(r()*(b-a+1));}
  function pick(r,t){return t[Math.floor(r()*t.length)];}
  function shuffle(r,t){var a=t.slice();for(var i=a.length-1;i>0;i--){var j=Math.floor(r()*(i+1)),x=a[i];a[i]=a[j];a[j]=x;}return a;}
  function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a;}
  function lcm(a,b){return a/gcd(a,b)*b;}
  function nb(v){return M.nombre(v);}
  function par(v){return v<0?'('+nb(v)+')':nb(v);}
  function A(v){return String(Math.round(v*1e9)/1e9);}
  function P(v){return v<0?'('+A(v)+')':A(v);}
  var SUPC='⁰¹²³⁴⁵⁶⁷⁸⁹';
  function sp(n){return String(n).split('').map(function(c){return c==='-'?'⁻':SUPC[+c];}).join('');}
  function pf(a,b){return a+'/'+b;}
  function C(n,k){var v=1;for(var i=1;i<=k;i++)v=v*(n-k+i)/i;return Math.round(v);}
  // polynôme (coefficients du plus haut degré au degré 0) : affichage joli ou ASCII pour la vérification
  function poly(cs,v,asc){v=v||'x';var n=cs.length-1,out='';
    for(var i=0;i<cs.length;i++){var c=cs[i],p=n-i;if(!c)continue;
      var a=Math.abs(c),neg=c<0,co=(a===1&&p>0)?'':String(a),vv=p===0?'':(p===1?v:(asc?v+'^'+p:v+sp(p))),t=co+vv;
      if(asc)out+=(neg?'-':(out?'+':''))+t;else out+=(out?(neg?' − ':' + '):(neg?'−':''))+t;}
    return out||'0';}
  function cx(a,b){return (a?a+' ':'')+(b<0?'− ':(a?'+ ':''))+(Math.abs(b)===1?'':Math.abs(b))+'i';}
  // ---- constructeurs de questions
  function qn(c,val,sol,expl,ind,tol){var rep={type:'num',val:val};if(tol)rep.tol=tol;return {c:c,rep:rep,sol:sol,expl:expl,ind:ind};}
  function qx(c,sol,expl,ind,sans){var rep={type:'expr',val:sol};if(sans)rep.sans=sans;return {c:c,rep:rep,sol:sol,expl:expl,ind:ind};}
  function qe(c,sol,expl,ind){return {c:c,rep:{type:'eq',val:sol},sol:sol,expl:expl,ind:ind};}
  function qs(c,vals,expl,ind){return {c:c,rep:{type:'set',val:vals},sol:vals.join(';'),expl:expl,ind:ind};}
  function rel(v,p){return Math.max(Math.abs(v)*p,1e-6);}
  var G={};
  // =========================================================== ARITHMÉTIQUE, NOMBRES
  G.reste=function(r,d){var b=ent(r,3,8+2*d),q=ent(r,6,12+14*d),k=ent(r,1,b-1),N=q*b+k;
    return qn('Quel est le reste de la division euclidienne de '+N+' par '+b+' ?',k,A(k),N+' = '+b+' × '+q+' + '+k+', avec '+k+' < '+b+'.',['Cherche le plus grand multiple de '+b+' qui ne dépasse pas '+N+'.']);};
  G.quotient=function(r,d){var b=ent(r,3,8+2*d),q=ent(r,6,12+14*d),k=ent(r,1,b-1),N=q*b+k;
    return qn('Quel est le quotient de la division euclidienne de '+N+' par '+b+' ?',q,A(q),N+' = '+b+' × '+q+' + '+k+'.',['Combien de fois '+b+' « rentre » dans '+N+' ?']);};
  G.pgcd=function(r,d){var g=ent(r,2,5+3*d),a,b;do{a=ent(r,2,9);b=ent(r,2,9);}while(a===b||gcd(a,b)!==1);
    return qn('Quel est le PGCD de '+g*a+' et '+g*b+' ?',g,A(g),g*a+' = '+g+' × '+a+' et '+g*b+' = '+g+' × '+b+' : le plus grand diviseur commun est '+g+'.',['Liste les diviseurs de chaque nombre, ou utilise l’algorithme d’Euclide.']);};
  G.ppcm=function(r,d){var p=[[4,6],[6,8],[6,9],[4,10],[8,12],[9,12],[10,15],[12,18],[14,21],[15,20],[12,16],[18,24]],t=pick(r,p.slice(0,4+3*d)),v=lcm(t[0],t[1]);
    return qn('Quel est le PPCM de '+t[0]+' et '+t[1]+' ?',v,A(v),'Multiples de '+t[0]+' : '+t[0]+', '+2*t[0]+', '+3*t[0]+'… ; le plus petit multiple commun aux deux nombres est '+v+'.',['Écris les multiples de chaque nombre jusqu’à en trouver un en commun.']);};
  G.multiples=function(r,d){var k=ent(r,3,9),N=ent(r,40,60*d+40),v=Math.floor(N/k);
    return qn('Combien y a-t-il de multiples de '+k+' entre 1 et '+N+' (inclus) ?',v,A(v),N+' ÷ '+k+' = '+nb(N/k)+', donc '+v+' multiples.',['Divise '+N+' par '+k+' et garde la partie entière.']);};
  G.decadd=function(r,d){var a=ent(r,11,99+60*(d-1))/10,b=ent(r,11,99+60*(d-1))/10,v=Math.round((a+b)*10)/10;
    return qn('Calcule : '+nb(a)+' + '+nb(b)+'.',v,A(v),nb(a)+' + '+nb(b)+' = '+nb(v)+' (on aligne les virgules).',['Aligne les virgules, puis additionne colonne par colonne.']);};
  G.decmul=function(r,d){var a=ent(r,12,60+20*d)/10,b=ent(r,12,40+10*d)/10,v=Math.round(a*b*100)/100;
    return qn('Calcule : '+nb(a)+' × '+nb(b)+'.',v,A(v),nb(a)+' × '+nb(b)+' = '+nb(v)+'.',['Multiplie sans les virgules ('+Math.round(a*10)+' × '+Math.round(b*10)+'), puis place la virgule : deux chiffres après la virgule.']);};
  G.relsum=function(r,d){var m=8+3*d,a=ent(r,-m,m)||-3,b=ent(r,-m,m)||4;
    if(r()<0.5)return qn('Calcule : '+par(a)+' + '+par(b)+'.',a+b,A(a+b),par(a)+' + '+par(b)+' = '+par(a+b)+'.',['Si les signes sont différents, soustrais les distances à zéro et garde le signe du plus grand.']);
    return qn('Calcule : '+par(a)+' − '+par(b)+'.',a-b,A(a-b),'Soustraire '+par(b)+', c’est ajouter son opposé : '+par(a)+' + '+par(-b)+' = '+par(a-b)+'.',['Soustraire un nombre, c’est ajouter son opposé.']);};
  G.relprod=function(r,d){var m=5+2*d,a=ent(r,-m,m)||2,b=ent(r,-m,m)||-3;
    if(r()<0.5)return qn('Calcule : '+par(a)+' × '+par(b)+'.',a*b,A(a*b),'Règle des signes : '+par(a)+' × '+par(b)+' = '+par(a*b)+'.',['Signes identiques : le résultat est positif ; signes différents : négatif.']);
    return qn('Calcule : '+par(a*b)+' ÷ '+par(b)+'.',a,A(a),par(a*b)+' ÷ '+par(b)+' = '+par(a)+' car '+par(a)+' × '+par(b)+' = '+par(a*b)+'.',['Même règle des signes que pour la multiplication.']);};
  G.prio=function(r,d){var a=ent(r,2,9+3*d),b=ent(r,2,9),c=ent(r,2,9),e=ent(r,2,6),k=ent(r,2,6);
    if(d===1)return qn('Calcule : '+a+' + '+b+' × '+c+'.',a+b*c,A(a+b*c),'La multiplication est prioritaire : '+a+' + '+(b*c)+' = '+(a+b*c)+'.',['On calcule d’abord la multiplication.']);
    if(d===2)return qn('Calcule : '+a+' × ('+b+' + '+c+') − '+e+'.',a*(b+c)-e,A(a*(b+c)-e),'Parenthèses d’abord : '+a+' × '+(b+c)+' − '+e+' = '+(a*(b+c)-e)+'.',['Commence par les parenthèses, puis la multiplication.']);
    return qn('Calcule : ('+a+' + '+b+') × '+c+' − '+(e*k)+' ÷ '+e+'.',(a+b)*c-k,A((a+b)*c-k),(a+b)+' × '+c+' − '+k+' = '+((a+b)*c-k)+'.',['Parenthèses, puis multiplications et divisions, enfin la soustraction.']);};
  G.pow=function(r,d){var a=ent(r,2,d===1?5:7),n=ent(r,2,d===1?4:5);
    if(d<3)return qn('Calcule : '+a+sp(n)+'.',Math.pow(a,n),A(Math.pow(a,n)),a+sp(n)+' = '+Array(n).fill(a).join(' × ')+' = '+Math.pow(a,n)+'.',['Multiplie '+a+' par lui-même '+n+' fois.']);
    var m=ent(r,2,4);return qn('Calcule : '+a+sp(m)+' × '+a+sp(n)+'.',Math.pow(a,m+n),A(Math.pow(a,m+n)),a+sp(m)+' × '+a+sp(n)+' = '+a+sp(m+n)+' = '+Math.pow(a,m+n)+'.',['aᵐ × aⁿ = aᵐ⁺ⁿ.']);};
  G.pow10=function(r,d){var m=ent(r,12,98)/10,e=ent(r,-5,6);if(e===0)e=3;var v=Math.round(m*Math.pow(10,e)*1e10)/1e10;
    return qn('Écris '+nb(v)+' sous la forme '+nb(m)+' × 10ⁿ. Quelle est la valeur de n ?',e,A(e),nb(v)+' = '+nb(m)+' × 10'+sp(e)+', donc n = '+e+'.',['Compte de combien de rangs la virgule se déplace (vers la gauche : n positif).']);};
  G.distdroite=function(r,d){var a=ent(r,-9-3*d,9+3*d),b=ent(r,-9-3*d,9+3*d);if(a===b)b=a+4;
    return qn('Sur une droite graduée, A a pour abscisse '+par(a)+' et B a pour abscisse '+par(b)+'. Quelle est la distance AB ?',Math.abs(a-b),A(Math.abs(a-b)),'AB = |'+par(a)+' − '+par(b)+'| = '+Math.abs(a-b)+'.',['Distance = plus grande abscisse − plus petite abscisse.']);};
  // =========================================================== FRACTIONS
  G.fracde=function(r,d){var den=pick(r,[2,3,4,5,6,8,10]),k=ent(r,2,4+3*d),num=ent(r,1,den-1),N=den*k;
    return qn('Combien font '+pf(num,den)+' de '+N+' ?',num*k,A(num*k),N+' ÷ '+den+' = '+k+', puis '+k+' × '+num+' = '+(num*k)+'.',['Calcule d’abord '+pf(1,den)+' de '+N+' en divisant par '+den+'.']);};
  function deuxFr(r,d){var b,dd,a,c;
    if(d===1){b=pick(r,[3,4,5,6,8,10]);dd=b;}else{var t=pick(r,[[2,3],[2,5],[3,4],[3,5],[4,6],[2,7],[3,6],[4,5],[5,6],[6,9]]);b=t[0];dd=t[1];}
    a=ent(r,1,b-1);c=ent(r,1,dd-1);return [a,b,c,dd];}
  G.fracadd=function(r,d){var q=deuxFr(r,d),a=q[0],b=q[1],c=q[2],dd=q[3],L=lcm(b,dd),v=a/b+c/dd;
    return qn('Calcule '+pf(a,b)+' + '+pf(c,dd)+'. Réponds par une fraction (ex. 5/6) ou un décimal précis.',v,pf(a,b)+'+'+pf(c,dd),'Dénominateur commun '+L+' : '+pf(a*L/b,L)+' + '+pf(c*L/dd,L)+' = '+pf(a*L/b+c*L/dd,L)+'.',['Mets les deux fractions au même dénominateur ('+L+').'],0.0006);};
  G.fracmul=function(r,d){var q=deuxFr(r,2),a=q[0],b=q[1],c=q[2],dd=q[3],v=a*c/(b*dd);
    return qn('Calcule '+pf(a,b)+' × '+pf(c,dd)+'. Réponds par une fraction ou un décimal précis.',v,pf(a,b)+'*'+pf(c,dd),pf(a,b)+' × '+pf(c,dd)+' = '+pf(a*c,b*dd)+'.',['On multiplie les numérateurs entre eux et les dénominateurs entre eux.'],0.0006);};
  G.fracdiv=function(r,d){var q=deuxFr(r,2),a=q[0],b=q[1],c=q[2],dd=q[3],v=a*dd/(b*c);
    return qn('Calcule '+pf(a,b)+' ÷ '+pf(c,dd)+'. Réponds par une fraction ou un décimal précis.',v,pf(a,b)+'*'+pf(dd,c),'Diviser par '+pf(c,dd)+', c’est multiplier par '+pf(dd,c)+' : '+pf(a*dd,b*c)+'.',['Diviser par une fraction, c’est multiplier par son inverse.'],0.0006);};
  // =========================================================== PROPORTIONNALITÉ, POURCENTAGES
  G.prop=function(r,d){var k=ent(r,2,9),n=k+ent(r,2,7),u=pick(r,[50,75,100,125,150,200,250]),o=pick(r,['kg de riz','cahiers','litres de jus','mètres de tissu','sacs de ciment']);
    return qn('Si '+k+' '+o+' coûtent '+(k*u)+' KMF, combien coûtent '+n+' '+o+' (en KMF) ?',n*u,A(n*u),'Prix de 1 : '+(k*u)+' ÷ '+k+' = '+u+' KMF ; pour '+n+' : '+n+' × '+u+' = '+(n*u)+' KMF.',['Cherche d’abord le prix d’une seule unité.']);};
  G.pct=function(r,d){var p=pick(r,[10,20,25,50,15,30]),v=ent(r,2,20)*100;
    if(d===1)return qn('Calcule '+p+' % de '+v+'.',v*p/100,A(v*p/100),p+' % de '+v+' = '+v+' × '+p+' ÷ 100 = '+(v*p/100)+'.',['Prendre '+p+' %, c’est multiplier par '+p+' puis diviser par 100.']);
    if(d===2)return qn('Un article coûte '+v+' KMF. Il baisse de '+p+' %. Quel est son nouveau prix (KMF) ?',v-v*p/100,A(v-v*p/100),'Remise : '+(v*p/100)+' KMF ; nouveau prix : '+v+' − '+(v*p/100)+' = '+(v-v*p/100)+' KMF.',['Calcule d’abord la remise.']);
    var a=pick(r,[10,20,25]),b=pick(r,[10,20]),f=v*(1+a/100)*(1-b/100);
    return qn('Un prix de '+v+' KMF augmente de '+a+' %, puis baisse de '+b+' %. Quel est le prix final (KMF) ?',f,A(f),v+' × '+nb(1+a/100)+' × '+nb(1-b/100)+' = '+nb(f)+' KMF. Les pourcentages ne s’annulent pas.',['Multiplie par le coefficient de chaque évolution : 1 + '+a+'/100, puis 1 − '+b+'/100.'],0.01);};
  G.echelle=function(r,d){var s=pick(r,[10000,25000,50000,100000,200000]),l=ent(r,2,9),km=l*s/100000;
    return qn('Sur une carte à l’échelle 1/'+s+', deux villes sont distantes de '+l+' cm. Quelle est la distance réelle, en km ?',km,A(km),l+' cm × '+s+' = '+(l*s)+' cm = '+nb(km)+' km.',['Distance réelle = distance sur la carte × dénominateur de l’échelle. Convertis ensuite les cm en km (1 km = 100 000 cm).']);};
  G.evol=function(r,d){var p=pick(r,[5,10,15,20,25,30]),v=ent(r,2,20)*100,t=r()<0.5;
    if(t)return qn('Quel est le coefficient multiplicateur associé à une baisse de '+p+' % ?',1-p/100,A(1-p/100),'1 − '+p+'/100 = '+nb(1-p/100)+'.',['Baisse de t % : on multiplie par 1 − t/100.']);
    return qn('Un prix de '+v+' KMF augmente de '+p+' %. Quel est le nouveau prix (KMF) ?',v*(1+p/100),A(v*(1+p/100)),v+' × '+nb(1+p/100)+' = '+nb(v*(1+p/100))+' KMF.',['Hausse de t % : on multiplie par 1 + t/100.']);};
  // =========================================================== GÉOMÉTRIE
  G.angtri=function(r,d){var a=ent(r,25,90),b=ent(r,20,150-a),v=180-a-b;
    return qn('Dans un triangle, deux angles mesurent '+a+'° et '+b+'°. Combien mesure le troisième angle (en degrés) ?',v,A(v),'La somme des angles d’un triangle vaut 180° : 180 − '+a+' − '+b+' = '+v+'°.',['La somme des trois angles d’un triangle est 180°.']);};
  G.angsup=function(r,d){var a=ent(r,15,85);
    if(r()<0.5)return qn('Deux angles sont complémentaires. L’un mesure '+a+'°. Combien mesure l’autre (en degrés) ?',90-a,A(90-a),'Complémentaires : somme de 90°, donc 90 − '+a+' = '+(90-a)+'°.',['Deux angles complémentaires ont une somme de 90°.']);
    return qn('Deux angles sont supplémentaires. L’un mesure '+(a+30)+'°. Combien mesure l’autre (en degrés) ?',150-a,A(150-a),'Supplémentaires : somme de 180°, donc 180 − '+(a+30)+' = '+(150-a)+'°.',['Deux angles supplémentaires ont une somme de 180°.']);};
  G.angcentral=function(r,d){var a=2*ent(r,20,80);
    return qn('Un angle au centre mesure '+a+'°. Combien mesure l’angle inscrit qui intercepte le même arc (en degrés) ?',a/2,A(a/2),'L’angle inscrit vaut la moitié de l’angle au centre : '+a+' ÷ 2 = '+(a/2)+'°.',['Angle inscrit = angle au centre ÷ 2.']);};
  G.perimtri=function(r,d){var a=ent(r,4,10+4*d),b=ent(r,3,a+3);
    return qn('Un triangle isocèle a deux côtés égaux de '+a+' cm et une base de '+b+' cm. Quel est son périmètre (en cm) ?',2*a+b,A(2*a+b),'P = '+a+' + '+a+' + '+b+' = '+(2*a+b)+' cm.',['Additionne les trois côtés.']);};
  G.aire=function(r,d){var t=pick(r,['rect','tri','trap','carre']),a=ent(r,3,10+3*d),b=ent(r,3,10+3*d),v;
    if(t==='rect')return qn('Quelle est l’aire (en cm²) d’un rectangle de '+a+' cm sur '+b+' cm ?',a*b,A(a*b),'Aire = '+a+' × '+b+' = '+(a*b)+' cm².',['Aire du rectangle = longueur × largeur.']);
    if(t==='carre')return qn('Quelle est l’aire (en cm²) d’un carré de côté '+a+' cm ?',a*a,A(a*a),'Aire = '+a+' × '+a+' = '+(a*a)+' cm².',['Aire du carré = côté × côté.']);
    if(t==='tri')return qn('Quelle est l’aire (en cm²) d’un triangle de base '+(2*a)+' cm et de hauteur '+b+' cm ?',a*b,A(a*b),'Aire = base × hauteur ÷ 2 = '+(2*a)+' × '+b+' ÷ 2 = '+(a*b)+' cm².',['Aire du triangle = base × hauteur ÷ 2.']);
    var pb=ent(r,2,8),gb=pb+2*ent(r,1,4),h=ent(r,2,8);v=(gb+pb)/2*h;
    return qn('Un trapèze a pour bases '+gb+' cm et '+pb+' cm et pour hauteur '+h+' cm. Quelle est son aire (en cm²) ?',v,A(v),'Aire = (grande base + petite base) × hauteur ÷ 2 = ('+gb+' + '+pb+') × '+h+' ÷ 2 = '+v+' cm².',['Aire du trapèze = (B + b) × h ÷ 2.']);};
  G.cercle=function(r,d){var R=ent(r,2,6+3*d),t=pick(r,['p','a']);
    if(t==='p')return qn('Quel est le périmètre d’un cercle de rayon '+R+' cm ? Réponds en fonction de π (ex. 6π).',2*R*Math.PI,2*R+'pi','P = 2 × π × '+R+' = '+(2*R)+'π cm.',['Périmètre du cercle = 2 × π × rayon.']);
    return qn('Quelle est l’aire d’un disque de rayon '+R+' cm ? Réponds en fonction de π (ex. 9π).',R*R*Math.PI,R*R+'pi','Aire = π × '+R+'² = '+(R*R)+'π cm².',['Aire du disque = π × rayon × rayon.']);};
  G.arc=function(r,d){var R=ent(r,3,12),th=pick(r,[30,45,60,90,120,180]),v=2*R*th/360;
    return qn('Un secteur angulaire de '+th+'° est découpé dans un cercle de rayon '+R+' cm. Quelle est la longueur de l’arc, en fonction de π (ex. 4π) ?',v*Math.PI,A(v)+'*pi','Arc = '+th+'/360 × 2π × '+R+' = '+nb(v)+'π cm.',['Longueur de l’arc = (angle ÷ 360) × périmètre du cercle.'],0.0005*Math.max(1,v));};
  G.axes=function(r,d){var t=pick(r,[['un carré',4],['un rectangle (non carré)',2],['un triangle équilatéral',3],['un hexagone régulier',6],['un pentagone régulier',5],['un losange (non carré)',2],['un triangle isocèle (non équilatéral)',1]]);
    return qn('Combien d’axes de symétrie possède '+t[0]+' ?',t[1],A(t[1]),'Ce polygone possède '+t[1]+' axe(s) de symétrie.',['Imagine les plis qui superposent la figure sur elle-même.']);};
  G.diag=function(r,d){var n=ent(r,5,9+3*d),v=n*(n-3)/2;
    return qn('Combien de diagonales possède un polygone convexe à '+n+' côtés ?',v,A(v),'n(n − 3) ÷ 2 = '+n+' × '+(n-3)+' ÷ 2 = '+v+'.',['De chaque sommet partent n − 3 diagonales ; chaque diagonale est comptée deux fois.']);};
  G.somangles=function(r,d){var n=ent(r,5,8+3*d);
    return qn('Quelle est la somme des angles d’un polygone convexe à '+n+' côtés (en degrés) ?',(n-2)*180,A((n-2)*180),'(n − 2) × 180 = '+(n-2)+' × 180 = '+((n-2)*180)+'°.',['Un polygone à n côtés se découpe en n − 2 triangles.']);};
  G.angreg=function(r,d){var n=pick(r,[3,4,5,6,8,9,10,12]);
    if(r()<0.5)return qn('Quel est l’angle au centre (en degrés) d’un polygone régulier à '+n+' côtés ?',360/n,A(360/n),'360 ÷ '+n+' = '+(360/n)+'°.',['L’angle au centre vaut 360° ÷ nombre de côtés.']);
    var v=(n-2)*180/n;return qn('Quel est l’angle intérieur (en degrés) d’un polygone régulier à '+n+' côtés ?',v,A(v),'(n − 2) × 180 ÷ n = '+(n-2)+' × 180 ÷ '+n+' = '+v+'°.',['Somme des angles = (n − 2) × 180, à partager en n angles égaux.']);};
  G.mediat=function(r,d){var a=ent(r,3,12);
    if(r()<0.5)return qn('Le point M est sur la médiatrice de [AB] et MA = '+a+' cm. Quelle est la longueur MB (en cm) ?',a,A(a),'Un point de la médiatrice est à égale distance des extrémités : MB = MA = '+a+' cm.',['Tout point de la médiatrice est équidistant de A et de B.']);
    return qn('I est le milieu de [AB] et AB = '+(2*a)+' cm. Quelle est la longueur AI (en cm) ?',a,A(a),'AI = AB ÷ 2 = '+(2*a)+' ÷ 2 = '+a+' cm.',['Le milieu partage le segment en deux parties égales.']);};
  G.pytha=function(r,d){var t=pick(r,[[3,4,5],[6,8,10],[5,12,13],[8,15,17],[9,12,15],[7,24,25],[20,21,29],[12,16,20],[15,20,25],[10,24,26]].slice(0,4+3*d)),a=t[0],b=t[1],h=t[2];
    if(r()<0.5)return qn('Un triangle est rectangle avec des côtés de l’angle droit de '+a+' cm et '+b+' cm. Quelle est la longueur de l’hypoténuse (en cm) ?',h,A(h),'Pythagore : h² = '+a+'² + '+b+'² = '+(a*a+b*b)+', donc h = '+h+' cm.',['Hypoténuse² = somme des carrés des deux autres côtés.']);
    return qn('Un triangle rectangle a une hypoténuse de '+h+' cm et un côté de l’angle droit de '+a+' cm. Quelle est la longueur de l’autre côté (en cm) ?',b,A(b),'b² = '+h+'² − '+a+'² = '+(h*h-a*a)+', donc b = '+b+' cm.',['Le carré d’un côté de l’angle droit = hypoténuse² − autre côté².']);};
  G.thales=function(r,d){var k=ent(r,2,4),a=ent(r,2,6),b=ent(r,3,8);
    if(d<3)return qn('Dans un triangle ABC, M ∈ [AB] et N ∈ [AC] avec (MN) ∥ (BC). On a AM = '+a+', AB = '+(a*k)+' et MN = '+b+'. Que vaut BC ?',b*k,A(b*k),'Thalès : AM/AB = MN/BC, donc BC = '+b+' × '+(a*k)+' ÷ '+a+' = '+(b*k)+'.',['Écris l’égalité des rapports AM/AB = MN/BC.']);
    var c=ent(r,3,7);return qn('Dans un triangle ABC, M ∈ [AB] et N ∈ [AC] avec (MN) ∥ (BC). On a AM = '+a+', AB = '+(a*k)+' et AC = '+(c*k)+'. Que vaut AN ?',c,A(c),'Thalès : AM/AB = AN/AC, donc AN = '+(c*k)+' × '+a+' ÷ '+(a*k)+' = '+c+'.',['AM/AB = AN/AC.']);};
  G.trigo=function(r,d){var t=pick(r,[[3,4,5],[5,12,13],[8,15,17],[6,8,10],[20,21,29]]),a=t[0],b=t[1],h=t[2],k=pick(r,['cos','sin','tan']);
    var nom={cos:'le cosinus',sin:'le sinus',tan:'la tangente'}[k],num=k==='cos'?a:b,den=k==='tan'?a:h,def={cos:'côté adjacent ÷ hypoténuse',sin:'côté opposé ÷ hypoténuse',tan:'côté opposé ÷ côté adjacent'}[k];
    return qn('Le triangle ABC est rectangle en A avec AB = '+a+', AC = '+b+' et BC = '+h+'. Calcule '+nom+' de l’angle B (fraction ou décimal précis).',num/den,pf(num,den),k+'(B) = '+def+' = '+pf(num,den)+'.',['Pour l’angle B : adjacent = AB, opposé = AC, hypoténuse = BC.'],0.0006);};
  G.homot=function(r,d){var k=pick(r,[2,3,4,0.5,1.5]),L=ent(r,2,10)*2;
    if(d<3)return qn('Une homothétie de rapport '+nb(k)+' transforme un segment de '+L+' cm. Quelle est la longueur de son image (en cm) ?',k*L,A(k*L),'Les longueurs sont multipliées par '+nb(k)+' : '+nb(k)+' × '+L+' = '+nb(k*L)+' cm.',['Dans une homothétie de rapport k, les longueurs sont multipliées par |k|.']);
    var a=ent(r,3,12);return qn('Une homothétie de rapport '+nb(k)+' transforme une figure d’aire '+a+' cm². Quelle est l’aire de l’image (en cm²) ?',k*k*a,A(k*k*a),'Les aires sont multipliées par k² = '+nb(k*k)+' : '+nb(k*k)+' × '+a+' = '+nb(k*k*a)+' cm².',['Les aires sont multipliées par le carré du rapport.']);};
  // =========================================================== SOLIDES
  G.volpave=function(r,d){var a=ent(r,2,5+2*d),b=ent(r,2,8),c=ent(r,2,8);
    return qn('Quel est le volume (en cm³) d’un pavé droit de dimensions '+a+' cm, '+b+' cm et '+c+' cm ?',a*b*c,A(a*b*c),'V = '+a+' × '+b+' × '+c+' = '+(a*b*c)+' cm³.',['Volume du pavé droit = longueur × largeur × hauteur.']);};
  G.volcyl=function(r,d){var R=ent(r,2,5+d),h=ent(r,2,9);
    return qn('Quel est le volume (en cm³) d’un cylindre de rayon '+R+' cm et de hauteur '+h+' cm ? Réponds en fonction de π.',R*R*h*Math.PI,(R*R*h)+'pi','V = π × '+R+'² × '+h+' = '+(R*R*h)+'π cm³.',['Volume du cylindre = π × rayon² × hauteur.']);};
  G.volprisme=function(r,d){var b=2*ent(r,2,6),h=ent(r,3,8),H=ent(r,3,10);
    return qn('Un prisme droit a pour base un triangle de base '+b+' cm et de hauteur '+h+' cm ; sa hauteur est '+H+' cm. Quel est son volume (en cm³) ?',b*h/2*H,A(b*h/2*H),'Aire de la base : '+b+' × '+h+' ÷ 2 = '+(b*h/2)+' cm² ; V = '+(b*h/2)+' × '+H+' = '+(b*h/2*H)+' cm³.',['Volume du prisme = aire de la base × hauteur.']);};
  G.volpyr=function(r,d){var a=ent(r,3,9),k=ent(r,2,6);
    return qn('Une pyramide a pour base un carré de côté '+a+' cm et pour hauteur '+(3*k)+' cm. Quel est son volume (en cm³) ?',a*a*k,A(a*a*k),'V = (aire de la base × hauteur) ÷ 3 = '+(a*a)+' × '+(3*k)+' ÷ 3 = '+(a*a*k)+' cm³.',['Volume de la pyramide = aire de la base × hauteur ÷ 3.']);};
  G.volcone=function(r,d){var R=ent(r,2,7),k=ent(r,2,6);
    return qn('Un cône a un rayon de base de '+R+' cm et une hauteur de '+(3*k)+' cm. Quel est son volume (en cm³), en fonction de π ?',R*R*k*Math.PI,(R*R*k)+'pi','V = (1/3) × π × '+R+'² × '+(3*k)+' = '+(R*R*k)+'π cm³.',['Volume du cône = π × rayon² × hauteur ÷ 3.']);};
  G.volsphere=function(r,d){var m=ent(r,1,3),R=3*m,v=36*m*m*m;
    return qn('Quel est le volume d’une boule de rayon '+R+' cm, en fonction de π (en cm³) ?',v*Math.PI,v+'pi','V = (4/3) × π × '+R+'³ = (4/3) × '+(R*R*R)+'π = '+v+'π cm³.',['Volume de la boule = 4/3 × π × rayon³.']);};
  // =========================================================== ALGÈBRE
  G.evallit=function(r,d){var x=ent(r,2,6+2*d),a=ent(r,2,8),b=ent(r,1,9),c=ent(r,1,4);
    if(d===1)return qn('Calcule '+a+'x + '+b+' pour x = '+x+'.',a*x+b,A(a*x+b),a+' × '+x+' + '+b+' = '+(a*x+b)+'.',['Remplace x par '+x+' partout.']);
    if(d===2)return qn('Calcule '+a+'x² − '+b+' pour x = '+x+'.',a*x*x-b,A(a*x*x-b),a+' × '+x+'² − '+b+' = '+(a*x*x-b)+'.',['x² signifie x × x.']);
    return qn('Calcule '+a+'(x + '+b+') − '+c+'x² pour x = '+x+'.',a*(x+b)-c*x*x,A(a*(x+b)-c*x*x),a+' × '+(x+b)+' − '+c+' × '+(x*x)+' = '+(a*(x+b)-c*x*x)+'.',['Calcule la parenthèse, puis x², puis les produits.']);};
  G.reduire=function(r,d){var a=ent(r,2,9),b=ent(r,2,9),c=ent(r,1,a+b-1),e=ent(r,1,9),f=ent(r,1,e+5);
    if(d===1)return qx('Réduis : '+a+'x + '+b+'x − '+c+'x.',(a+b-c)+'x',a+'x + '+b+'x − '+c+'x = ('+a+' + '+b+' − '+c+')x = '+(a+b-c)+'x.',['Additionne les coefficients de x.']);
    if(d===2)return qx('Réduis : '+a+'x + '+e+' + '+b+'x − '+f+'.',(a+b)+'x+'+(e-f),(a+b)+'x + '+par(e-f)+'.',['Regroupe les termes en x, puis les nombres seuls.']);
    return qx('Réduis : '+a+'x² + '+b+'x − '+c+'x² + '+e+'x.',poly([a-c,b+e,0],'x',true),poly([a-c,b+e,0],'x')+'.',['Regroupe les x², puis les x.']);};
  G.dev=function(r,d){var k=ent(r,2,6),a=ent(r,-7,7)||3,b=ent(r,-7,7)||-2,c=ent(r,2,4),e=ent(r,-5,5)||2;
    if(d===1)return qx('Développe et réduis : '+k+'(x '+(a<0?'−':'+')+' '+Math.abs(a)+').',poly([k,k*a],'x',true),poly([k,k*a],'x')+'.',['Distribue '+k+' sur chaque terme de la parenthèse.'],'(');
    if(d===2)return qx('Développe et réduis : (x '+(a<0?'−':'+')+' '+Math.abs(a)+')(x '+(b<0?'−':'+')+' '+Math.abs(b)+').',poly([1,a+b,a*b],'x',true),'x² '+(a+b<0?'−':'+')+' '+Math.abs(a+b)+'x '+(a*b<0?'−':'+')+' '+Math.abs(a*b)+'.',['Double distributivité : (a+b)(c+d) = ac + ad + bc + bd.'],'(');
    return qx('Développe et réduis : ('+c+'x '+(a<0?'−':'+')+' '+Math.abs(a)+')('+k+'x '+(e<0?'−':'+')+' '+Math.abs(e)+').',poly([c*k,c*e+a*k,a*e],'x',true),poly([c*k,c*e+a*k,a*e],'x')+'.',['Double distributivité, puis regroupe les termes en x.'],'(');};
  G.eq1=function(r,d){var x=ent(r,-6,12),a=ent(r,2,9),b=ent(r,-9,15),c,e;
    if(d===1){c=a*x+b;return qn('Résous : '+poly([a,b],'x')+' = '+c+'. Donne la valeur de x.',x,A(x),a+'x = '+(c-b)+', donc x = '+(c-b)+' ÷ '+a+' = '+x+'.',['Isole le terme en x : enlève '+par(b)+' des deux côtés, puis divise par '+a+'.']);}
    var cc=a+ent(r,1,5),dd=ent(r,-9,15);e=(a-cc)*x+b-dd;// choisit dd pour que x soit solution : a x + b = cc x + dd
    dd=a*x+b-cc*x;
    return qn('Résous : '+poly([a,b],'x')+' = '+poly([cc,dd],'x')+'. Donne la valeur de x.',x,A(x),'On regroupe : '+(a-cc)+'x = '+(dd-b)+', donc x = '+x+'.',['Mets les termes en x d’un côté et les nombres de l’autre.']);};
  G.ineq=function(r,d){var a=ent(r,2,6),x=ent(r,2,9),b=ent(r,-8,8),c=a*x+b,n=x+1;
    return qn('Résous '+poly([a,b],'x')+' > '+c+'. Quel est le plus petit entier x qui convient ?',n,A(n),poly([a,b],'x')+' > '+c+' ⇔ '+a+'x > '+(c-b)+' ⇔ x > '+x+'. Le plus petit entier est '+n+'.',['Résous comme une équation : l’inégalité est stricte, donc x = '+x+' ne convient pas.']);};
  G.prodnul=function(r,d){var p=ent(r,-7,7),q=ent(r,-7,7);if(p===q)q=p+3;
    return qs('Résous ('+'x '+(p<0?'+':'−')+' '+Math.abs(p)+')(x '+(q<0?'+':'−')+' '+Math.abs(q)+') = 0. Donne les solutions séparées par « ; ».',[p,q],'Un produit est nul si l’un de ses facteurs est nul : x = '+p+' ou x = '+q+'.',['Un produit de facteurs est nul si et seulement si l’un des facteurs est nul.']);};
  G.rac=function(r,d){var a=ent(r,2,6),b=pick(r,[2,3,5,6,7]);
    if(d<2)return qn('Simplifie √'+(a*a*b)+' : écris-le sous la forme p√q (par exemple 3√2).',a*Math.sqrt(b),a+'*sqrt('+b+')','√'+(a*a*b)+' = √('+(a*a)+' × '+b+') = '+a+'√'+b+'.',['Cherche un carré parfait qui divise '+(a*a*b)+'.']);
    var c=ent(r,2,6);return qn('Écris √'+(a*a*b)+' + √'+(c*c*b)+' sous la forme p√q (par exemple 5√3).',(a+c)*Math.sqrt(b),(a+c)+'*sqrt('+b+')','√'+(a*a*b)+' = '+a+'√'+b+' et √'+(c*c*b)+' = '+c+'√'+b+', donc la somme vaut '+(a+c)+'√'+b+'.',['Simplifie chaque racine, puis additionne les termes en √'+b+'.']);};
  G.racmul=function(r,d){var k=pick(r,[2,3,5,6]),m=ent(r,2,6);
    return qn('Calcule √'+k+' × √'+(k*m*m)+'.',k*m,A(k*m),'√a × √b = √(ab) : √('+k+' × '+(k*m*m)+') = √'+(k*k*m*m)+' = '+(k*m)+'.',['√a × √b = √(a × b).']);};
  G.absval=function(r,d){var a=ent(r,-9,9),b=ent(r,-9,9),c=ent(r,-9,9);
    return qn('Calcule |'+par(a)+' − '+par(b)+'| + |'+par(c)+'|.',Math.abs(a-b)+Math.abs(c),A(Math.abs(a-b)+Math.abs(c)),'|'+(a-b)+'| + |'+c+'| = '+Math.abs(a-b)+' + '+Math.abs(c)+' = '+(Math.abs(a-b)+Math.abs(c))+'.',['La valeur absolue d’un nombre est sa distance à 0 : elle est toujours positive.']);};
  G.absset=function(r,d){var a=ent(r,-6,8),b=ent(r,2,7);
    return qs('Résous |x '+(a<0?'+':'−')+' '+Math.abs(a)+'| = '+b+'. Donne les solutions séparées par « ; ».',[a-b,a+b],'x '+(a<0?'+':'−')+' '+Math.abs(a)+' = '+b+' ou x '+(a<0?'+':'−')+' '+Math.abs(a)+' = −'+b+', donc x = '+(a+b)+' ou x = '+(a-b)+'.',['|u| = b signifie u = b ou u = −b.']);};
  G.interv=function(r,d){var a=ent(r,-8,4),b=a+ent(r,3,10);
    if(r()<0.5)return qn('Combien d’entiers appartiennent à l’intervalle ['+a+' ; '+b+'] ?',b-a+1,A(b-a+1),'De '+a+' à '+b+' inclus : '+b+' − '+par(a)+' + 1 = '+(b-a+1)+'.',['Les deux bornes comptent : b − a + 1.']);
    return qn('Combien d’entiers appartiennent à l’intervalle ] '+a+' ; '+b+' ] ?',b-a,A(b-a),'La borne '+a+' est exclue : '+b+' − '+par(a)+' = '+(b-a)+'.',['La borne ouverte ne compte pas.']);};
  G.affine=function(r,d){var a=ent(r,-5,6)||2,b=ent(r,-9,9),k=ent(r,-5,6);
    if(r()<0.5)return qn('f est la fonction affine définie par f(x) = '+poly([a,b],'x')+'. Calcule f('+k+').',a*k+b,A(a*k+b),'f('+k+') = '+a+' × '+par(k)+' + '+par(b)+' = '+(a*k+b)+'.',['Remplace x par '+par(k)+'.']);
    return qn('f(x) = '+poly([a,b],'x')+'. Quel nombre a pour image '+(a*k+b)+' par f ?',k,A(k),a+'x '+(b<0?'−':'+')+' '+Math.abs(b)+' = '+(a*k+b)+' donne x = '+k+'.',['Résous l’équation f(x) = '+(a*k+b)+'.']);};
  G.sysx=function(r,d){var x=ent(r,-4,8),y=ent(r,-4,8),a1,b1,a2,b2;
    do{a1=ent(r,1,4);b1=ent(r,-3,4)||1;a2=ent(r,1,4);b2=ent(r,-3,4)||-1;}while(a1*b2-a2*b1===0);
    var c1=a1*x+b1*y,c2=a2*x+b2*y,askx=r()<0.5,v=askx?x:y;
    return qn('Résous le système : (1) '+poly([a1,0],'x').replace(/ \+ 0| − 0/,'')+(b1<0?' − ':' + ')+(Math.abs(b1)===1?'':Math.abs(b1))+'y = '+c1+'   (2) '+a2+'x'+(b2<0?' − ':' + ')+(Math.abs(b2)===1?'':Math.abs(b2))+'y = '+c2+'. Donne la valeur de '+(askx?'x':'y')+'.',v,A(v),'Par substitution ou combinaison, on trouve x = '+x+' et y = '+y+'.',['Multiplie les équations pour éliminer une inconnue, ou exprime-en une en fonction de l’autre.']);};
  G.droite=function(r,d){var a=ent(r,-4,4)||2,b=ent(r,-5,5),x1=ent(r,-3,1),x2=x1+ent(r,1,4);
    return qe('A('+x1+' ; '+(a*x1+b)+') et B('+x2+' ; '+(a*x2+b)+') sont deux points d’une droite. Donne l’équation réduite de la droite (AB) sous la forme y = ax + b.','y='+poly([a,b],'x',true),'Coefficient directeur : ('+(a*x2+b)+' − '+par(a*x1+b)+') ÷ ('+x2+' − '+par(x1)+') = '+a+', puis l’ordonnée à l’origine est '+b+' : y = '+poly([a,b],'x')+'.',['Coefficient directeur a = (yB − yA) ÷ (xB − xA).','Trouve b en remplaçant x et y par les coordonnées de A.']);};
  G.fimage=function(r,d){var a=ent(r,1,4),b=ent(r,-5,5),c=ent(r,-6,6),k=ent(r,-3,4);
    return qn('f(x) = '+poly([a,b,c],'x')+'. Calcule f('+k+').',a*k*k+b*k+c,A(a*k*k+b*k+c),'f('+k+') = '+a+' × '+par(k)+'² + '+par(b)+' × '+par(k)+' + '+par(c)+' = '+(a*k*k+b*k+c)+'.',['Remplace x par '+par(k)+' en gardant les parenthèses pour les signes.']);};
  // =========================================================== VECTEURS, REPÈRE
  G.vecsum=function(r,d){var a=ent(r,-6,6),b=ent(r,-6,6),c=ent(r,-6,6),e=ent(r,-6,6),k=ent(r,2,3),ox=r()<0.5;
    if(d<2)return qn('On donne u('+a+' ; '+b+') et v('+c+' ; '+e+'). Quelle est '+(ox?'l’abscisse':'l’ordonnée')+' du vecteur u + v ?',ox?a+c:b+e,A(ox?a+c:b+e),'u + v a pour coordonnées ('+(a+c)+' ; '+(b+e)+').',['On additionne les coordonnées de même rang.']);
    return qn('On donne u('+a+' ; '+b+') et v('+c+' ; '+e+'). Quelle est '+(ox?'l’abscisse':'l’ordonnée')+' du vecteur '+k+'u − v ?',ox?k*a-c:k*b-e,A(ox?k*a-c:k*b-e),k+'u − v a pour coordonnées ('+(k*a-c)+' ; '+(k*b-e)+').',['Multiplie chaque coordonnée de u par '+k+', puis soustrais celles de v.']);};
  G.vecnorm=function(r,d){var t=pick(r,[[3,4,5],[6,8,10],[5,12,13],[8,15,17]]),sa=r()<0.5?1:-1,sb=r()<0.5?1:-1;
    return qn('Calcule la norme du vecteur u('+(sa*t[0])+' ; '+(sb*t[1])+').',t[2],A(t[2]),'‖u‖ = √('+t[0]*t[0]+' + '+t[1]*t[1]+') = √'+(t[2]*t[2])+' = '+t[2]+'.',['‖u‖ = √(x² + y²).']);};
  G.milieu=function(r,d){var x1=ent(r,-8,8),x2=x1+2*ent(r,1,5),y1=ent(r,-8,8),y2=y1+2*ent(r,-4,4),ox=r()<0.5;
    return qn('Dans un repère, A('+x1+' ; '+y1+') et B('+x2+' ; '+y2+'). Quelle est '+(ox?'l’abscisse':'l’ordonnée')+' du milieu de [AB] ?',ox?(x1+x2)/2:(y1+y2)/2,A(ox?(x1+x2)/2:(y1+y2)/2),'Le milieu a pour coordonnées (('+x1+' + '+par(x2)+') ÷ 2 ; ('+y1+' + '+par(y2)+') ÷ 2) = ('+(x1+x2)/2+' ; '+(y1+y2)/2+').',['Les coordonnées du milieu sont les moyennes des coordonnées de A et B.']);};
  G.distrep=function(r,d){var t=pick(r,[[3,4,5],[6,8,10],[5,12,13],[8,15,17]]),x=ent(r,-5,5),y=ent(r,-5,5),sa=r()<0.5?1:-1,sb=r()<0.5?1:-1;
    return qn('Dans un repère orthonormé, A('+x+' ; '+y+') et B('+(x+sa*t[0])+' ; '+(y+sb*t[1])+'). Calcule la distance AB.',t[2],A(t[2]),'AB = √(('+(sa*t[0])+')² + ('+(sb*t[1])+')²) = √'+(t[2]*t[2])+' = '+t[2]+'.',['AB = √((xB − xA)² + (yB − yA)²).']);};
  G.colin=function(r,d){var a=ent(r,1,4),b=ent(r,-5,5)||2,m=ent(r,2,4)*(r()<0.5?1:-1);
    return qn('Pour quelle valeur de k les vecteurs u('+a+' ; '+b+') et v('+(m*a)+' ; k) sont-ils colinéaires ?',m*b,A(m*b),'Colinéaires ⇔ '+a+' × k − '+par(b)+' × '+par(m*a)+' = 0, donc k = '+(m*b)+'.',['u et v sont colinéaires si x·y′ − y·x′ = 0.']);};
  G.prodscal2=function(r,d){var a=ent(r,1,4),b=ent(r,-4,4)||2,c=ent(r,-5,5),e=ent(r,-5,5),s=ent(r,1,3);
    if(r()<0.5)return qn('On donne u('+a+' ; '+b+') et v('+c+' ; '+e+'). Calcule le produit scalaire u · v.',a*c+b*e,A(a*c+b*e),'u · v = '+a+' × '+par(c)+' + '+par(b)+' × '+par(e)+' = '+(a*c+b*e)+'.',['u · v = xx′ + yy′.']);
    return qn('Pour quelle valeur de k les vecteurs u('+a+' ; '+b+') et v(k ; '+(a*s)+') sont-ils orthogonaux ?',-b*s,A(-b*s),'u · v = '+a+'k + '+par(b)+' × '+(a*s)+' = 0 donne k = '+(-b*s)+'.',['Orthogonaux ⇔ u · v = 0.']);};
  G.prodscal3=function(r,d){var u=[ent(r,-4,5),ent(r,-4,5),ent(r,-4,5)],v=[ent(r,-4,5),ent(r,-4,5),ent(r,-4,5)],s=u[0]*v[0]+u[1]*v[1]+u[2]*v[2];
    return qn('Dans ℝ³, u = ('+u.join(' ; ')+') et v = ('+v.join(' ; ')+'). Calcule le produit scalaire u · v.',s,A(s),'u · v = '+u[0]*v[0]+' + '+u[1]*v[1]+' + '+u[2]*v[2]+' = '+s+'.',['Additionne les produits des coordonnées de même rang.']);};
  // =========================================================== STATISTIQUES, PROBABILITÉS
  G.moy=function(r,d){var n=ent(r,4,6),l=[];for(var i=0;i<n;i++)l.push(ent(r,4,18));l[n-1]+=(-l.reduce(function(a,b){return a+b;},0))%n+n;l[n-1]-=(l.reduce(function(a,b){return a+b;},0)%n);var s=l.reduce(function(a,b){return a+b;},0);
    return qn('Quelle est la moyenne de la série : '+l.join(' ; ')+' ?',s/n,A(s/n),'Somme = '+s+' ; moyenne = '+s+' ÷ '+n+' = '+(s/n)+'.',['Moyenne = somme des valeurs ÷ nombre de valeurs.']);};
  G.med=function(r,d){var l=[];for(var i=0;i<5;i++)l.push(ent(r,4,30));var s=l.slice().sort(function(a,b){return a-b;});
    return qn('Quelle est la médiane de la série : '+l.join(' ; ')+' ?',s[2],A(s[2]),'On range : '+s.join(' ; ')+'. La valeur centrale est '+s[2]+'.',['Range d’abord les valeurs dans l’ordre croissant.']);};
  G.ecartype=function(r,d){var t=pick(r,[[1,7,5],[2,14,10],[3,21,15],[7,17,13]]),m=ent(r,20,60),l=[m-t[0],m+t[0],m-t[1],m+t[1]];
    return qn('Quel est l’écart-type (de la population) de la série : '+shuffle(r,l).join(' ; ')+' ?',t[2],A(t[2]),'Moyenne '+m+' ; variance = ('+t[0]*t[0]+' + '+t[0]*t[0]+' + '+t[1]*t[1]+' + '+t[1]*t[1]+') ÷ 4 = '+(t[2]*t[2])+' ; écart-type = '+t[2]+'.',['Calcule la moyenne, puis la moyenne des carrés des écarts à la moyenne.']);};
  G.proba=function(r,d){var a=ent(r,2,8),b=ent(r,2,8),c=ent(r,1,6),n=a+b+c;
    return qn('Un sac contient '+a+' boules rouges, '+b+' bleues et '+c+' vertes. On tire une boule au hasard. Quelle est la probabilité qu’elle soit rouge ? (fraction ou décimal précis)',a/n,pf(a,n),'P = cas favorables ÷ cas possibles = '+pf(a,n)+'.',['Nombre de boules rouges ÷ nombre total de boules.'],0.0006);};
  G.probacond=function(r,d){var pa=pick(r,[0.4,0.5,0.6,0.8]),x=pick(r,[0.1,0.2,0.3]),pab=Math.round(pa*x*100)/100;
    return qn('P(A) = '+nb(pa)+' et P(A ∩ B) = '+nb(pab)+'. Calcule P'+'ᴀ(B) (fraction ou décimal).',x,A(x),'P_A(B) = P(A ∩ B) ÷ P(A) = '+nb(pab)+' ÷ '+nb(pa)+' = '+nb(x)+'.',['P_A(B) = P(A ∩ B) ÷ P(A).'],0.0006);};
  G.binom=function(r,d){var n=ent(r,4,8),k=ent(r,1,n-1),v=C(n,k)*Math.pow(0.5,n);
    return qn('X suit la loi binomiale B('+n+' ; 0,5). Calcule P(X = '+k+') (arrondi au millième ou valeur exacte).',v,C(n,k)+'*0.5^'+n,'P(X = k) = C('+n+', '+k+') × 0,5^'+k+' × 0,5^'+(n-k)+' = '+C(n,k)+' ÷ '+Math.pow(2,n)+' ≈ '+nb(Math.round(v*1000)/1000)+'.',['P(X = k) = C(n,k) × pᵏ × (1−p)ⁿ⁻ᵏ.'],0.0006);};
  G.esperance=function(r,d){var v=[ent(r,0,4),ent(r,5,10),ent(r,11,20)],p=pick(r,[[5,3,2],[2,5,3],[4,4,2],[1,6,3],[6,2,2]]),e=(v[0]*p[0]+v[1]*p[1]+v[2]*p[2])/10;
    return qn('La variable X prend les valeurs '+v.join(', ')+' avec les probabilités '+p.map(function(x){return nb(x/10);}).join(', ')+'. Calcule l’espérance E(X).',e,A(e),'E(X) = '+v[0]+' × '+nb(p[0]/10)+' + '+v[1]+' × '+nb(p[1]/10)+' + '+v[2]+' × '+nb(p[2]/10)+' = '+nb(e)+'.',['E(X) = somme des valeurs × leurs probabilités.']);};
  G.poisson=function(r,d){var l=pick(r,[1,2,3]),v=Math.exp(-l);
    return qn('X suit la loi de Poisson de paramètre λ = '+l+'. Calcule P(X = 0), arrondi au centième.',v,'exp(-'+l+')','P(X = 0) = e^(−λ) = e^(−'+l+') ≈ '+nb(Math.round(v*1000)/1000)+'.',['P(X = k) = e^(−λ) × λᵏ ÷ k!, avec k = 0.'],0.0051);};
  // =========================================================== ANALYSE (lycée, université)
  G.deriv=function(r,d){var a=ent(r,1,4),b=ent(r,-5,5),c=ent(r,-6,6),e=ent(r,-4,6),k=ent(r,2,4);
    if(d===1)return qx('Dérive f(x) = '+poly([a,b,c,e],'x')+'. Écris f′(x).',poly([3*a,2*b,c],'x',true),'f′(x) = '+poly([3*a,2*b,c],'x')+'.',['(xⁿ)′ = n·xⁿ⁻¹, terme par terme.']);
    if(d===2)return qx('Dérive f(x) = (x² + '+Math.abs(c)+')(x '+(b<0?'−':'+')+' '+Math.abs(b)+'). Écris f′(x) développée.',poly([3,2*b,c*c<0?0:Math.abs(c)],'x',true),'f′ = 2x(x '+(b<0?'−':'+')+' '+Math.abs(b)+') + (x² + '+Math.abs(c)+') = '+poly([3,2*b,Math.abs(c)],'x')+'.',['(uv)′ = u′v + uv′.']);
    return qx('Dérive f(x) = x·e^('+k+'x). Écris f′(x).','exp('+k+'x)*(1+'+k+'x)','f′(x) = e^('+k+'x) + x × '+k+'e^('+k+'x) = e^('+k+'x)(1 + '+k+'x).',['(uv)′ = u′v + uv′ avec u = x et v = e^('+k+'x).']);};
  G.derivval=function(r,d){var a=ent(r,1,4),b=ent(r,-5,5),c=ent(r,-6,6),k=ent(r,-3,4),e=ent(r,-4,6);
    if(d<3)return qn('f(x) = '+poly([a,b,c],'x')+'. Calcule f′('+k+').',2*a*k+b,A(2*a*k+b),'f′(x) = '+poly([2*a,b],'x')+', donc f′('+k+') = '+(2*a*k+b)+'.',['Dérive f, puis remplace x par '+par(k)+'.']);
    return qn('f(x) = '+poly([a,b,c,e],'x')+'. Calcule f′('+k+').',3*a*k*k+2*b*k+c,A(3*a*k*k+2*b*k+c),'f′(x) = '+poly([3*a,2*b,c],'x')+', donc f′('+k+') = '+(3*a*k*k+2*b*k+c)+'.',['Dérive f, puis remplace x par '+par(k)+'.']);};
  G.tangente=function(r,d){var b=ent(r,-4,4),c=ent(r,-5,5),k=ent(r,-2,3),m=2*k+b,p=k*k+b*k+c-m*k;
    return qe('Soit f(x) = '+poly([1,b,c],'x')+'. Donne l’équation réduite de la tangente à la courbe de f au point d’abscisse '+k+' (forme y = mx + p).','y='+poly([m,p],'x',true),'f′('+k+') = '+m+' et f('+k+') = '+(k*k+b*k+c)+' : y = '+m+'(x − '+par(k)+') + '+(k*k+b*k+c)+' = '+poly([m,p],'x')+'.',['Tangente : y = f′(a)(x − a) + f(a).','Calcule d’abord f(a) puis f′(a).']);};
  G.delta=function(r,d){var a=ent(r,1,3),b=ent(r,-8,8),c=ent(r,-6,6);
    return qn('Calcule le discriminant Δ du trinôme '+poly([a,b,c],'x')+'.',b*b-4*a*c,A(b*b-4*a*c),'Δ = b² − 4ac = '+par(b)+'² − 4 × '+a+' × '+par(c)+' = '+(b*b-4*a*c)+'.',['Δ = b² − 4ac avec a = '+a+', b = '+b+', c = '+c+'.']);};
  G.racines=function(r,d){var p=ent(r,-6,6),q=ent(r,-6,6),a=ent(r,1,2);if(p===q)q=p+3;
    return qs('Résous '+poly([a,-a*(p+q),a*p*q],'x')+' = 0. Donne les deux solutions séparées par « ; ».',[p,q],'Δ = '+((p-q)*(p-q)*a*a)+' > 0 : les racines sont '+p+' et '+q+' (somme '+(p+q)+', produit '+(p*q)+').',['Calcule Δ, ou cherche deux nombres de somme '+(p+q)+' et de produit '+(p*q)+'.']);};
  G.sommet=function(r,d){var a=pick(r,[1,2,-1,-2]),al=ent(r,-4,5),c=ent(r,-5,5),b=-2*a*al;
    return qn('La parabole d’équation y = '+poly([a,b,c],'x')+' a un sommet. Quelle est son abscisse ?',al,A(al),'Abscisse du sommet : −b ÷ (2a) = '+par(-b)+' ÷ '+(2*a)+' = '+al+'.',['Abscisse du sommet = −b ÷ 2a.']);};
  G.arith=function(r,d){var u0=ent(r,2,12),q=ent(r,2,7),n=ent(r,8,25);
    return qn('Une suite arithmétique a u₀ = '+u0+' et pour raison '+q+'. Calcule u'+sp(n)+'.'.replace(/u([⁰¹²³⁴⁵⁶⁷⁸⁹]+)/,'u'+n),u0+n*q,A(u0+n*q),'u'+n+' = u₀ + n × raison = '+u0+' + '+n+' × '+q+' = '+(u0+n*q)+'.',['uₙ = u₀ + n × raison.']);};
  G.sumarith=function(r,d){var u0=ent(r,1,9),q=ent(r,1,5),n=ent(r,8,20),s=n*(2*u0+(n-1)*q)/2;
    return qn('Calcule la somme des '+n+' premiers termes de la suite arithmétique de premier terme '+u0+' et de raison '+q+'.',s,A(s),'Somme = n × (premier + dernier) ÷ 2 = '+n+' × ('+u0+' + '+(u0+(n-1)*q)+') ÷ 2 = '+s+'.',['Somme = nombre de termes × (premier + dernier) ÷ 2.']);};
  G.geom=function(r,d){var u0=ent(r,1,5),q=pick(r,[2,3]),n=ent(r,3,7);
    if(d<3)return qn('Une suite géométrique a u₀ = '+u0+' et pour raison '+q+'. Calcule u'+n+'.',u0*Math.pow(q,n),A(u0*Math.pow(q,n)),'u'+n+' = u₀ × q'+sp(n)+' = '+u0+' × '+Math.pow(q,n)+' = '+(u0*Math.pow(q,n))+'.',['uₙ = u₀ × qⁿ.']);
    var s=u0*(Math.pow(q,n)-1)/(q-1);return qn('Calcule u₀ + u₁ + … + u'+(n-1)+' pour la suite géométrique de premier terme '+u0+' et de raison '+q+'.',s,A(s),'Somme = u₀ × (qⁿ − 1) ÷ (q − 1) = '+u0+' × ('+Math.pow(q,n)+' − 1) ÷ '+(q-1)+' = '+s+'.',['Somme de n termes = premier × (qⁿ − 1) ÷ (q − 1).']);};
  G.trigval=function(r,d){var T=[['cos(π/3)',0.5,'1/2'],['sin(π/6)',0.5,'1/2'],['sin(π/2)',1,'1'],['cos(0)',1,'1'],['cos(π)',-1,'−1'],['sin(π)',0,'0'],['cos(π/2)',0,'0']],t1=pick(r,T),t2=pick(r,T),k=ent(r,2,4),v=k*t1[1]+t2[1];
    return qn('Calcule '+k+' × '+t1[0]+' + '+t2[0]+' (valeurs remarquables).',v,A(v),t1[0]+' = '+t1[2]+' et '+t2[0]+' = '+t2[2]+' : '+k+' × '+par(t1[1])+' + '+par(t2[1])+' = '+nb(v)+'.',['Rappelle-toi le cercle trigonométrique : cos(π/3) = sin(π/6) = 1/2.']);};
  G.explog=function(r,d){var k=ent(r,2,20);
    if(r()<0.5)return qn('Résous e^x = '+k+'. Donne la valeur de x arrondie au centième.',Math.log(k),'ln('+k+')','x = ln('+k+') ≈ '+nb(Math.round(Math.log(k)*100)/100)+'.',['On applique le logarithme népérien aux deux côtés : x = ln('+k+').'],0.0051);
    var m=ent(r,1,3);return qn('Résous ln(x) = '+m+'. Donne la valeur de x arrondie au centième.',Math.exp(m),'exp('+m+')','x = e^'+m+' ≈ '+nb(Math.round(Math.exp(m)*100)/100)+'.',['ln(x) = m équivaut à x = eᵐ.'],0.0051);};
  G.lnprop=function(r,d){var a=ent(r,2,6),b=ent(r,2,6),c=pick(r,[2,a,b,a*b/gcd(a*b,4),1].filter(function(x){return x>0&&(a*b)%x===0;}));
    return qn('On sait que ln('+a+') + ln('+b+') − ln('+c+') = ln(N). Quelle est la valeur de N ?',a*b/c,A(a*b/c),'ln a + ln b − ln c = ln(ab ÷ c) = ln('+(a*b/c)+'), donc N = '+(a*b/c)+'.',['ln a + ln b = ln(ab) et ln a − ln b = ln(a ÷ b).']);};
  G.cplxmul=function(r,d){var a=ent(r,1,5),b=ent(r,-4,4)||2,c=ent(r,1,5),e=ent(r,-4,4)||3,re=r()<0.5;
    return qn('Soit z = ('+cx(a,b)+')('+cx(c,e)+'). Quelle est la partie '+(re?'réelle':'imaginaire')+' de z ?',re?a*c-b*e:a*e+b*c,A(re?a*c-b*e:a*e+b*c),'z = '+(a*c)+' + '+par(a*e)+'i + '+par(b*c)+'i + '+par(b*e)+'i² = '+(a*c-b*e)+' + '+par(a*e+b*c)+'i.',['Développe puis utilise i² = −1.']);};
  G.cplxmod=function(r,d){var t=pick(r,[[3,4,5],[6,8,10],[5,12,13],[8,15,17]]),sb=r()<0.5?1:-1;
    if(r()<0.5)return qn('Calcule le module de z = '+cx(t[0],sb*t[1])+'.',t[2],A(t[2]),'|z| = √('+t[0]*t[0]+' + '+t[1]*t[1]+') = '+t[2]+'.',['|a + bi| = √(a² + b²).']);
    return qn('Soit z = '+cx(t[0],sb*t[1])+'. Calcule z × z̄ (z̄ est le conjugué de z).',t[2]*t[2],A(t[2]*t[2]),'z × z̄ = a² + b² = '+(t[0]*t[0])+' + '+(t[1]*t[1])+' = '+(t[2]*t[2])+'.',['(a + bi)(a − bi) = a² + b².']);};
  G.integ=function(r,d){var a=ent(r,1,3),b=ent(r,-3,3),c=ent(r,-4,5),k=ent(r,2,4),f=poly([3*a,2*b,c],'x');
    if(d===1)return qn('Calcule ∫ de 0 à '+k+' de ('+f+') dx.',a*Math.pow(k,3)+b*k*k+c*k,A(a*Math.pow(k,3)+b*k*k+c*k),'Primitive : '+poly([a,b,c,0],'x')+' ; en '+k+' : '+(a*Math.pow(k,3)+b*k*k+c*k)+', en 0 : 0.',['Une primitive de x² est x³/3, de x est x²/2.']);
    var F=function(x){return a*x*x*x+b*x*x+c*x;};
    if(d===2)return qn('Calcule ∫ de 1 à '+(k+1)+' de ('+f+') dx.',F(k+1)-F(1),A(F(k+1)-F(1)),'F(x) = '+poly([a,b,c,0],'x')+' ; F('+(k+1)+') − F(1) = '+F(k+1)+' − '+par(F(1))+' = '+(F(k+1)-F(1))+'.',['Calcule F(b) − F(a) avec F primitive de la fonction.']);
    return qn('Calcule ∫ de −'+k+' à '+k+' de ('+f+') dx.',F(k)-F(-k),A(F(k)-F(-k)),'F(x) = '+poly([a,b,c,0],'x')+' ; F('+k+') − F(−'+k+') = '+(F(k)-F(-k))+'.',['F(b) − F(a), avec attention aux signes pour −'+k+'.']);};
  G.primitive=function(r,d){var a=ent(r,1,3),b=ent(r,-3,3),c=ent(r,-4,5),k=ent(r,1,6),f=poly([3*a,2*b,c],'x');
    if(d<3)return qx('Donne la primitive F de f(x) = '+f+' qui s’annule en 0.',poly([a,b,c,0],'x',true),'F(x) = '+poly([a,b,c,0],'x')+'.',['Primitive de xⁿ : xⁿ⁺¹ ÷ (n+1).']);
    return qx('Donne la primitive F de f(x) = '+f+' telle que F(0) = '+k+'.',poly([a,b,c,k],'x',true),'F(x) = '+poly([a,b,c,k],'x')+' (la constante vaut F(0) = '+k+').',['Primitive : xⁿ⁺¹ ÷ (n+1), puis la constante est F(0).']);};
  G.lim=function(r,d){var a=ent(r,1,6),b=ent(r,-4,5),c=ent(r,1,5),e=ent(r,-5,6);
    if(r()<0.5)return qn('Calcule la limite en +∞ de ('+poly([a,b,0],'x')+') ÷ ('+poly([c,0,e],'x').replace(' + 0','')+').',a/c,pf(a,c),'On factorise par x² : la limite vaut '+pf(a,c)+'.',['En +∞, seuls les termes de plus haut degré comptent.'],0.0006);
    return qn('Calcule la limite en 0 de sin('+a+'x) ÷ ('+c+'x).',a/c,pf(a,c),'sin(u) ÷ u → 1 quand u → 0, donc la limite vaut '+pf(a,c)+'.',['sin(u) ÷ u tend vers 1 quand u tend vers 0.'],0.0006);};
  // =========================================================== UNIVERSITÉ
  G.sumk=function(r,d){var n=ent(r,5,30);
    if(d===1)return qn('Calcule 1 + 2 + 3 + … + '+n+'.',n*(n+1)/2,A(n*(n+1)/2),'n(n + 1) ÷ 2 = '+n+' × '+(n+1)+' ÷ 2 = '+(n*(n+1)/2)+'.',['Σ k = n(n+1)/2.']);
    if(d===2)return qn('Calcule la somme des carrés 1² + 2² + … + '+n+'².',n*(n+1)*(2*n+1)/6,A(n*(n+1)*(2*n+1)/6),'n(n + 1)(2n + 1) ÷ 6 = '+(n*(n+1)*(2*n+1)/6)+'.',['Σ k² = n(n+1)(2n+1)/6.']);
    return qn('Calcule la somme des k pour k allant de 1 à '+n+' de (2k + 1).',n*n+2*n,A(n*n+2*n),'Σ (2k + 1) = 2 × '+(n*(n+1)/2)+' + '+n+' = '+(n*n+2*n)+'.',['Sépare la somme : 2Σk + Σ1.']);};
  G.comb=function(r,d){var n=ent(r,5,10+d*2),k=ent(r,2,Math.min(5,n-2));
    return qn('Calcule le nombre de combinaisons C('+n+', '+k+') (k parmi n).',C(n,k),A(C(n,k)),'C(n, k) = n! ÷ (k!(n − k)!) = '+C(n,k)+'.',['C(n,k) = n(n−1)…(n−k+1) ÷ k!.']);};
  G.modpow=function(r,d){var a=ent(r,2,9),n=ent(r,4,12),m=ent(r,5,13),v=1;for(var i=0;i<n;i++)v=(v*a)%m;
    return qn('Quel est le reste de la division de '+a+sp(n)+' par '+m+' ?',v,A(v),'On calcule les puissances modulo '+m+' : le reste vaut '+v+'.',['Réduis modulo '+m+' à chaque multiplication.']);};
  G.det2=function(r,d){var a=ent(r,-4,6),b=ent(r,-4,6),c=ent(r,-4,6),e=ent(r,-4,6);
    return qn('Calcule le déterminant de la matrice (('+a+' ; '+b+') ; ('+c+' ; '+e+')).',a*e-b*c,A(a*e-b*c),'det = '+a+' × '+par(e)+' − '+par(b)+' × '+par(c)+' = '+(a*e-b*c)+'.',['det = ad − bc.']);};
  G.det3=function(r,d){var m=[];for(var i=0;i<9;i++)m.push(ent(r,-2,4));var v=m[0]*(m[4]*m[8]-m[5]*m[7])-m[1]*(m[3]*m[8]-m[5]*m[6])+m[2]*(m[3]*m[7]-m[4]*m[6]);
    return qn('Calcule le déterminant de la matrice (('+m.slice(0,3).join(' ; ')+') ; ('+m.slice(3,6).join(' ; ')+') ; ('+m.slice(6,9).join(' ; ')+')).',v,A(v),'Développement selon la première ligne : '+v+'.',['Développe selon la première ligne : a(ei − fh) − b(di − fg) + c(dh − eg).']);};
  G.matprod=function(r,d){var a=[ent(r,-2,4),ent(r,-2,4),ent(r,-2,4),ent(r,-2,4)],b=[ent(r,-2,4),ent(r,-2,4),ent(r,-2,4),ent(r,-2,4)],i=ent(r,0,1),j=ent(r,0,1),v=a[2*i]*b[j]+a[2*i+1]*b[2+j];
    return qn('Soit A = (('+a[0]+' ; '+a[1]+') ; ('+a[2]+' ; '+a[3]+')) et B = (('+b[0]+' ; '+b[1]+') ; ('+b[2]+' ; '+b[3]+')). Quel est le coefficient de la ligne '+(i+1)+', colonne '+(j+1)+' de AB ?',v,A(v),'(AB)'+(i+1)+(j+1)+' = '+a[2*i]+' × '+par(b[j])+' + '+par(a[2*i+1])+' × '+par(b[2+j])+' = '+v+'.',['Coefficient (i, j) : ligne i de A fois colonne j de B.']);};
  G.vp2=function(r,d){var a=ent(r,-3,5),b=ent(r,1,4),dd=ent(r,-3,5);if(dd===a)dd=a+2;
    if(r()<0.5)return qs('Quelles sont les valeurs propres de la matrice (('+a+' ; '+b+') ; (0 ; '+dd+')) ? Donne-les séparées par « ; ».',[a,dd],'Matrice triangulaire : les valeurs propres sont les termes de la diagonale, '+a+' et '+dd+'.',['Pour une matrice triangulaire, les valeurs propres sont sur la diagonale.']);
    return qs('Quelles sont les valeurs propres de la matrice (('+a+' ; '+b+') ; ('+b+' ; '+a+')) ? Donne-les séparées par « ; ».',[a+b,a-b],'Le polynôme caractéristique est (a − λ)² − b² : λ = a ± b, soit '+(a+b)+' et '+(a-b)+'.',['Résous det(A − λI) = 0.']);};
  G.cine=function(r,d){var x0=ent(r,0,10),v0=ent(r,1,8),a=2*ent(r,1,4),t=ent(r,2,6),v=x0+v0*t+a*t*t/2;
    if(d<3)return qn('Un mobile part de x₀ = '+x0+' m avec v₀ = '+v0+' m/s et une accélération constante a = '+a+' m/s². Quelle est sa position (en m) à t = '+t+' s ?',v,A(v),'x(t) = x₀ + v₀t + ½at² = '+x0+' + '+v0*t+' + '+(a*t*t/2)+' = '+v+' m.',['x(t) = x₀ + v₀t + ½at².']);
    return qn('Un mobile part avec v₀ = '+v0+' m/s et a = '+a+' m/s². Quelle est sa vitesse (en m/s) à t = '+t+' s ?',v0+a*t,A(v0+a*t),'v(t) = v₀ + at = '+v0+' + '+a*t+' = '+(v0+a*t)+' m/s.',['v(t) = v₀ + at.']);};
  G.energie=function(r,d){var m=2*ent(r,1,5),v=ent(r,2,12);
    return qn('Quelle est l’énergie cinétique (en J) d’une masse de '+m+' kg qui se déplace à '+v+' m/s ?',m*v*v/2,A(m*v*v/2),'Ec = ½mv² = ½ × '+m+' × '+v+'² = '+(m*v*v/2)+' J.',['Ec = ½ × m × v².']);};
  G.coulomb=function(r,d){var k=pick(r,[2,3,4]);
    return qn('La distance entre deux charges ponctuelles est multipliée par '+k+'. Par combien est multipliée la force électrostatique ? (fraction ou décimal)',1/(k*k),'1/'+(k*k),'La force varie en 1/r² : elle est multipliée par 1/'+k+'² = 1/'+(k*k)+'.',['Loi de Coulomb : F est proportionnelle à 1/r².'],0.002);};
  G.gaz=function(r,d){var n=ent(r,1,3),T=pick(r,[250,300,350]),V=pick(r,[0.02,0.04,0.05,0.1]),P=Math.round(n*8.314*T/V);
    return qn('Un gaz parfait ('+n+' mol, T = '+T+' K) occupe '+nb(V)+' m³. Calcule sa pression (en Pa, arrondie à l’unité). R = 8,314 J/(mol·K).',P,A(P),'P = nRT ÷ V = '+n+' × 8,314 × '+T+' ÷ '+nb(V)+' ≈ '+P+' Pa.',['Loi des gaz parfaits : PV = nRT.'],1.5);};
  G.binaire=function(r,d){var N=ent(r,5,15+16*d);
    if(r()<0.5)return qn('Écris '+N+' en binaire (écris uniquement les chiffres 0 et 1).',parseInt(N.toString(2),10),N.toString(2),N+' = '+N.toString(2)+' en base 2.',['Divise successivement par 2 et lis les restes de bas en haut.']);
    var b=N.toString(2);return qn('Convertis '+b+' (en base 2) en base 10.',N,A(N),b+' (base 2) = '+N+' en base 10.',['Chaque chiffre vaut 2ᵏ : 1, 2, 4, 8… en partant de la droite.']);};
  G.serie=function(r,d){var q=pick(r,[2,3,4,5]);
    if(r()<0.5)return qn('Calcule la somme de la série Σ (1/'+q+')ⁿ pour n allant de 0 à +∞ (fraction ou décimal).',q/(q-1),pf(q,q-1),'Série géométrique de raison 1/'+q+' : somme = 1 ÷ (1 − 1/'+q+') = '+pf(q,q-1)+'.',['Σ rⁿ = 1 ÷ (1 − r) pour |r| < 1.'],0.0006);
    return qn('Calcule la somme de la série Σ (1/'+q+')ⁿ pour n allant de 1 à +∞ (fraction ou décimal).',1/(q-1),pf(1,q-1),'Somme à partir de n = 1 : r ÷ (1 − r) = '+pf(1,q-1)+'.',['Σ (n ≥ 1) rⁿ = r ÷ (1 − r).'],0.0006);};
  G.impropre=function(r,d){var p=ent(r,2,5),a=ent(r,2,6);
    if(r()<0.5)return qn('Calcule l’intégrale impropre ∫ de 1 à +∞ de 1/x^'+p+' dx (fraction ou décimal).',1/(p-1),pf(1,p-1),'∫ x^(−'+p+') dx = [x^(1−'+p+') ÷ (1−'+p+')] = '+pf(1,p-1)+'.',['Une primitive de x^(−p) est x^(1−p) ÷ (1−p).'],0.0006);
    return qn('Calcule ∫ de 0 à +∞ de e^(−'+a+'x) dx (fraction ou décimal).',1/a,pf(1,a),'[−e^(−'+a+'x) ÷ '+a+'] de 0 à +∞ = 1/'+a+'.',['Une primitive de e^(−ax) est −e^(−ax) ÷ a.'],0.0006);};
  G.boucle=function(r,d){var a=ent(r,1,5),s=ent(r,2,5),n=ent(r,4,15),b=a+s*n;
    if(d<3)return qn('Combien de fois s’exécute la boucle « pour i de '+a+' à '+b+' par pas de '+s+' » ?',n+1,A(n+1),'Valeurs de i : '+a+', '+(a+s)+', …, '+b+' soit '+(n+1)+' valeurs.',['Compte les valeurs prises par i : (fin − début) ÷ pas + 1.']);
    var k=ent(r,3,9);return qn('i vaut 1 ; tant que i < '+Math.pow(2,k)+', on fait i ← 2 × i. Combien de fois la boucle s’exécute-t-elle ?',k,A(k),'i prend les valeurs 1, 2, 4, …, 2^'+(k-1)+' avant d’atteindre '+Math.pow(2,k)+' : '+k+' tours.',['Écris les valeurs successives de i.']);};
  G.dicho=function(r,d){var k=ent(r,3,10);
    return qn('Un tableau trié contient '+(Math.pow(2,k)-1)+' éléments. Combien de comparaisons, au maximum, la recherche dichotomique effectue-t-elle ?',k,A(k),'On divise la zone de recherche par 2 à chaque étape : au plus log₂('+Math.pow(2,k)+') = '+k+' comparaisons.',['Combien de fois peut-on couper en deux un tableau de 2ᵏ − 1 éléments ?']);};
  G.atome=function(r,d){var Z=ent(r,3,20),A_=Z+ent(r,Math.ceil(Z/2),Z),q=ent(r,1,2),n=ent(r,1,4),t=pick(r,[0,1,2]);
    if(t===0)return qn('Un noyau compte Z = '+Z+' protons et A = '+A_+' nucléons. Combien de neutrons contient-il ?',A_-Z,A(A_-Z),'N = A − Z = '+A_+' − '+Z+' = '+(A_-Z)+'.',['Nombre de neutrons = A − Z.']);
    if(t===1)return qn('Un atome de numéro atomique Z = '+Z+' devient un cation de charge +'+q+'. Combien d’électrons possède cet ion ?',Z-q,A(Z-q),'Atome neutre : '+Z+' électrons ; il en perd '+q+' : '+(Z-q)+'.',['Un cation a perdu des électrons.']);
    return qn('Combien d’électrons au maximum peut contenir la couche de nombre quantique n = '+n+' ?',2*n*n,A(2*n*n),'Capacité = 2n² = 2 × '+n+'² = '+(2*n*n)+'.',['La couche n contient au plus 2n² électrons.']);};
  G.ohm=function(r,d){var R=pick(r,[10,20,50,100,220]),I=ent(r,2,9)/10*1,U;I=Math.round(I*10)/10;U=Math.round(R*I*100)/100;
    if(d<3)return qn('Un conducteur ohmique de '+R+' Ω est parcouru par un courant de '+nb(I)+' A. Quelle est la tension à ses bornes (en V) ?',U,A(U),'U = R × I = '+R+' × '+nb(I)+' = '+nb(U)+' V.',['Loi d’Ohm : U = R × I.']);
    return qn('Un conducteur de '+R+' Ω est soumis à une tension de '+nb(U)+' V. Quelle puissance dissipe-t-il (en W) ?',Math.round(U*U/R*1000)/1000,A(Math.round(U*U/R*1000)/1000),'P = U² ÷ R = '+nb(U)+'² ÷ '+R+' = '+nb(Math.round(U*U/R*1000)/1000)+' W.',['P = U × I ou P = U² ÷ R.'],0.001);};
  G.resser=function(r,d){var a=ent(r,2,9)*10,b=ent(r,2,9)*10,c=ent(r,2,9)*10;
    return qn('Trois résistances de '+a+' Ω, '+b+' Ω et '+c+' Ω sont montées en série. Quelle est la résistance équivalente (en Ω) ?',a+b+c,A(a+b+c),'En série, les résistances s’additionnent : '+a+' + '+b+' + '+c+' = '+(a+b+c)+' Ω.',['Résistances en série : Réq = R₁ + R₂ + R₃.']);};
  G.respar=function(r,d){var t=pick(r,[[6,3,2],[12,4,3],[20,5,4],[30,15,10],[6,6,3],[10,10,5],[12,6,4],[15,10,6]]);
    return qn('Deux résistances de '+t[0]+' Ω et '+t[1]+' Ω sont montées en parallèle. Quelle est la résistance équivalente (en Ω) ?',t[2],A(t[2]),'1/Réq = 1/'+t[0]+' + 1/'+t[1]+' = '+pf((t[0]+t[1]),t[0]*t[1])+', donc Réq = '+t[2]+' Ω.',['En parallèle : 1/Réq = 1/R₁ + 1/R₂ (ou produit ÷ somme).']);};
  G.lentille=function(r,d){var t=pick(r,[[10,15,30],[10,20,20],[12,18,36],[12,24,24],[15,30,30],[20,30,60],[20,40,40],[15,20,60]]);
    return qn('Un objet est placé à '+t[1]+' cm d’une lentille convergente de distance focale '+t[0]+' cm. À quelle distance de la lentille se forme l’image (en cm) ? (1/f = 1/p + 1/p′)',t[2],A(t[2]),'1/p′ = 1/'+t[0]+' − 1/'+t[1]+' = '+pf(t[1]-t[0],t[0]*t[1])+', donc p′ = '+t[2]+' cm.',['1/p′ = 1/f − 1/p.']);};
  G.devl=function(r,d){var n=ent(r,4,8),T=[['x³ dans le développement limité de eˣ en 0',1/6,'1/6'],['x² dans le développement limité de cos(x) en 0',-0.5,'-1/2'],['x³ dans le développement limité de ln(1 + x) en 0',1/3,'1/3'],['x³ dans le développement limité de sin(x) en 0',-1/6,'-1/6'],['x² dans le développement limité de e^(2x) en 0',2,'2'],['x² dans le développement de (1 + x)^'+n+' en 0',C(n,2),String(C(n,2))]],t=pick(r,T);
    return qn('Donne le coefficient de '+t[0]+' (fraction ou décimal précis).',t[1],t[2],'Coefficient = '+(t[2].indexOf('/')>=0?t[2]:t[2])+' (formule de Taylor : f⁽ᵏ⁾(0) ÷ k!).',['Coefficient de xᵏ = f⁽ᵏ⁾(0) ÷ k!.'],0.0006);};
  G.edo=function(r,d){var a=ent(r,2,6),y0=2*ent(r,1,5),w=ent(r,1,4)*2,t=pick(r,[0,1,2]);
    if(t===0)return qn('y est solution de y′ = −'+a+'y avec y(0) = '+y0+'. Que vaut y′(0) ?',-a*y0,A(-a*y0),'y′(0) = −'+a+' × y(0) = −'+a+' × '+y0+' = '+(-a*y0)+'.',['Remplace y(0) dans l’équation y′ = −ay.']);
    if(t===1)return qn('Quelle est la période de la solution de y″ + '+(w*w)+'y = 0 ? Réponds en fonction de π (ex. 0,5π).',2*Math.PI/w,A(2/w)+'*pi','Pulsation ω = '+w+' ; période T = 2π ÷ ω = '+nb(2/w)+'π.',['Pour y″ + ω²y = 0, la période est 2π ÷ ω.'],0.0005*Math.max(1,2*Math.PI/w));
    return qn('y(t) = '+y0+'·e^(−'+a+'t). Que vaut y(ln(2) ÷ '+a+') ?',y0/2,A(y0/2),'e^(−'+a+' × ln2/'+a+') = e^(−ln 2) = 1/2, donc y = '+y0+' ÷ 2 = '+(y0/2)+'.',['e^(−ln 2) = 1/2.']);};
  G.intdouble=function(r,d){var a=2*ent(r,1,3),b=2*ent(r,1,3);
    if(r()<0.5)return qn('Calcule ∬ x·y dx dy sur le rectangle [0 ; '+a+'] × [0 ; '+b+'].',a*a*b*b/4,A(a*a*b*b/4),'∫x dx × ∫y dy = '+(a*a/2)+' × '+(b*b/2)+' = '+(a*a*b*b/4)+'.',['L’intégrale double se sépare en un produit d’intégrales simples.']);
    return qn('Calcule ∬ (x + y) dx dy sur le rectangle [0 ; '+a+'] × [0 ; '+b+'].',a*b*(a+b)/2,A(a*b*(a+b)/2),'∫∫ x + ∫∫ y = '+(a*a*b/2)+' + '+(a*b*b/2)+' = '+(a*b*(a+b)/2)+'.',['Sépare en deux intégrales doubles.']);};
  G.newton=function(r,d){var k=pick(r,[2,3,4,5]),a=pick(r,[2,3,5,7]),v=(k*k+a)/(2*k);
    return qn('Méthode de Newton pour f(x) = x² − '+a+' avec x₀ = '+k+' : calcule x₁ (fraction ou décimal précis).',v,pf(k*k+a,2*k),'x₁ = x₀ − f(x₀)/f′(x₀) = '+k+' − '+(k*k-a)+'/'+(2*k)+' = '+pf(k*k+a,2*k)+'.',['x₁ = x₀ − f(x₀) ÷ f′(x₀), avec f′(x) = 2x.'],0.0006);};
  G.trapeze=function(r,d){var b=2*ent(r,1,3);
    return qn('Estime ∫ de 0 à '+b+' de x² dx par la méthode des trapèzes avec 2 sous-intervalles.',3*b*b*b/8,A(3*b*b*b/8),'h = '+(b/2)+' ; T = h × [f(0)/2 + f('+(b/2)+') + f('+b+')/2] = '+(3*b*b*b/8)+'.',['T = h × (f(a)/2 + f(milieu) + f(b)/2).']);};
  G.inertie=function(r,d){var m=pick(r,[3,6,12]),L=2*ent(r,1,3);
    if(r()<0.5){var M2=2*ent(r,1,5),R=ent(r,1,4);return qn('Quel est le moment d’inertie (en kg·m²) d’un disque plein de masse '+M2+' kg et de rayon '+R+' m par rapport à son axe ?',M2*R*R/2,A(M2*R*R/2),'I = ½ m R² = ½ × '+M2+' × '+R+'² = '+(M2*R*R/2)+' kg·m².',['Disque plein : I = ½ m R².']);}
    return qn('Quel est le moment d’inertie (en kg·m²) d’une tige homogène de masse '+m+' kg et de longueur '+L+' m par rapport à un axe perpendiculaire passant par son centre ?',m*L*L/12,A(m*L*L/12),'I = m L² ÷ 12 = '+m+' × '+L+'² ÷ 12 = '+(m*L*L/12)+' kg·m².',['Tige : I = m L² ÷ 12.']);};
  G.lorentz=function(r,d){var q=ent(r,1,5),v=2*ent(r,1,5),B=ent(r,1,4);
    if(r()<0.5)return qn('Une charge de '+q+' C se déplace à '+v+' m/s perpendiculairement à un champ magnétique de '+B+' T. Quelle est la force de Lorentz (en N) ?',q*v*B,A(q*v*B),'F = qvB = '+q+' × '+v+' × '+B+' = '+(q*v*B)+' N.',['F = q × v × B × sin θ, avec sin 90° = 1.']);
    return qn('Une charge de '+q+' C se déplace à '+v+' m/s dans un champ de '+B+' T, la vitesse faisant un angle de 30° avec le champ. Quelle est la force (en N) ?',q*v*B/2,A(q*v*B/2),'F = qvB sin 30° = '+q+' × '+v+' × '+B+' × 0,5 = '+(q*v*B/2)+' N.',['sin 30° = 0,5.']);};
  G.ordre=function(r,d){var n=pick(r,[6,8,10,12,15,18,20]),k=ent(r,2,n-1);
    return qn('Dans le groupe (ℤ/'+n+'ℤ, +), quel est l’ordre de l’élément '+k+' ?',n/gcd(n,k),A(n/gcd(n,k)),'L’ordre de k est n ÷ PGCD(n, k) = '+n+' ÷ '+gcd(n,k)+' = '+(n/gcd(n,k))+'.',['Ordre de k dans ℤ/nℤ = n ÷ PGCD(n, k).']);};
  // =========================================================== PROGRAMMES PAR CLASSE (chapitres de programme_officiel.py)
  var PROG={
    '6ème':[['Arithmétiques',['reste','quotient','pgcd','multiples']],['Nombres décimaux',['decadd','decmul']],['Les angles',['angtri','angsup']],['Fraction',['fracde','fracadd']],['Triangles',['perimtri','angtri']],['Organisation des calculs',['prio']],['Cercle et parallélogramme',['cercle','aire']],['Entiers relatifs',['relsum','relprod']],['Symétrie centrale et axiale',['axes']],['Initiation aux calculs littéraux',['evallit']],['Proportionnalité',['prop']],['Cube – Pavé droit – Cylindre',['volpave','volcyl']],['Pourcentage et échelle',['pct','echelle']]],
    '5ème':[['Nombres décimaux relatifs',['relsum','relprod']],['Puissance',['pow']],['Arithmétique',['pgcd','ppcm','reste']],['Distance entre deux points',['distdroite']],['Angles',['angtri','angsup']],['Fraction',['fracadd','fracmul']],['Calcul littéral',['evallit','reduire']],['Notion d’équation',['eq1']],['Symétrie centrale et orthogonale',['axes']],['Médiatrice d’un segment',['mediat']],['Repérage sur un quadrillage',['milieu']],['Proportionnalité',['prop']],['Pourcentage et échelle',['pct','echelle']],['Polygone',['diag','somangles']],['Prisme droit',['volprisme','volpave']],['Pyramide',['volpyr']]],
    '4ème':[['PGDC et PPCM',['pgcd','ppcm']],['Nombres rationnels',['fracadd','fracmul','fracdiv']],['Distance d’un point à une droite',['pytha']],['Secteurs angulaires',['arc']],['Symétrie centrale et orthogonale',['axes']],['Les triangles',['angtri','perimtri','pytha']],['Cercle',['cercle','angcentral']],['Outil vectoriel',['vecsum']],['Puissance',['pow','pow10']],['Calcul sur les expressions algébriques',['reduire','dev']],['Équation, intervalle et inéquation',['eq1','ineq']],['Proportionnalité',['prop','pct']],['Statistique',['moy','med']],['Repérage',['milieu','distrep']],['Sphère et boule',['volsphere']],['Polygone régulier',['angreg']],['Pyramide et cône de révolution',['volpyr','volcone']]],
    '3ème':[['Renforcement de capacité',['prio','fracadd','pct']],['Racine carrée et valeur absolue',['rac','racmul','absval']],['Triangle rectangle',['pytha','trigo']],['Monôme et polynôme',['dev','reduire']],['Thalès',['thales']],['Équation et inéquation',['eq1','ineq','prodnul']],['Vecteur et homothétie',['vecsum','homot']],['Repère',['milieu','distrep']],['Équation d’une droite',['droite']],['Application affine',['affine']],['Système dans ℝ²',['sysx']],['Statistique',['moy','med']],['Angles et rotation',['angcentral','angreg']],['Symétrie centrale et axiale',['axes']],['Pyramide et cône',['volpyr','volcone']],['Sujets types',['prio','pytha','thales','eq1','pct']]],
    '2nde':[['Vecteurs et repérage',['vecsum','vecnorm','milieu','distrep','colin']],['Valeur absolue et intervalles',['absset','interv','absval']],['Fonctions',['fimage','affine']],['Équations et inéquations',['eq1','ineq','prodnul']],['Pourcentages et évolutions',['evol','pct']],['Statistiques',['moy','med']],['Probabilités',['proba']],['Géométrie plane',['pytha','thales','trigo']]],
    '1ère':[['Dérivation fonctionnelle',['deriv','derivval','tangente']],['Polynômes du second degré',['delta','racines','sommet']],['Suites',['arith','geom','sumarith']],['Probabilités conditionnelles',['probacond','proba']],['Trigonométrie',['trigo','trigval']],['Produit scalaire',['prodscal2','vecnorm']]],
    'Terminale':[['Nombres complexes',['cplxmul','cplxmod']],['Calcul intégral',['integ','primitive']],['Exponentielle et logarithme',['explog','lnprop']],['Suites et limites',['geom','lim']],['Loi binomiale',['binom']],['Dérivation',['deriv','derivval']]],
    '1ère année':[['Algèbre 1',['sumk','comb','modpow']],['Algèbre linéaire 1',['det2','det3','matprod']],['Mécanique du point matériel',['cine','energie']],['Analyse 1',['lim','derivval','devl']],['Électrostatique',['coulomb']],['Thermodynamique chimique',['gaz']],['Informatique de base 1',['binaire']],['Analyse 2',['integ','serie','impropre']],['Algorithmique',['boucle','dicho']],['Atomistique',['atome']],['Algèbre 2',['ordre','pgcd','modpow']],['Électricité',['ohm','resser','respar']],['Algèbre linéaire 2',['vp2','det2']],['Optique géométrique',['lentille']],['Informatique de base 2',['binaire','boucle']]],
    '2ème année':[['Topologie 1',['distdroite','absset']],['Analyse 3',['integ','intdouble']],['Analyse 4',['serie','impropre','devl']],['Analyse 5',['edo']],['Probabilités 1',['esperance','binom','poisson']],['Analyse numérique 1',['newton','trapeze']],['Mécanique du solide',['inertie']],['Algèbre 3',['ordre','vp2','det3']],['Statistique',['moy','ecartype']],['Géométrie',['prodscal3']],['Électromagnétisme',['lorentz']]]
  };
  var CLASSES={college:['6ème','5ème','4ème','3ème'],lycee:['2nde','1ère','Terminale'],univ:['1ère année','2ème année']};
  var DEFAUT={college:'4ème',lycee:'1ère',univ:'1ère année'};
  function classeNorm(t){
    t=String(t||'').toLowerCase().replace(/[éèêë]/g,'e').replace(/\s+/g,' ').trim();if(!t)return '';
    if(/annee/.test(t)){var m=/^([12])/.exec(t);return m?(m[1]==='1'?'1ère année':'2ème année'):'';}
    if(/^term/.test(t))return 'Terminale';if(/^2nd/.test(t))return '2nde';
    if(/^1(e|er|ere|re)?$/.test(t))return '1ère';
    var m2=/^([3-6])\s*(e|eme|ème|ieme)?$/.exec(t);return m2?m2[1]+'ème':'';}
  function niveauDe(cl){for(var n in CLASSES)if(CLASSES[n].indexOf(cl)>=0)return n;return 'college';}
  function classeDefaut(niv){return DEFAUT[niv]||'4ème';}
  function chapitres(cl){return (PROG[cl]||PROG[classeDefaut('college')]).map(function(c){return c[0];});}
  function chapDe(cl,nom){var p=PROG[cl]||PROG['4ème'];for(var i=0;i<p.length;i++)if(p[i][0]===nom)return p[i];return p[0];}
  function valide(q){
    try{if(!q||!q.c||!q.rep||!q.ind||!q.ind.length||!q.expl)return false;
      var tx=q.c+' '+q.expl+' '+q.sol;if(/undefined|NaN|Infinity/.test(tx))return false;
      if(q.rep.type==='num'&&!isFinite(q.rep.val))return false;
      return true;}catch(e){return false;}}
  // une question d'un chapitre (plusieurs essais si le tirage est dégénéré)
  function question(cl,chap,d,seed){
    var ch=chapDe(cl,chap);
    for(var tr=0;tr<14;tr++){var r=rng(hash(seed+'|'+tr)),g=G[pick(r,ch[1])],q=g(r,d);
      if(valide(q)){q.ch=ch[0];return q;}}
    var r2=rng(hash(seed+'|sec')),q2=G.prio(r2,1);q2.ch=ch[0];return q2;}
  // =========================================================== HISTOIRES (problèmes de la semaine et début des grands défis)
  var ST={college:[],lycee:[],univ:[]};
  function et(t,c,rep,sol,ind,expl){return {t:t,c:c,rep:rep,sol:sol,ind:ind,expl:expl||''};}
  function nm(v,tol){var o={type:'num',val:v};if(tol)o.tol=tol;return o;}
  ST.college.push({id:'marche',t:'Le marché de Moroni',jours:5,cls:['3ème'],f:function(r){
    var m=ent(r,12,40)*10,a=ent(r,15,45)*10,p=ent(r,2,4),q=ent(r,3,5),s=ent(r,1,3),T1=p*m+s*a,T2=m+q*a,K=p*q-s,R=K*a,u=ent(r,2,4),v=ent(r,2,4);
    return {ctx:'Au marché, '+p+' mangues et '+s+' ananas coûtent '+T1+' KMF. 1 mangue et '+q+' ananas coûtent '+T2+' KMF. Quel est le prix d’une mangue et celui d’un ananas ?',
      etapes:[et('Exprimer m','Dans la 2e situation (m + '+q+'a = '+T2+'), écris m en fonction de a. Écris une équation de la forme m = …',{type:'eq',val:'m='+T2+'-'+q+'a'},'m='+T2+'-'+q+'a',['Passe '+q+'a de l’autre côté de l’égalité.'],'m + '+q+'a = '+T2+' donne m = '+T2+' − '+q+'a.'),
        et('Remplacer','Remplace m dans '+p+'m + '+s+'a = '+T1+' puis réduis pour obtenir une équation de la forme '+K+'a = …',{type:'eq',val:K+'a='+R},K+'a='+R,['Écris '+p+'('+T2+' − '+q+'a) + '+s+'a = '+T1+' puis développe.',(p*T2)+' − '+(p*q)+'a + '+s+'a = '+T1+'.'],p+'('+T2+' − '+q+'a) + '+s+'a = '+T1+' donne '+K+'a = '+R+'.'),
        et('Prix de l’ananas','Quel est le prix d’un ananas (en KMF) ?',nm(a),A(a),['Divise '+R+' par '+K+'.'],'a = '+R+' ÷ '+K+' = '+a+' KMF.'),
        et('Prix de la mangue','Quel est le prix d’une mangue (en KMF) ?',nm(m),A(m),['Utilise m = '+T2+' − '+q+'a.'],'m = '+T2+' − '+q+' × '+a+' = '+m+' KMF.'),
        et('Vérification','Combien coûtent '+u+' mangues et '+v+' ananas (en KMF) ?',nm(u*m+v*a),(u*m+v*a)+'',[u+' × '+m+' + '+v+' × '+a+'.'],u+' × '+m+' + '+v+' × '+a+' = '+(u*m+v*a)+' KMF.')]};}});
  ST.college.push({id:'reservoir',t:'Remplir le réservoir',jours:4,f:function(r){
    var R=pick(r,[1,2,3]),h=ent(r,2,4),db=pick(r,[20,25,30,40,50]),V=Math.PI*R*R*h,L=V*1000,mn=L/db;
    return {ctx:'Un réservoir cylindrique a un rayon de '+R+' m et une hauteur de '+h+' m. On le remplit avec un robinet qui débite '+db+' litres par minute. (1 m³ = 1000 L)',
      etapes:[et('Volume en m³','Calcule le volume V = π × r² × h en m³ (tu peux utiliser π).',nm(V,rel(V,0.003)),(R*R*h)+'pi',['r² = '+(R*R)+'.','V = π × '+(R*R)+' × '+h+'.'],'V = π × '+R+'² × '+h+' = '+(R*R*h)+'π ≈ '+nb(Math.round(V*100)/100)+' m³.'),
        et('Volume en litres','Convertis ce volume en litres.',nm(L,rel(L,0.003)),(R*R*h*1000)+'pi',['Multiplie le volume en m³ par 1000.'],'1 m³ = 1000 L donc V ≈ '+nb(Math.round(L))+' L.'),
        et('Temps en minutes','En combien de minutes le réservoir est-il plein ?',nm(mn,rel(mn,0.003)),(R*R*h*1000/db)+'pi',['Temps = volume ÷ débit.'],'Temps = '+nb(Math.round(L))+' ÷ '+db+' ≈ '+nb(Math.round(mn*10)/10)+' min.'),
        et('Temps en heures','Convertis en heures (valeur décimale).',nm(mn/60,rel(mn/60,0.004)),(R*R*h*1000/db/60)+'pi',['Divise les minutes par 60.'],nb(Math.round(mn*10)/10)+' ÷ 60 ≈ '+nb(Math.round(mn/60*100)/100)+' h.')]};}});
  ST.college.push({id:'jardin',t:'Le jardin de ma famille',jours:5,f:function(r){
    var L=ent(r,9,20),l=ent(r,5,L-2),px=pick(r,[300,400,500,600]),cov=pick(r,[12,15,20,25]),sac=pick(r,[1500,2000,2500]),P=2*(L+l),S=L*l,ns=Math.ceil(S/cov);
    return {ctx:'Ton jardin est un rectangle de '+L+' m sur '+l+' m. Tu veux l’entourer d’une clôture à '+px+' KMF le mètre, puis répandre de l’engrais : un sac couvre '+cov+' m² et coûte '+sac+' KMF.',
      etapes:[et('Périmètre','Quelle est la longueur de clôture nécessaire (en m) ?',nm(P),A(P),['Périmètre du rectangle = 2 × (longueur + largeur).'],'P = 2 × ('+L+' + '+l+') = '+P+' m.'),
        et('Coût de la clôture','Quel est le coût de la clôture (en KMF) ?',nm(P*px),A(P*px),['Longueur × prix du mètre.'],P+' × '+px+' = '+(P*px)+' KMF.'),
        et('Aire du jardin','Quelle est l’aire du jardin (en m²) ?',nm(S),A(S),['Aire = longueur × largeur.'],L+' × '+l+' = '+S+' m².'),
        et('Nombre de sacs','Combien de sacs d’engrais faut-il acheter au minimum ?',nm(ns),A(ns),['Divise l’aire par '+cov+' et arrondis au nombre entier supérieur.'],S+' ÷ '+cov+' ≈ '+nb(Math.round(S/cov*100)/100)+', donc '+ns+' sacs.'),
        et('Budget total','Quel est le coût total (clôture + engrais) en KMF ?',nm(P*px+ns*sac),A(P*px+ns*sac),['Additionne le coût de la clôture et celui des sacs.'],(P*px)+' + '+ns+' × '+sac+' = '+(P*px+ns*sac)+' KMF.')]};}});
  ST.college.push({id:'voyage',t:'Voyage en taxi-brousse',jours:5,f:function(r){
    var d=pick(r,[100,150,200,250]),v=pick(r,[40,50,80,100]),c=pick(r,[6,8]),px=pick(r,[700,800,900,1000]),L=d*c/100,t=d/v;
    return {ctx:'Tu fais un trajet de '+d+' km à la vitesse moyenne de '+v+' km/h. Le véhicule consomme '+c+' litres aux 100 km et le carburant coûte '+px+' KMF le litre.',
      etapes:[et('Durée en heures','Combien de temps dure le trajet (en heures, valeur décimale) ?',nm(t,0.005),A(t),['Temps = distance ÷ vitesse.'],d+' ÷ '+v+' = '+nb(t)+' h.'),
        et('Durée en minutes','Convertis cette durée en minutes.',nm(t*60,0.05),A(t*60),['Multiplie les heures par 60.'],nb(t)+' × 60 = '+nb(t*60)+' min.'),
        et('Carburant','Combien de litres de carburant sont consommés ?',nm(L),A(L),['Consommation aux 100 km × '+d+' ÷ 100.'],c+' × '+d+' ÷ 100 = '+nb(L)+' L.'),
        et('Coût du carburant','Quel est le coût du carburant (en KMF) ?',nm(L*px),A(L*px),['Litres × prix du litre.'],nb(L)+' × '+px+' = '+nb(L*px)+' KMF.'),
        et('Coût par km','Quel est le coût du carburant par kilomètre (en KMF) ?',nm(L*px/d,0.01),A(L*px/d),['Coût total ÷ distance.'],nb(L*px)+' ÷ '+d+' = '+nb(Math.round(L*px/d*100)/100)+' KMF/km.')]};}});
  ST.college.push({id:'boutique',t:'La boutique de quartier',jours:4,f:function(r){
    var P=200*ent(r,3,15),p=pick(r,[10,20,25]),t=pick(r,[10,20]),n=ent(r,2,5),a=P*(1-p/100),ttc=a*(1+t/100),tot=ttc*n,B=Math.ceil(tot/1000)*1000+(r()<0.5?0:1000);
    return {ctx:'Dans une boutique, un article coûte '+P+' KMF hors taxe. Il est en promotion à −'+p+' %, puis une taxe de '+t+' % s’ajoute au prix remisé. Tu en achètes '+n+' et tu paies avec un billet de '+B+' KMF.',
      etapes:[et('Prix remisé','Quel est le prix d’un article après la remise (en KMF) ?',nm(a),A(a),['Multiplie par 1 − '+p+'/100.'],P+' × '+nb(1-p/100)+' = '+nb(a)+' KMF.'),
        et('Prix avec taxe','Quel est le prix d’un article avec la taxe (en KMF) ?',nm(ttc),A(ttc),['Multiplie le prix remisé par 1 + '+t+'/100.'],nb(a)+' × '+nb(1+t/100)+' = '+nb(ttc)+' KMF.'),
        et('Total des achats','Combien paies-tu pour '+n+' articles (en KMF) ?',nm(tot),A(tot),['Prix avec taxe × '+n+'.'],nb(ttc)+' × '+n+' = '+nb(tot)+' KMF.'),
        et('Monnaie rendue','Quelle monnaie te rend-on (en KMF) ?',nm(B-tot),A(B-tot),['Billet − total payé.'],B+' − '+nb(tot)+' = '+nb(B-tot)+' KMF.')]};}});
  ST.college.push({id:'eau',t:'Eau pour mon quartier',jours:30,g:true,f:function(r){
    var F=5*ent(r,6,12),pp=ent(r,4,6),l=pick(r,[35,40,45,50]),b=F*pp*l,m3=b*30/1000,pom=pick(r,[400,500,600,800]),cit=Math.ceil(m3/10);
    return {ctx:'Ton quartier compte '+F+' familles de '+pp+' personnes. Chaque personne utilise '+l+' litres d’eau par jour. Tu dois concevoir un plan pour 30 jours et le défendre dans un rapport.',
      etapes:[et('Besoin par jour','Combien de litres le quartier consomme-t-il en 1 jour ?',nm(b),F+'*'+pp+'*'+l,['Nombre de personnes × '+l+' L.'],F+' × '+pp+' × '+l+' = '+b+' L.'),
        et('Besoin sur 30 jours','Combien de m³ faut-il pour 30 jours ?',nm(m3),A(m3),['Convertis les litres en m³ à la fin (1 m³ = 1000 L).'],b+' × 30 ÷ 1000 = '+nb(m3)+' m³.'),
        et('Citernes','Une citerne contient 10 m³. De combien de citernes a-t-on besoin au minimum pour 30 jours ?',nm(cit),A(cit),['Divise '+nb(m3)+' par 10 et arrondis au supérieur.'],nb(m3)+' ÷ 10 = '+nb(m3/10)+', donc '+cit+' citernes.'),
        et('Une pompe','Une pompe fournit '+pom+' L par heure. Combien d’heures par jour doit-elle fonctionner pour couvrir le besoin quotidien ?',nm(b/pom,0.01),A(b/pom),['Heures = litres par jour ÷ débit.'],b+' ÷ '+pom+' = '+nb(Math.round(b/pom*100)/100)+' h.')]};}});
  ST.lycee.push({id:'cloture',t:'La clôture optimale',jours:5,cls:['1ère','Terminale'],f:function(r){
    var L=pick(r,[40,60,80,100]),x=L/4,Amax=L*L/8;
    return {ctx:'Un éleveur a '+L+' m de grillage pour clôturer un enclos rectangulaire adossé à un mur : seuls 3 côtés sont à grillager. On note x la largeur (les 2 côtés perpendiculaires au mur). Comment maximiser l’aire ?',
      etapes:[et('Écrire l’aire','Écris l’aire A(x) en fonction de x (la longueur parallèle au mur vaut '+L+' − 2x).',{type:'expr',val:'x*('+L+'-2x)'},'x*('+L+'-2x)',['Aire = largeur × longueur.'],'A(x) = x × ('+L+' − 2x).'),
        et('Dériver','Calcule A′(x) (forme réduite).',{type:'expr',val:'-4x+'+L},'-4x+'+L,['Développe d’abord : A(x) = −2x² + '+L+'x.'],'A(x) = −2x² + '+L+'x donc A′(x) = −4x + '+L+'.'),
        et('Annuler la dérivée','Pour quelle valeur de x a-t-on A′(x) = 0 ?',nm(x),A(x),['Résous −4x + '+L+' = 0.'],'x = '+L+' ÷ 4 = '+x+'.'),
        et('Aire maximale','Quelle est l’aire maximale (en m²) ?',nm(Amax),x+'*('+L+'-'+(2*x)+')',['Calcule A('+x+').'],'A('+x+') = '+x+' × '+(L-2*x)+' = '+Amax+' m².')]};}});
  ST.lycee.push({id:'population',t:'Croissance d’une population',jours:6,cls:['1ère','Terminale'],f:function(r){
    var P0=1000*ent(r,5,20),t=pick(r,[2,3,4,5]),q=1+t/100,n=0,u=1;while(u<=2){u*=q;n++;}
    return {ctx:'Un village compte '+P0+' habitants. Sa population augmente de '+t+' % par an. On note u(n) la population après n années.',
      etapes:[et('Formule de u(n)','Écris u(n) en fonction de n (suite géométrique de raison '+nb(q)+'). Utilise ^ pour la puissance.',{type:'expr',val:P0+'*'+A(q)+'^n'},P0+'*'+A(q)+'^n',['Augmenter de '+t+' % revient à multiplier par '+nb(q)+'.'],'u(n) = '+P0+' × '+nb(q)+'ⁿ.'),
        et('Après 5 ans','Calcule u(5) (arrondi à l’unité près, ou plus précis).',nm(P0*Math.pow(q,5),1),P0+'*'+A(q)+'^5',['Remplace n par 5 dans ta formule.'],'u(5) = '+P0+' × '+nb(q)+'⁵ ≈ '+Math.round(P0*Math.pow(q,5))+'.'),
        et('Après 10 ans','Calcule u(10) (arrondi à l’unité près).',nm(P0*Math.pow(q,10),1),P0+'*'+A(q)+'^10',['Remplace n par 10.'],'u(10) ≈ '+Math.round(P0*Math.pow(q,10))+'.'),
        et('Doublement','Au bout de combien d’années entières la population aura-t-elle dépassé '+(2*P0)+' habitants ?',nm(n),A(n),['Résous '+nb(q)+'ⁿ > 2 avec le logarithme : n > ln 2 ÷ ln '+nb(q)+'.','ln 2 ÷ ln '+nb(q)+' ≈ '+nb(Math.round(Math.LN2/Math.log(q)*100)/100)+' : prends l’entier suivant.'],'n > ln 2 ÷ ln '+nb(q)+' ≈ '+nb(Math.round(Math.LN2/Math.log(q)*100)/100)+', donc n = '+n+'.')]};}});
  ST.lycee.push({id:'ballon',t:'Le tir du ballon',jours:5,f:function(r){
    var p=ent(r,1,3),q=ent(r,p+1,p+5),v=5*(q-p),h0=5*p*q,h2=-20+2*v+h0,ts=v/10,hm=v*v/20+h0;
    return {ctx:'Un ballon est lancé verticalement. Sa hauteur (en m) à l’instant t (en s) est h(t) = −5t² + '+v+'t + '+h0+'.',
      etapes:[et('Hauteur à 2 s','Quelle est la hauteur du ballon à t = 2 s ?',nm(h2),A(h2),['Remplace t par 2.'],'h(2) = −5 × 4 + '+v+' × 2 + '+h0+' = '+h2+' m.'),
        et('Instant du sommet','À quel instant le ballon atteint-il sa hauteur maximale (en s) ?',nm(ts,0.001),A(ts),['La parabole a son sommet en t = −b ÷ 2a.'],'t = −'+v+' ÷ (2 × (−5)) = '+nb(ts)+' s.'),
        et('Hauteur maximale','Quelle est la hauteur maximale (en m) ?',nm(hm,0.01),A(hm),['Calcule h au sommet.'],'h('+nb(ts)+') = '+nb(hm)+' m.'),
        et('Retour au sol','À quel instant t > 0 le ballon touche-t-il le sol (en s) ?',nm(q),A(q),['Résous h(t) = 0 : cherche les racines.','Δ = '+(v*v+20*h0)+', les racines sont '+(-p)+' et '+q+'.'],'Les racines sont −'+p+' et '+q+' : seul t = '+q+' est positif.')]};}});
  ST.lycee.push({id:'pluie10',t:'Prévoir la pluie du mois',jours:30,g:true,f:function(r){
    var c=ent(r,3,5),Apk=ent(r,16,26),v=[],i;for(i=0;i<10;i++){var b=Apk-4*Math.abs(i-c)+ent(r,-2,2);v.push(Math.max(0,b));}v[c]=Apk+3;v[0]=0;v[9]=Math.min(v[9],2);
    var S=v.reduce(function(a,b){return a+b;},0),trap=0;for(i=0;i<9;i++)trap+=(v[i]+v[i+1])/2;var k=ent(r,1,3),sm=k*20.25,pic=v[c];
    return {ctx:'Relevé de pluie (mm) sur 10 jours consécutifs, du jour 0 au jour 9 : '+v.join(' ; ')+'. Tu veux estimer la pluie totale et construire un modèle simple.',
      etapes:[et('Moyenne','Quelle est la pluie moyenne par jour (mm) sur ces 10 jours ?',nm(S/10,0.005),S+'/10',['Additionne les 10 valeurs puis divise par 10.'],'Somme = '+S+' ; moyenne = '+nb(S/10)+' mm.'),
        et('Le jour du pic','Quel jour (numéro de 0 à 9) a-t-il plu le plus ?',nm(c),A(c),['Cherche la valeur maximale : '+pic+' mm.'],'Le maximum ('+pic+' mm) est atteint le jour '+c+'.'),
        et('Méthode des trapèzes','Estime l’aire sous la courbe entre le jour 0 et le jour 9 avec la méthode des trapèzes (somme des (a+b)/2).',nm(trap,0.01),A(trap),['Additionne (v₀+v₁)/2, (v₁+v₂)/2, etc.'],'Somme des trapèzes = '+nb(trap)+'.'),
        et('Modèle parabole','Une parabole passant par (0 ; 0) et (9 ; 0) s’écrit f(t) = −'+k+'·t(t − 9). Calcule f(4,5), le sommet.',nm(sm,0.01),'-'+k+'*4.5*(4.5-9)',['t(t − 9) = 4,5 × (−4,5).'],'f(4,5) = −'+k+' × 4,5 × (−4,5) = '+nb(sm)+'.'),
        et('Écart avec la mesure','Quel est l’écart (en mm) entre la pluie maximale mesurée et le sommet du modèle ? (valeur positive)',nm(Math.abs(pic-sm),0.01),A(Math.abs(pic-sm)),['Calcule |maximum mesuré − sommet du modèle|.'],'|'+pic+' − '+nb(sm)+'| = '+nb(Math.abs(pic-sm))+'.')]};}});
  ST.univ.push({id:'pluie',t:'Pluie cumulée par intégration',jours:6,f:function(r){
    var T=pick(r,[6,9,12]),tot=T*T*T/18,moy=T*T/18,pic=T/2,mx=T*T/12;
    return {ctx:'Pendant une averse de '+T+' heures, l’intensité de pluie (en mm/h) est r(t) = t('+T+' − t)/3. La pluie totale est l’intégrale de r sur [0 ; '+T+'].',
      etapes:[et('Primitive','Écris la primitive F(t) de r qui vaut 0 en t = 0.',{type:'expr',val:A(T/6)+'*t^2-t^3/9'},A(T/6)+'*t^2-t^3/9',['r(t) = '+nb(T/3)+'t − t²/3.','Primitive de '+nb(T/3)+'t : '+nb(T/6)+'t² ; de t²/3 : t³/9.'],'F(t) = '+nb(T/6)+'t² − t³/9.'),
        et('Pluie totale','Calcule la hauteur d’eau tombée (en mm) : F('+T+') − F(0).',nm(tot,0.01),A(tot),['Calcule F('+T+').'],'F('+T+') = '+nb(tot)+' mm.'),
        et('Intensité moyenne','Quelle est l’intensité moyenne (mm/h) sur ces '+T+' heures ?',nm(moy,0.005),A(moy),['Moyenne = intégrale ÷ longueur de l’intervalle.'],nb(tot)+' ÷ '+T+' = '+nb(moy)+' mm/h.'),
        et('Instant du pic','À quel instant t (en h) l’intensité est-elle maximale ?',nm(pic),A(pic),['Annule la dérivée r′(t) = ('+T+' − 2t)/3.'],'r′(t) = 0 pour t = '+nb(pic)+' h.'),
        et('Intensité maximale','Quelle est l’intensité maximale (mm/h) ?',nm(mx,0.005),A(mx),['Calcule r('+nb(pic)+').'],'r('+nb(pic)+') = '+nb(mx)+' mm/h.')]};}});
  ST.univ.push({id:'newton',t:'Le café qui refroidit',jours:6,f:function(r){
    var Ta=pick(r,[15,20,25]),T0=Ta+60,h=pick(r,[8,10,12]),k=Math.LN2/h,rho=pick(r,[3,5,6,10]),Tc=Ta+60/rho,tc=h*Math.log(rho)/Math.LN2;
    return {ctx:'Loi de Newton : T(t) = '+Ta+' + 60·e^(−kt) (température en °C, t en minutes). Après '+h+' minutes, la température est '+(Ta+30)+' °C.',
      etapes:[et('Trouver k','Détermine k (décimal, tu peux utiliser ln).',nm(k,k*0.004),'ln(2)/'+h,[Ta+' + 60e^(−'+h+'k) = '+(Ta+30)+' donne e^(−'+h+'k) = 1/2.'],'e^(−'+h+'k) = 1/2 donc k = ln 2 ÷ '+h+' ≈ '+nb(Math.round(k*10000)/10000)+'.'),
        et('Température à '+(3*h)+' min','Quelle est T('+(3*h)+') en °C ?',nm(Ta+60/8,0.05),A(Ta+60/8),['e^(−'+(3*h)+'k) = (e^(−'+h+'k))³ = 1/8.'],'T = '+Ta+' + 60 ÷ 8 = '+nb(Ta+7.5)+' °C.'),
        et('Temps pour '+nb(Tc)+' °C','Au bout de combien de minutes T = '+nb(Tc)+' °C ?',nm(tc,0.05),h+'*ln('+rho+')/ln(2)',['60e^(−kt) = '+nb(60/rho)+' donc e^(−kt) = 1/'+rho+'.'],'t = '+h+' × ln('+rho+') ÷ ln 2 ≈ '+nb(Math.round(tc*100)/100)+' min.'),
        et('Vitesse initiale','Quelle est T′(0) en °C/min ?',nm(-60*k,0.005),'-60*ln(2)/'+h,['T′(t) = −60k·e^(−kt).'],'T′(0) = −60k ≈ '+nb(Math.round(-60*k*1000)/1000)+' °C/min.')]};}});
  ST.univ.push({id:'epargne',t:'Épargne à taux continu',jours:6,f:function(r){
    var C0=50000*ent(r,2,10),t=pick(r,[2,3,4,5]),k=t/100,v10=C0*Math.exp(k*10),td=Math.LN2/k,v0=C0*k,moy=C0*(Math.exp(k*10)-1)/(k*10);
    return {ctx:'Un capital de '+C0+' KMF est placé à un taux continu de '+t+' % par an : C(t) = '+C0+'·e^('+nb(k)+'t), avec t en années.',
      etapes:[et('Capital après 10 ans','Calcule C(10) (arrondi à l’unité).',nm(v10,rel(v10,0.0005)),C0+'*exp('+A(k*10)+')',['C(10) = '+C0+' × e^('+nb(k*10)+').'],'C(10) ≈ '+Math.round(v10)+' KMF.'),
        et('Temps de doublement','Au bout de combien d’années le capital double-t-il ? (arrondi au dixième)',nm(td,0.06),'ln(2)/'+A(k),['Résous e^('+nb(k)+'t) = 2.'],'t = ln 2 ÷ '+nb(k)+' ≈ '+nb(Math.round(td*10)/10)+' ans.'),
        et('Vitesse initiale','Quelle est la vitesse de croissance C′(0) (en KMF/an) ?',nm(v0,0.01),A(v0),['C′(t) = '+nb(k)+' × C(t).'],'C′(0) = '+nb(k)+' × '+C0+' = '+nb(v0)+' KMF/an.'),
        et('Capital moyen','Quel est le capital moyen sur [0 ; 10] (en KMF, arrondi à l’unité) ?',nm(moy,rel(moy,0.0005)),C0+'*(exp('+A(k*10)+')-1)/'+A(k*10),['Moyenne = (1/10) × ∫ de 0 à 10 de C(t) dt = C₀(e^(10k) − 1) ÷ (10k).'],'Capital moyen ≈ '+Math.round(moy)+' KMF.')]};}});
  ST.univ.push({id:'temp',t:'Modéliser la température d’une journée',jours:30,g:true,f:function(r){
    var m=ent(r,22,28),Am=ent(r,3,6),I=12*m+12*Math.sqrt(3)*Am/Math.PI;
    return {ctx:'On modélise la température de Moroni par T(t) = '+m+' + '+Am+'·sin(π(t − 8)/12) (°C), t en heures de 0 à 24. Tu dois analyser le modèle et discuter ses limites.',
      etapes:[et('Dérivée','Écris T′(t).',{type:'expr',val:Am+'*pi/12*cos(pi*(t-8)/12)'},Am+'*pi/12*cos(pi*(t-8)/12)',['(sin u)′ = u′cos u avec u′ = π/12.'],'T′(t) = '+Am+'π/12 × cos(π(t − 8)/12).'),
        et('Température maximale','Quelle est la température maximale (°C) ?',nm(m+Am),A(m+Am),['Le sinus vaut au maximum 1.'],'T max = '+m+' + '+Am+' = '+(m+Am)+' °C.'),
        et('Heure du maximum','À quelle heure la température est-elle maximale ?',nm(14),'14',['π(t − 8)/12 = π/2.'],'(t − 8)/12 = 1/2 donc t = 14 h.'),
        et('Moyenne sur 24 h','Quelle est la température moyenne sur 24 h ?',nm(m),A(m),['Le sinus a une moyenne nulle sur une période complète.'],'La moyenne vaut '+m+' °C.'),
        et('Chaleur de 6 h à 18 h','Calcule ∫ de 6 à 18 de T(t) dt (valeur décimale).',nm(I,0.1),'int('+m+'+'+Am+'*sin(pi*(t-8)/12);t;6;18)',['L’intégrale de '+m+' vaut '+m+' × 12 = '+(12*m)+'.','Primitive de sin(π(t−8)/12) : −(12/π)cos(π(t−8)/12).'],'∫ = '+(12*m)+' + 12√3 × '+Am+' ÷ π ≈ '+nb(Math.round(I*100)/100)+'.')]};}});
  // =========================================================== API
  function copie(e,pre){return {t:(pre?pre+' · ':'')+e.t,c:e.c,rep:e.rep,sol:e.sol,ind:e.ind,expl:e.expl||'',ch:e.ch};}
  // histoires adaptées à la classe ; pour un problème de la semaine on préfère celles qui ne sont pas réservées aux grands défis
  function pool(niv,grand,cl){var p=(ST[niv]||ST.college).filter(function(s){return !s.cls||s.cls.indexOf(cl)>=0;});
    if(!grand){var q=p.filter(function(s){return !s.g;});if(q.length>=2)return q;}return p;}
  function histoire(niv,seed,grand,k,cl){var p=pool(niv,grand,cl),i=(hash(seed.split(':')[0])+(parseInt(seed.split(':')[2],10)||0)+(k||0))%p.length,s=p[i],r=rng(hash(seed+'|'+s.id)),h=s.f(r);return {id:s.id,t:s.t,jours:grand?30:Math.min(s.jours,7),ctx:h.ctx,etapes:h.etapes};}
  // problème de la semaine : base = identifiant d'installation, k = numéro du défi proposé
  function probleme(niv,cl,seed,k){cl=cl||classeDefaut(niv);var h=histoire(niv,seed.split('|')[0],false,k||0,cl);
    return {type:'semaine',niv:niv,cl:cl,t:h.t,ctx:h.ctx,jours:h.jours,etapes:h.etapes.map(function(e){return copie(e);})};}
  // grand défi : la mission (histoire) + 3 chapitres du programme de la classe = 20 questions, puis un rapport
  function grand(niv,cl,seed,k){
    cl=cl||classeDefaut(niv);var h=histoire(niv,seed.split('|')[0],true,k||0,cl),steps=h.etapes.map(function(e){return copie(e,'Mission');}),need=20-steps.length,
      r=rng(hash('G|'+seed+'|'+cl)),chs=shuffle(r,chapitres(cl)).slice(0,3),sizes=[Math.ceil(need/3),Math.ceil((need-Math.ceil(need/3))/2)],vus={},i=0,ph,j;
    sizes.push(need-sizes[0]-sizes[1]);
    for(ph=0;ph<3;ph++)for(j=0;j<sizes[ph];j++,i++){
      var gi=steps.length,d=gi<7?1:(gi<14?2:3),q=null,tr=0;
      do{q=question(cl,chs[ph],d,seed+'|'+cl+'|'+i+'|'+tr);tr++;}while(vus[q.c]&&tr<8);
      if(vus[q.c]){var autres=chapitres(cl);for(var z=0;z<autres.length&&vus[q.c];z++)q=question(cl,autres[z],d,seed+'|'+cl+'|'+i+'|z'+z);}   // chapitre à peu de variantes : on pioche ailleurs
      vus[q.c]=1;steps.push({t:chs[ph]+' ('+(j+1)+'/'+sizes[ph]+')',c:q.c,rep:q.rep,sol:q.sol,ind:q.ind,expl:q.expl,ch:q.ch});}
    steps.push({t:'Rapport',c:'Rédige ton rapport de mission : hypothèses, calculs clés, justification et conclusion. Explique ce que tu as appris sur « '+h.t+' » et sur les chapitres '+chs.join(', ')+'.',rep:{type:'texte'},sol:'',
      ind:['Commence par « On suppose que… », donne les calculs, explique avec « car/donc », termine par « Conclusion : … ».'],expl:'',ch:''});
    return {type:'grand',niv:niv,cl:cl,t:h.t,ctx:h.ctx+'\n\nParcours de 30 jours : la mission ('+(20-need)+' étapes), puis 3 chapitres du programme de '+cl+' — '+chs.join(', ')+' — et un rapport final.',jours:30,etapes:steps,chapitres:chs};}
  // défi flash n° n du jour : chapitre et difficulté variés, adaptés à la classe
  function flash(niv,cl,date,n){
    cl=cl||classeDefaut(niv);var r=rng(hash(date+'|'+niv+'|'+cl+'|'+n)),chs=chapitres(cl),chap=chs[(hash(date+cl)+n*3+ent(r,0,2))%chs.length],d=Math.min(3,ent(r,1,2)+(n>=3?1:0));
    var q=question(cl,chap,d,date+'|'+cl+'|'+n);return {t:chap,e:q.c,rep:q.rep,ind:q.ind,sol:q.sol,expl:q.expl,ch:chap};}
  return {hash:hash,classeNorm:classeNorm,niveauDe:niveauDe,classeDefaut:classeDefaut,chapitres:chapitres,flash:flash,probleme:probleme,grand:grand,question:question,
    _G:G,_PROG:PROG,_ST:ST,CLASSES:CLASSES};
})();
"""
