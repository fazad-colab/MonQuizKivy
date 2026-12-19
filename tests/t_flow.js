const {JSDOM}=require('jsdom');const fs=require('fs');
const dom=new JSDOM(fs.readFileSync('_build/page.html','utf8'),{runScripts:'dangerously',pretendToBeVisual:true});
const w=dom.window;w.Element.prototype.scrollIntoView=function(){};const ATL=w.ATL,T=ATL._t;let fails=0;
function ok(c,m){if(!c){fails++;console.log('ÉCHEC:',m);}else console.log('ok  :',m);}
w.addEventListener('error',e=>{fails++;console.log('JS ERREUR',e.message)});
const txt=()=>w.document.getElementById('atlCorps').textContent;
function repondre(){const d=T.defi();const i=d.etapes.findIndex(e=>!e.ok);const e=d.etapes[i];
  if(e.rep.type==='texte'){ATL.note(true,'rapport');w.document.getElementById('atlNoteT').value='On suppose que le débit est constant. Données : 8000 L par jour, soit 240 m³ grâce à la formule du volume = débit × durée. Calcul : 8000 × 30 = 240000 L. Donc il faut 24 citernes car chaque citerne contient 10 m³. Conclusion : le plan est réalisable.';ATL.noteOk();}
  else{w.document.getElementById('atlIn').value=e.sol;ATL.ajouter();}}
