# -*- coding: utf-8 -*-
"""Test d'intégration CLIENT <-> vrai serveur Flask : récompenses (boîte + défis) et bugs automatiques. Kivy est simulé.
   python test_client_bugs_recompenses.py"""
import os, sys, tempfile, time, types, json
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, RACINE); sys.path.insert(0, os.path.join(RACINE, "serveur"))
# ---- faux Kivy
def mod(n, **kw):
    m = types.ModuleType(n); m.__dict__.update(kw); sys.modules[n] = m; return m
class _Clock:
    def schedule_once(s, f, d=0): s.q.append(f)
    def schedule_interval(s, f, d=0): pass
    def unschedule(s, f): pass
    q = []
mod("kivy"); mod("kivy.clock", Clock=_Clock()); mod("kivy.core"); mod("kivy.core.audio", SoundLoader=None)
mod("kivy.base", ExceptionHandler=object, ExceptionManager=types.SimpleNamespace(PASS=1, add_handler=lambda h: None)); mod("kivy.core.window", Window=types.SimpleNamespace(width=360, height=780))
sys.modules["kivy"].__version__ = "2.3"
os.environ["MQ_DATA_DIR"] = tempfile.mkdtemp(); os.environ["ADMIN_TOKEN"] = "secret"
import flask_app as F
import bugs_ui, boite_ui, atelier_ui, audio_ctx_ui
srv = F.app.test_client()
r = srv.post("/api/inscription", json=dict(nom="Sara", email="s@ex.com", ile="Ngazidja", mot_de_passe="motdepasse1")).get_json()
HA = {"Authorization": "Bearer " + r["jeton"]}

class Host(bugs_ui.FonctionsBugs, boite_ui.FonctionsBoite, atelier_ui.FonctionsAtelier, audio_ctx_ui.FonctionsAudioContexte):
    def __init__(s):
        s.user_data_dir = tempfile.mkdtemp(); s.en_ligne = True; s.jeton_compte = "x"; s.version_appli = "1.2.0"; s.points_de_rang = 0; s.xp = 0; s.niveau_profil = 1
        s.dires = []; s.locky_dire = s.dires.append; s.locky_overlay = types.SimpleNamespace(js=lambda c: None, mode="avatar"); s.sauvees = 0
        s.boite_init(); s.bugs_init()
    def api(s, chemin, corps=None, ok=None, err=None, timeout=5, jeton=None, err_serveur=None):
        rep = srv.post(chemin, json=corps or {}, headers=HA).get_json()
        (ok(rep) if rep.get("status") == "success" else (err_serveur or err)(rep.get("message", ""))) if ok else None
    def sauvegarder_donnees_locales(s): s.sauvees += 1
    def succes_incr(s, *a, **k): pass
    def son_recompense(s): s.dires.append("♪recompense")
    def _atl_js(s, c): s.dires.append(c)

# ---------------- 1. question invalide
ok = {"enonce": "2+2 ?", "options": ["3", "4", "5", "6"], "index_correct": 1, "bonne_reponse": "4"}
assert bugs_ui.question_invalide(ok) == []
assert "propositions en double" in bugs_ui.question_invalide(dict(ok, options=["3", "4", "4", "6"]))
assert bugs_ui.question_invalide(dict(ok, index_correct=9))
assert bugs_ui.question_invalide(dict(ok, bonne_reponse="5"))
assert bugs_ui.question_invalide(dict(ok, enonce="Résultat nan"))

# ---------------- 2. bugs : exception Python -> file -> serveur
h = Host()
try:
    1 / 0
except ZeroDivisionError:
    tp, val, tb = sys.exc_info()
    h._bug_depuis_exception("python", tp, val, tb, "critique")
