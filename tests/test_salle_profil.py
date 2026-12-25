# -*- coding: utf-8 -*-
"""Salle des Rangs & Statistiques (Trophées + Réalisations dedans), Mes statistiques, Profil du joueur, dock : vraie pile de pages, JSON valide,
puis affichage dans la vraie page HTML (Chromium). python tests/test_salle_profil.py"""
import json, os, sys, types
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R)
def mod(n, **kw):
    m = types.ModuleType(n); m.__dict__.update(kw); sys.modules[n] = m; return m
class _C:
    def schedule_once(s, f, d=0): pass
    def schedule_interval(s, f, d=0): pass
    def unschedule(s, f): pass
mod("kivy"); mod("kivy.clock", Clock=_C()); mod("kivy.core"); mod("kivy.core.window", Window=types.SimpleNamespace(width=360, height=780))
from types import SimpleNamespace
from cache_ligne import FonctionsCacheLigne
import succes_ui, boite_ui, cours_ui, programme_ui, pages_ui, salle_ui, rangs_core as rc
from moteur_quiz import PROGRESSION_OFFICIELLE
class Ov:
    def __init__(s): s.pret = True; s.mode = "avatar"; s.js_log = []
    def regler_mode(s, m): s.mode = m
    def js(s, c): s.js_log.append(c)
class Host(FonctionsCacheLigne, succes_ui.FonctionsSucces, boite_ui.FonctionsBoite, cours_ui.FonctionsCours, programme_ui.FonctionsProgramme, salle_ui.FonctionsSalle, pages_ui.FonctionsPages):
    def __init__(s):
        s.locky_overlay = Ov(); s.pages_defauts(); s.succes_init(); s.boite_init()
        s.stats_chapitres = {"6ème|Fraction": [30, 40], "6ème|Aires": [4, 12], "3ème|Thalès": [18, 20]}
        s.xp = 43; s.niveau_profil = 4; s.points_de_rang = 93; s.combo = 4; s.temps_debut_question = 0; s.jours_connectes = 37
        s.classe_utilisateur = "3ème"; s.classe_actuelle = "3ème"; s.niveau_utilisateur = "Collège"; s.mode_jeu = "Entraînement"; s.jeton_compte = "tok"
        s.nom_utilisateur = "Développeur"; s.identifiant_joueur = "id311602"; s.email_utilisateur = "x@y.z"
        s.fiches_latex = {}; s.appels = []; s.mascotte = SimpleNamespace(bulle_label=SimpleNamespace(text="")); s.locky_dire = lambda t: None
        s.btn_parametres = object(); s.info_layout = SimpleNamespace(children=[])
        s.LISTE_RANGS = ["%s %s " % (t, r) for t in rc.TIERS for r in ("I", "II", "III", "IV", "V")]
        s.rangs_defauts(); s.nb = 0
    def rangs_defauts(s): s._liste_cache = (None, None)
    def _rangs_liste(s): return rc.construire_liste(s.LISTE_RANGS, {})
    def determiner_rang_et_details(s): return s.LISTE_RANGS[9], 3, 11, 9
    def sauvegarder_donnees_locales(s): pass
    def api(s, *a, **k): pass
    def afficher_menu_principal_modes(s): s.appels.append("accueil")
    def afficher_sous_menu_evolution(s, i=None): s.appels.append("evolution")
    def afficher_module_joueurs(s): s.appels.append("joueurs")
    def afficher_mon_compte(s): s.appels.append("compte")
    def succes_ctx(s): return {"niveau": s.niveau_profil, "points_rang": int(s.points_de_rang)}
h = Host()
def page():
    js = h.locky_overlay.js_log[-1]; assert js.startswith("PG.ouvrir("), js[:60]
    return json.loads(js[len("PG.ouvrir("):-1])          # JSON réellement envoyé à la page : doit être valide
def cliquer(n): h._page_cb[n]()
h.succes_data["c"]["combo_max"] = 12; h.succes_data["c"]["rapides"] = 30
# --- dock : plus de Trophées / Réalisations séparés
dock = h.dock_boutons()
assert [d["k"] for d in dock] == ["accueil", "rangs", "profil", "avis", "quitter"], dock
# --- salle des rangs
h.page_salle_rangs(); p = page()
titres = [i["t"] for s in p["secs"] for i in s["items"]]
assert p["titre"] == "Salle des Rangs & Statistiques" and "Trophées" in titres and "Réalisations" in titres and "Mes statistiques" in titres, titres
n_tro = next(n for n, i in enumerate([i for s in p["secs"] for i in s["items"]]) if i["t"] == "Trophées"); cliquer(n_tro)
assert page()["titre"] == "Mes trophées"
h.page_salle_rangs(); n_re = next(n for n, i in enumerate([i for s in page()["secs"] for i in s["items"]]) if i["t"] == "Réalisations"); cliquer(n_re)
assert page()["titre"] == "Réalisations"
# --- stats
h.page_stats_perso(); p = page(); assert p["titre"] == "Mes statistiques"
txt = json.dumps(p, ensure_ascii=False); assert "Taux de réussite global" in txt and "Points forts" in txt and "À travailler" in txt, txt[:300]
# --- profil
h.page_profil(); p = page(); assert p["titre"] == "Profil du joueur"
secs = [s["t"] for s in p["secs"]]
assert secs[:4] == ["Grade & progression", "Titres obtenus", "Collection de trophées", "Réalisations & récompenses"], secs
assert p["hero"]["rang"] and any(i[0] == "Identifiant" for i in p["infos"]), p["infos"]
# --- exécution réelle dans la page HTML
import locky_page
open("/tmp/locky_salle.html", "w", encoding="utf-8").write(locky_page.page_complete())
from playwright.sync_api import sync_playwright
errs = []
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 780})
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file:///tmp/locky_salle.html"); pg.wait_for_timeout(300)
    for fn in (h.page_salle_rangs, h.page_stats_perso, h.page_profil):
        fn(); pg.evaluate("document.body.className='m-pg'"); pg.evaluate(h.locky_overlay.js_log[-1]); pg.wait_for_timeout(300)
        t = pg.evaluate("document.getElementById('pgcorps').innerText")
        assert len(t) > 200, (fn.__name__, t[:100])
        dockt = pg.evaluate("document.getElementById('pg').innerText")
        assert "Rangs" in dockt and "Profil" in dockt and "Trophées" not in dockt.split("Rangs")[-1][:40], dockt[-120:]
    pg.screenshot(path="/tmp/profil.png")
    b.close()
assert not errs, errs
print("OK salle des rangs, statistiques, profil, dock (pile réelle + navigateur)")