ATL.charger({},null,{compte:false,co:false},{classe:'5ème'});
ok(txt().includes('programme de 5ème'),'hub : programme de la classe 5ème');
ok(T.D().niveau==='college','niveau déduit de la classe');
// ---- 1. flash : le premier du jour est prêt ; les suivants seulement sur DEMANDE
const nDef0=T.D().defis.length;
let f=T.flash();ok(f&&f.type==='flash','le flash du jour (mission quotidienne) est généré tout seul');
ok(!/Demander un autre flash/.test(txt()),'tant que le flash du jour n\'est pas fait : pas de carte « demander un autre flash »');
ATL.ouvrir(f.id);w.document.getElementById('atlIn').value='9999999';ATL.ajouter();ok(!f.etapes[0].ok,'mauvaise réponse refusée');
repondre();ok(f.statut==='termine','flash 1 réussi');
ok(/Veux-tu un autre flash/.test(txt())&&/OUI, UN AUTRE FLASH/.test(txt())&&/NON, PAS MAINTENANT/.test(txt()),'fin de flash : on DEMANDE « Veux-tu un autre flash ? » (oui / non)');
ok(T.D().defis.length===nDef0,'aucun flash n\'a été généré automatiquement');
ATL.retour();ok(T.flash()===null&&/Demander un autre flash/.test(txt()),'réponse « non » : le journal propose « Demander un autre flash » (rien n\'est imposé)');
ok(T.D().defis.length===nDef0,'toujours aucun flash généré en douce');
ATL.nouveauFlash();const f2=T.defi();ok(f2.type==='flash'&&f2.statut==='en_cours'&&f2.id!==f.id&&T.vue()==='defi','plus tard, « Demander un autre flash » génère et ouvre un nouveau flash');
const nb2=T.D().defis.length;ATL.retour();ok(/Flash n°2 du jour/.test(txt()),'journal : le flash demandé est affiché en cours');ATL.nouveauFlash();ok(T.D().defis.length===nb2,'redemander ne crée pas de doublon tant que le flash demandé n\'est pas fini');ATL.retour();
const seen=new Set([f.etapes[0].c,f2.etapes[0].c]);
ATL.ouvrir(f2.id);repondre();ok(f2.statut==='termine','flash 2 réussi');
ATL.suivantDe(f2.id);const f3=T.defi();ok(f3.type==='flash'&&f3.statut==='en_cours'&&f3.id!==f2.id,'bouton « OUI, un autre flash » : le suivant arrive aussitôt');
for(let n=3;n<12;n++){const cur=T.defi();seen.add(cur.etapes[0].c);repondre();ATL.suivantDe(cur.id);}
repondre();ATL.retour();
ok(seen.size>=11,'12 flashs réussis, tous différents ('+seen.size+')');
ok(T.D().suivi.nflash===12,'12 flashs comptés');ok(T.D().suivi.badges.flash10,'trophée 10 flashs');ok(T.D().suivi.badges.flashjour,'trophée Enchaîneur (5 le même jour)');
// ---- 2. problème de la semaine et grand défi
ATL.charger(JSON.parse(JSON.stringify(T.D())),null,{compte:false,co:false},{classe:'5ème'});
ok(/Choisir un défi · 5ème/.test(txt()),'hub : propositions pour la classe');ok(/20 questions \+ rapport/.test(txt()),'hub : grand défi annoncé à 20 questions');
const avant=T.proposer('grand',0).src;ATL.nouveauGen('grand',0);
let d=T.defi();ok(d.type==='grand'&&d.etapes.length===21,'grand défi : '+d.etapes.length+' étapes (20 questions + rapport)');
ok(T.proposer('grand',0).src!==avant,'une nouvelle proposition de grand défi est prête dès le départ');
let g=0;while(!d.etapes.every(e=>e.ok)&&g++<40)repondre();
ok(d.statut==='termine','grand défi terminé avec toutes les réponses attendues');
ok(T.D().suivi.badges.grand&&T.D().suivi.badges.marathon,'trophées Grand défi + Marathonien');
ok(/Réponse attendue/.test(txt())&&/NOUVEAU GRAND DÉFI/.test(txt()),'défi terminé : solutions visibles + bouton nouveau défi');
const idG=d.id;ATL.suivantDe(idG);const d2=T.defi();ok(d2.id!==idG&&d2.type==='grand'&&d2.statut==='en_cours','« nouveau grand défi » génère un autre défi aussitôt');
ATL.retour();ATL.nouveauGen('semaine',0);let p=T.defi();g=0;while(!p.etapes.every(e=>e.ok)&&g++<20)repondre();ok(p.statut==='termine'&&p.type==='semaine','problème de la semaine terminé ('+p.etapes.length+' étapes)');
// ---- 3. historique
ATL.retour();ATL.histo();ok(T.vue()==='histo'&&txt().includes(d.t),'historique : liste les défis terminés');
const nbCartes=w.document.querySelectorAll('#atlCorps .atl-card').length;ok(nbCartes>=14,'historique : '+nbCartes+' défis terminés consultables (flash + problème + grand)');
ATL.histoFiltre('grand');ok(w.document.querySelectorAll('#atlCorps .atl-card').length===1,'filtre « grands défis »');
ATL.ouvrir(idG);ok(T.vue()==='defi'&&/Réponse attendue/.test(txt()),'ouvrir un défi terminé depuis l\'historique');ATL.retour();ok(T.vue()==='histo','retour ramène à l\'historique');
// ---- 4. trophées
ATL.retour();ok(/Trophées · \d+\/38/.test(txt()),'38 trophées au total');ATL.trophees();ok(w.document.querySelectorAll('.atl-bd').length===38,'liste complète des trophées');
// ---- 5. sauvegarde / rechargement + ancien format
const save=JSON.parse(JSON.stringify(T.D()));ATL.charger(save,null,{compte:false,co:false},{classe:'5ème'});ok(T.D().defis.length===save.defis.length&&T.D().sid===save.sid,'rechargement de l\'état sauvegardé');
const vieux={v:2,carnets:[],cur:null,niveau:'lycee',defis:[],suivi:{hist:{},badges:{premier:'2026-12-01'},nflash:12,netapes:0,nindices:2,nexpl:0,nfin:12},xpj:{d:'',n:0}};
ATL.charger(vieux,null,{compte:false,co:false},{classe:''});ok(txt().includes('Classe non renseignée'),'ancien fichier atelier.json chargé sans perte (classe vide)');ok(T.D().suivi.nflash===12&&T.D().suivi.badges.premier,'anciennes stats conservées');
const fL=T.flash();ok(fL&&fL.etapes[0].c.length>5,'flash lycée sans classe : '+fL.etapes[0].t);
// ---- 6. synchro serveur, nuage, opportunités
ATL.charger(JSON.parse(JSON.stringify(save)),null,{compte:true,co:true},{classe:'5ème'});
const avantN=T.D().defis.length;
const serveur=JSON.parse(JSON.stringify(T.D()));serveur.defis.push({id:'dAutreTel',type:'semaine',niv:'college',t:'Défi fait sur l\'autre téléphone',debut:'2026-12-01',statut:'termine',etapes:[{t:'a',ok:true,iu:0}],journal:[{k:'fin',d:'2026-12-02',t:'x'}],maj:5});serveur.suivi.nflash+=3;serveur.suivi.badges.autre='2026-12-01';
ok(ATL.synchro(serveur)===true&&T.D().defis.length===avantN+1&&T.D().suivi.nflash===save.suivi.nflash+3&&T.D().suivi.badges.autre,'synchro : la progression venue du serveur (autre téléphone) est intégrée');
ok(ATL.synchro(serveur)===false,'synchro : rejouer la même donnée ne change plus rien (pas de boucle d\'envois)');
ATL.histo();ATL.histoFiltre('tous');ok(/autre téléphone/.test(txt()),'le défi fait sur l\'autre téléphone apparaît dans « Mes défis terminés »');ATL.retour();
ATL.nuage({etat:'attente'});ok(/à envoyer/.test(txt()),'indicateur : « Progression à envoyer dès que tu es en ligne »');
ATL.nuage({etat:'ok',t:'à l\'instant'});ok(/sauvegardée sur ton compte/.test(txt()),'indicateur : « sauvegardée sur ton compte »');
ATL.nuage({etat:'nocompte'});ok(/Connecte-toi à ton compte/.test(txt()),'indicateur : invite à se connecter pour sauvegarder');
T.D().suivi.nflash=23;T.D().suivi.badges.flash25=undefined;delete T.D().suivi.badges.flash25;T.D().suivi.hh={'17':6};
const r=T.resume();ok(r.opp&&/Plus que \d+ .* pour le trophée/.test(r.opp.t)&&r.hh===17,'« bon moment » : trophée le plus proche + heure de jeu habituelle (17 h) : '+(r.opp&&r.opp.t));
ATL.charger({},null,{},{classe:'5ème'});T.D().suivi.nflash=23;const r2=T.resume();ok(r2.opp&&/Plus que 2 flashs pour le trophée .*25 flashs/.test(r2.opp.t),'texte du trophée de flashs : « '+(r2.opp&&r2.opp.t)+' »');ATL.charger({},null,{},{classe:'5ème'});T.D().suivi.nflash=0;T.D().suivi.hist[new Date().toISOString().slice(0,10)]={f:1,e:0,l:0};
console.log('\nenvois à Python :',[...new Set(w.LOG.map(e=>e.a+':'+e.k))].join(', '));
console.log(fails?('ÉCHECS : '+fails):'TOUT PASSE');process.exit(fails?1:0);
