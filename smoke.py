import sys, types, json
# --- faux modules Kivy minimaux (aucun n'est utilisé par les pages testées)
from types import SimpleNamespace
from cache_ligne import FonctionsCacheLigne
import succes_ui, boite_ui, cours_ui, programme_ui, pages_ui
from moteur_quiz import PROGRESSION_OFFICIELLE
from pages_ui import FonctionsPages

class Ov:
    def __init__(s): s.pret=True; s.mode="avatar"; s.js_log=[]
    def regler_mode(s,m): s.mode=m
    def js(s,c): s.js_log.append(c)
class Host(FonctionsCacheLigne, succes_ui.FonctionsSucces, boite_ui.FonctionsBoite, cours_ui.FonctionsCours, programme_ui.FonctionsProgramme, FonctionsPages):
    def __init__(s):
        s.locky_overlay=Ov(); s.pages_defauts(); s.succes_init(); s.boite_init()
        s.stats_chapitres={c:[0,0] for ch in PROGRESSION_OFFICIELLE.values() for c in ch}
        s.stats_chapitres["Fraction"]=[3,10]
        s.xp=0; s.niveau_profil=3; s.points_de_rang=250; s.combo=4; s.temps_debut_question=0
        s.classe_utilisateur="3ème"; s.classe_actuelle="3ème"; s.mode_jeu="Entraînement"; s.jeton_compte="tok"
        s.fiches_latex={"6ème":[("Priorités","Multiplications d'abord.")]}
        s.appels=[]; s.mascotte=SimpleNamespace(bulle_label=SimpleNamespace(text="")); s.locky_dire=lambda t: setattr(s.mascotte.bulle_label,"text",t)
        s.btn_parametres=object(); s.info_layout=SimpleNamespace(children=[])
    def sauvegarder_donnees_locales(s): s.appels.append("save")
    def api(s,chemin,corps,ok,err,timeout=5,**k):
        s.appels.append((chemin,corps))
        ok({"messages":[{"id":1,"ts":1.7e9,"expediteur":"admin","cible_type":"tous","cible":"","categorie":"maj","titre":"MAJ","corps":"Nouveautés","statut":"nouveau","reponse":"","parent_id":0,"cid":""},
                        {"id":2,"ts":1.7e9,"expediteur":"admin","cible_type":"joueur","cible":"u","categorie":"annonce","titre":"Salut","corps":"Bienvenue [b]","statut":"nouveau","reponse":"","parent_id":0,"cid":""}],
            "mes_statuts":{}, "dernier_id":2, "maintenant":1.7e9+5})
    def afficher_menu_principal_modes(s): s.appels.append("accueil")
    def initialiser_session_classe(s,i): s.appels.append(("session",i.text,s._chapitre_force_next))
    def _msg(s): return SimpleNamespace(color=None,text="")
    def _message(s,l,t,erreur=True): s.appels.append(("msg",t))
h=Host(); h._chapitre_force_next=None
def pousser(titre_attendu=None):
    js=h.locky_overlay.js_log[-1]; p=json.loads(js[len("PG.ouvrir("):-1]); return p
def cliquer(n):   # exécute le callback n de la page courante
    h._page_cb[n]()
trace=[]
h.page_trophees(); p=pousser(); trace.append(("trophees",p["titre"],len(p["secs"][0]["items"]),p["dock"],len(p["dockb"])))
h.page_realisations(); p=pousser(); trace.append(("realisations",p["titre"],[i["t"] for i in p["secs"][0]["items"]]))
h.page_liste_realisations("bataille",2); p=pousser(); trace.append(("liste",p["titre"],len(p["secs"][0]["items"])))
h.page_recompenses("glob"); p=pousser()
h.page_cours(); p=pousser(); trace.append(("cours",[s["t"] for s in p["secs"]]))
h.page_cours("jordan"); p=pousser(); trace.append(("recherche jordan",[i["t"][:25] for i in p["secs"][1]["items"]]))
h.page_cours_recherche(); p=pousser(); trace.append(("form",bool(p["form"]),p["dock"]))
h._form_cb["go"]({"q":"bayes"}); p=pousser(); trace.append(("après recherche",[i["t"][:30] for i in p["secs"][1]["items"]]))
h.page_avis(); p=pousser(); trace.append(("avis",[i["t"] for i in p["secs"][0]["items"]], p["dockb"][3]))
h.page_boite_liste("systeme"); p=pousser(); trace.append(("systeme",[i["t"] for i in p["secs"][1]["items"]]))
h.page_retour_info(); p=pousser(); h._form_cb["go"]({"texte":"Il y a un bug dans Thalès","type":"🐞 Bug (ça plante, ça bloque)"}); trace.append(("envoi",h.boite["file"] , h.appels[-3:]))
h.page_classe_detail("4ème"); p=pousser(); trace.append(("4ème",[s["t"] for s in p["secs"]]))
h.page_chapitre("4ème","Cercle"); p=pousser(); trace.append(("chapitre",[s["t"] for s in p["secs"]], len(p["secs"][0]["items"])))
h.page_chapitre("6ème","Fraction"); p=pousser(); cliquer(0); trace.append(("force",h.appels[-1]))
# retour = menu précédent
h.page_menu("Accueil","",[],accueil=True); h.page_menu("Cycle","",[("",[{"t":"x","cb":lambda:None}])]); h.page_menu("Classes","",[]); h.page_menu("Détail","",[])
r1=len(h._nav_pile); h._nav_retour(); t1=pousser()["titre"]; h._nav_retour(); t2=pousser()["titre"]
trace.append(("pile",r1,t1,t2))
for t in trace: print(t)
# succès : une série de réponses débloque des trophées et affiche un message Locky
for i in range(30): h.succes_apres_reponse("3ème","Thales",True)
print("locky:",h.mascotte.bulle_label.text, "| points:", succes_ui.core.points(h.succes_data,h.succes_catalogue()))
h.succes_data["c"]["bonnes"]=1200; h.succes_verifier(); h.page_recompenses("glob"); print([ (i["t"],i["tag"]) for i in pousser()["secs"][-1]["items"]][:3])