assert len(h._bugs_lire()) == 1 and h._bugs_lire()[0]["appareil"]["python"]
h._bug_depuis_exception("python", tp, val, tb)                                  # même bug : pas de doublon côté appareil
assert len(h._bugs_lire()) == 1
h.bug_evenement_js({"msg": "TypeError: x is undefined", "src": "file:///page.html", "ligne": 12, "col": 3, "pile": "at foo", "page": "m-atl"})
assert h.bug_verifier_question(dict(ok, options=["1", "1", "2", "3"])) is False
assert len(h._bugs_lire()) == 3
h.bugs_envoyer(True)
assert h._bugs_lire() == [], "file vidée après envoi réussi"
L = srv.get("/api/admin/bugs", headers={"X-Admin-Token": "secret"}).get_json()
assert L["ouverts"] == 3, L
srcs = sorted(b["source"] for b in L["bugs"]); assert srcs == ["js", "logique", "python"], srcs
det = srv.get("/api/admin/bugs/%d" % [b for b in L["bugs"] if b["source"] == "python"][0]["id"], headers={"X-Admin-Token": "secret"}).get_json()
assert det["occurrences"][0]["version"] == "1.2.0" and det["occurrences"][0]["appareil"]["python"]
# hors ligne : rien n'est perdu
h.en_ligne = False; h._bugs_deja.clear(); h.bug_signaler("manuel", "Test hors ligne"); h.bugs_envoyer(True); assert len(h._bugs_lire()) == 1
h.en_ligne = True; h.bugs_envoyer(True); assert h._bugs_lire() == []

# ---------------- 3. boîte : proposition validée -> récompense créditée UNE fois
h.boite_envoyer = None
srv.post("/api/boite/sync", json=dict(dernier_id=0, envoyes=[{"cid": "c1", "categorie": "solution", "texte": "Ma solution détaillée du problème"}]), headers=HA)
mid = srv.get("/api/admin/boite?categorie=solution", headers={"X-Admin-Token": "secret"}).get_json()["messages"][0]["id"]
srv.post("/api/admin/boite/statut", json=dict(id=mid, statut="valide", reponse="Merci !"), headers={"X-Admin-Token": "secret"})
h.boite_synchroniser() if hasattr(h, "boite_synchroniser") else h.boite_sync()
assert h.points_de_rang == 20, ("RP crédités", h.points_de_rang)
assert any("+20 RP" in d for d in h.dires), h.dires
h.boite_synchroniser() if hasattr(h, "boite_synchroniser") else h.boite_sync()
assert h.points_de_rang == 20, "jamais deux fois"
# réponse de confirmation perdue : le serveur renvoie encore la récompense, le registre local empêche le doublon
assert srv.post("/api/boite/sync", json=dict(dernier_id=0, depuis=time.time() + 9), headers=HA).get_json()["mes_statuts"].get("c1", {}).get("rp", 0) == 0

# ---------------- 4. défis : solution retenue -> récompense (même sans le défi en local)
with F.app.app_context():
    cx = F.db(); now = time.time()
    ida = srv.get("/api/defis/mes_soumissions", headers=HA).get_json()
    ident = cx.execute("SELECT identifiant FROM joueurs LIMIT 1").fetchone()[0]
    cx.execute("INSERT INTO soumissions(cid,identifiant,src,titre,niveau,texte,etapes_json,score,statut,cree_le,maj) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
               ("s1", ident, "flash", "Défi", "lycee", "texte", "[]", 6, "retenu", now, now))
    sid = cx.execute("SELECT id FROM soumissions WHERE cid='s1'").fetchone()["id"]; cx.commit()
avant = h.points_de_rang
h._soum_reclamer({"id": sid})
assert h.points_de_rang == avant + 45, h.points_de_rang
h._soum_reclamer({"id": sid})
assert h.points_de_rang == avant + 45, "pas de doublon"
assert srv.get("/api/defis/mes_soumissions", headers=HA).get_json()["soumissions"][0]["a_reclamer"] is False
# ---------------- 5. audio
assert audio_ctx_ui.slug_palier("Grand Maître") == "grand_maitre" and audio_ctx_ui.slug_palier("Héroïque") == "heroique"
infos = h.audio_rangs_infos(); assert set(infos) >= {"bronze", "leadership"} and infos["leadership"]["duree"] > infos["bronze"]["duree"]
for sous in audio_ctx_ui.PAR_SIGNAL.values():
    assert audio_ctx_ui.pistes_du_dossier(sous), "dossier de musique vide : " + sous
for sous in audio_ctx_ui.PAR_MODE.values():
    assert audio_ctx_ui.pistes_du_dossier(sous)
print("OK client : récompenses (boîte + défis), bugs automatiques, audio")
