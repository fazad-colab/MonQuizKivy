# -*- coding: utf-8 -*-
"""Scanner -> correction d'un énoncé : vrai mixin de pages (JSON réellement produit) puis exécution dans la vraie page HTML (Chromium).
   Ce test aurait attrapé le plantage « un bouton avec une fonction n'est pas sérialisable »."""
import json, os, sys, types
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R)
def mod(n, **kw):
    m = types.ModuleType(n); m.__dict__.update(kw); sys.modules[n] = m; return m
class _C:
    def schedule_once(s, f, d=0): pass
    def schedule_interval(s, f, d=0): pass
    def unschedule(s, f): pass
mod("kivy"); mod("kivy.clock", Clock=_C()); mod("kivy.core"); mod("kivy.core.window", Window=types.SimpleNamespace(width=360, height=780)); mod("kivy.utils", platform="linux")
import pages_ui, bepc_ui, scanner_ui
class Ov:
    pret = True; mode = "avatar"
    def __init__(s): s.out = []
    def js(s, c): s.out.append(c)
    def regler_mode(s, m): s.mode = m
class H(pages_ui.FonctionsPages, bepc_ui.FonctionsBepc, scanner_ui.FonctionsScanner):
    def __init__(s):
        s.locky_overlay = Ov(); s.pages_defauts(); s.btn_parametres = object(); s.info_layout = types.SimpleNamespace(children=[]); s.etudes = []
    def dock_boutons(s): return []
    def _nav_retour(s): pass
    def afficher_menu_principal_modes(s): pass
    def page_etude(s, t=""): s.etudes.append(t)
    def succes_incr(s, *a, **k): pass
    def bug_signaler(s, *a, **k): print("BUG SIGNALÉ", a)
h = H()
TEXTE = """Le plan est muni d'un repère orthonormé (O, i, j), l'unité est le centimètre
1. Placer les points suivants : A(-2 ; -1) ; B(2 ; -3) et C(3 ; 1)
2. Montrer que la distance : AB = 2√5 cm
3. Calculer les coordonnées du point G centre de gravité du triangle ABC
4. Ecrire l'équation réduite de la droite : (BC)"""
h.scanner_evenement({"k": "etudier", "texte": TEXTE})
js = h.locky_overlay.out[-1]
assert js.startswith("PG.ouvrir("), js[:80]
payload = json.loads(js[len("PG.ouvrir("):-1])            # le JSON est valide
assert any("Réponses" in b["t"] for b in payload["blocs"]), [b["t"] for b in payload["blocs"]]
rep = next(b for b in payload["blocs"] if "Réponses" in b["t"])["h"]
assert "G(1 ; −1)" in rep and "y = 4x − 11" in rep, rep
# étude de fonction : confiée à l'Étude
h.scanner_evenement({"k": "etudier", "texte": "Étudier la fonction f(x) = x^2 - 4x + 3\nDéterminer son domaine et ses limites"})
assert h.etudes, "étude de fonction non routée"
# énoncé illisible : une page propre, pas d'exception
h.scanner_evenement({"k": "etudier", "texte": "bla bla bla"})
assert h.locky_overlay.out[-1].startswith("PG.ouvrir(")
# saisie libre
h.scanner_evenement({"k": "saisie"})
assert "saisieLibre" in h.locky_overlay.out[-1]
# ---- exécution réelle de la page : aucune erreur JS, les blocs s'affichent
import locky_page
open("/tmp/locky_scn.html", "w", encoding="utf-8").write(locky_page.page_complete())
from playwright.sync_api import sync_playwright
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 780})
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file:///tmp/locky_scn.html"); pg.wait_for_timeout(300)
    pg.evaluate(js)
    pg.wait_for_timeout(300)
    n = pg.evaluate("document.querySelectorAll('#pgcorps details').length")
    txt = pg.evaluate("document.getElementById('pgcorps').innerText")
    assert n >= 5 and "2√5" in txt, (n, txt[:200])
    # scanner : texte lu -> aperçu des questions + bouton CORRIGER
    pg.evaluate("document.body.className='m-scn'")
    pg.evaluate("SCN.charger({android:false,camera:false,galerie:false,ocr:false})")
    pg.evaluate("SCN.saisieLibre()")
    html = pg.evaluate("document.getElementById('scnCorps').innerText")
    assert "CORRIGER L'ÉNONCÉ" in html, html[:300]
    b.close()
assert not errs, errs
print("OK scanner -> correction d'énoncé (pages réelles, JSON, navigateur)")
