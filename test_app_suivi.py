# -*- coding: utf-8 -*-
"""
Test de bout en bout : l'application (atelier_ui.py, rappels_ui.py réels) parle au serveur réel (flask_app.py + suivi_serveur.py).
Deux « téléphones » (deux dossiers de données), mode hors ligne, changement de compte, réglages des notifications.
Lancer dans le dossier qui contient à la fois les fichiers de l'application et ceux du serveur :  python test_app_suivi.py
"""
import json, os, sys, tempfile, shutil, time, types

os.environ["MQ_DATA_DIR"] = tempfile.mkdtemp(); os.environ["ADMIN_TOKEN"] = "secret"; os.environ["MQ_EMAIL_OBLIGATOIRE"] = "0"
k = types.ModuleType("kivy"); kc = types.ModuleType("kivy.clock")
class _C:
    @staticmethod
    def schedule_once(f, t): _C.file.append((f, t)); return f
    @staticmethod
    def unschedule(f): pass
    file = []
kc.Clock = _C; sys.modules["kivy"] = k; sys.modules["kivy.clock"] = kc
import flask_app
import atelier_ui, rappels_ui
import suivi_fusion as S

client = flask_app.app.test_client()

def inscrire(nom, mail):
    r = client.post("/api/inscription", json=dict(nom=nom, email=mail, ile="Ngazidja", mot_de_passe="motdepasse1")).get_json()
    assert r["status"] == "success", r
    return r["identifiant"], r["jeton"]

class Ov:
    mode = "atl"
    def __init__(s): s.js_log = []
    def js(s, c): s.js_log.append(c)

class Tel(atelier_ui.FonctionsAtelier, rappels_ui.FonctionsRappels):
    """Un téléphone : son dossier, son compte, son réseau. `api()` appelle le vrai serveur."""
    url_serveur = "https://exemple.test"
    def __init__(s, nom):
        s.user_data_dir = tempfile.mkdtemp(prefix=nom); s.jeton_compte = ""; s.identifiant_joueur = ""; s.en_ligne = True
        s.locky_overlay = Ov(); s.boite = {"dernier_id": 0}
    def api(s, chemin, corps=None, ok=None, err=None, timeout=5, jeton=None, err_serveur=None):
        if s.en_ligne is False:
            if err: err("hors ligne")
            return
        h = {"Authorization": "Bearer " + (jeton or s.jeton_compte)}
        r = client.post(chemin, json=corps, headers=h) if corps is not None else client.get(chemin, headers=h)
        res = r.get_json()
        if r.status_code >= 400 or (isinstance(res, dict) and res.get("status") == "error"):
            if err_serveur: err_serveur(res.get("message", "")); return
            if err: err(res.get("message", ""))
            return
        s.rappels_connecte()
        if ok: ok(res)
    def pages_pretes(s): return True
    def _soum_envoyer_suivante(s): pass
    def connecter(s, ident, jeton): s.identifiant_joueur, s.jeton_compte = ident, jeton
    def sauver_etat(s, etat, resume=None):
        s.atelier_evenement({"k": "save", "d": json.dumps(etat), "r": json.dumps(resume or {"serie": 1, "maj": time.strftime("%Y-%m-%d")})})
    def dernier_js(s, motif):
        return [c for c in s.locky_overlay.js_log if motif in c]

def etat(nflash=0, defis=(), badges=None):
    return {"v": 2, "carnets": [], "cur": None, "niveau": "college", "defis": list(defis), "sid": "abc12", "cpt": {"semaine": 0, "grand": 0}, "classeMem": "",
            "suivi": {"hist": {"2026-12-18": {"f": 1, "e": 0, "l": 0}}, "badges": badges or {}, "nflash": nflash, "netapes": 0, "nindices": 0, "nexpl": 0, "nfin": 0, "chap": {}, "niv": {}, "hh": {}},
            "xpj": {"d": "", "n": 0}}
def defi(i, ok_, total=3):
    return {"id": i, "type": "semaine", "niv": "college", "t": "Défi " + i, "debut": "2026-12-10", "statut": "termine" if ok_ == total else "en_cours",
            "etapes": [{"t": "e", "ok": n < ok_, "iu": 0} for n in range(total)], "journal": [], "maj": 1}

def local(t): return t.atelier_lire()

# ================================================================= 1. synchronisation entre deux téléphones
sara, tok_sara = inscrire("Sara", "sara@ex.com")
A, B = Tel("A"), Tel("B")
A.connecter(sara, tok_sara); B.connecter(sara, tok_sara)
A.sauver_etat(etat(nflash=5, defis=[defi("d1", 3)], badges={"premier": "2026-12-10"}))
meta = A._suivi_meta(); assert meta["sale"] is True, "un enregistrement marque l'état « à envoyer »"
assert A._suivi_nuage()["etat"] == "attente"
A.suivi_synchroniser()
assert A._suivi_meta()["sale"] is False and A._suivi_nuage()["etat"] == "ok" and A._suivi_meta()["compte"] == sara
print("ok : A envoie sa progression ; le serveur confirme (nuage « ok »)")
B.suivi_synchroniser(force=True)
eb = local(B)
assert eb["suivi"]["nflash"] == 5 and [d["id"] for d in eb["defis"]] == ["d1"] and "premier" in eb["suivi"]["badges"], eb
assert B.dernier_js("ATL.synchro"), "la page ouverte est mise à jour sans rechargement"
print("ok : B, nouveau téléphone, retrouve toute la progression de A (restauration)")
# chacun avance de son côté, hors ligne pour B
B.en_ligne = False
B.sauver_etat(S.fusionner(local(B), etat(nflash=8, defis=[defi("d2", 1)])))
assert B._suivi_nuage()["etat"] == "nocompte" or B._suivi_nuage()["etat"] in ("attente", "ok")
B.suivi_synchroniser(force=True)
assert B._suivi_meta()["sale"] is True and B._suivi_nuage()["etat"] == "attente", "hors ligne : rien n'est perdu, l'état reste « à envoyer »"
A.sauver_etat(S.fusionner(local(A), etat(nflash=6, defis=[defi("d3", 2)])))
A.suivi_synchroniser()
B.en_ligne = True; B.suivi_synchroniser(force=True)
m = A._suivi_meta(); m['dernier'] = time.time() - 300; A._suivi_meta_ecrire(m)     # 5 minutes plus tard (l'app revient au premier plan)
A.suivi_synchroniser(force=True)   # A récupère ce que B a envoyé
for tel in (A, B):
    e = local(tel); ids = sorted(d["id"] for d in e["defis"])
    assert ids == ["d1", "d2", "d3"] and e["suivi"]["nflash"] == 8, (tel.user_data_dir, ids, e["suivi"]["nflash"])
print("ok : deux téléphones qui avancent chacun de leur côté (l'un hors ligne) convergent vers la même progression")
srv = client.get("/api/suivi/lire", headers={"Authorization": "Bearer " + tok_sara}).get_json()
assert len(S.decompresser(srv["etat_gz"])["defis"]) == 3
# rien à envoyer : pas de requête inutile
n0 = len(client.get("/api/admin/suivi", headers={"X-Admin-Token": "secret"}).get_json()["suivis"])
A._suivi_session = True; m = A._suivi_meta(); m["sale"] = False; m["dernier"] = time.time(); A._suivi_meta_ecrire(m)
avant = A._suivi_meta()["dernier"]; A.suivi_synchroniser(force=True)
assert A._suivi_meta()["dernier"] == avant, "synchro de routine dans les 90 s : ignorée"
print("ok : pas de requête inutile quand rien n'a changé")

# ================================================================= 2. deux élèves sur le même téléphone
omar, tok_omar = inscrire("Omar", "omar@ex.com")
fini = {"v": False}
A.suivi_deconnexion(tok_sara, lambda: fini.update(v=True))
assert fini["v"] and not os.path.exists(os.path.join(A.user_data_dir, "atelier.json")) and os.path.exists(os.path.join(A.user_data_dir, "atelier_%s.json" % sara))
print("ok : à la déconnexion, dernier envoi puis progression de Sara rangée (le prochain élève repart de zéro)")
A.connecter(omar, tok_omar); A.jeton_compte = tok_omar
A.sauver_etat(etat(nflash=2, defis=[defi("o1", 1)]))
A.suivi_synchroniser()
assert [d["id"] for d in local(A)["defis"]] == ["o1"] and local(A)["suivi"]["nflash"] == 2, "Omar ne voit rien de Sara"
srv = client.get("/api/suivi/lire", headers={"Authorization": "Bearer " + tok_omar}).get_json()
assert [d["id"] for d in S.decompresser(srv["etat_gz"])["defis"]] == ["o1"], "et le serveur ne mélange pas les comptes"
A.suivi_deconnexion(tok_omar, lambda: None)
A.connecter(sara, tok_sara)
A.suivi_synchroniser(force=True)
assert sorted(d["id"] for d in local(A)["defis"]) == ["d1", "d2", "d3"] and local(A)["suivi"]["nflash"] == 8, "Sara retrouve exactement sa progression"
print("ok : Sara se reconnecte : sa progression revient, sans trace de celle d'Omar")
# premier lien : un élève qui a joué AVANT de créer son compte garde sa progression
C = Tel("C"); lina, tok_lina = inscrire("Lina", "lina@ex.com")
C.sauver_etat(etat(nflash=11, defis=[defi("l1", 2)]))          # joué hors compte
C.connecter(lina, tok_lina); C.suivi_synchroniser(force=True)
srv = S.decompresser(client.get("/api/suivi/lire", headers={"Authorization": "Bearer " + tok_lina}).get_json()["etat_gz"])
assert srv["suivi"]["nflash"] == 11, "la progression jouée avant l'inscription est adoptée par le compte"
print("ok : la progression jouée avant l'inscription est adoptée par le nouveau compte")
# jeton expiré / serveur qui refuse : aucun plantage, état conservé
D = Tel("D"); D.connecter(sara, "mauvais-jeton"); D.sauver_etat(etat(nflash=1)); D.suivi_synchroniser(force=True)
assert D._suivi_meta()["sale"] is True and D._suivi_en_cours is False
print("ok : jeton refusé par le serveur : aucun plantage, la progression reste à envoyer")

# ================================================================= 3. réglages des notifications (faux pont Java)
class FauxJava:
    def __init__(s): s.appels = []
    def __getattr__(s, nom):
        def f(*a): s.appels.append((nom,) + a)
        return f
    def vus(s, nom): return [a for a in s.appels if a[0] == nom]
T = Tel("N"); T.connecter(sara, tok_sara); R = FauxJava(); T._rap_java = lambda: (R, "CTX"); T._rap_demander_permission = lambda suite: suite()
T.est_primaire = lambda: False
T.rappels_evenement({"k": "set", "actif": True, "h": 19, "m": 30, "rep": 3, "types": {"vote": False, "duel": True}})
q = R.vus("quotidien")[-1]
assert q[1:5] == ("CTX", 19, 30, 3) and q[5] == "L'Arène des Maths" and q[6].count("\u001f") == 3 and "{n}" in q[6], q
assert R.vus("types")[-1] == ("types", "CTX", True, True, True, False, False) or R.vus("types")[-1][2:] == (True, True, True, True, False), R.vus("types")[-1]
assert R.vus("veille")[-1][1:] == ("CTX", "https://exemple.test", tok_sara), "la veille reçoit l'adresse du serveur et le jeton"
assert R.vus("ouverte"), "l'ouverture de l'app est signalée à Java"
print("ok : activer + heure 19 h 30 + 3 répétitions + types : Java reçoit exactement les bons réglages")
cfg = T._rap_lire(); assert cfg["types"]["vote"] is False and cfg["types"]["duel"] is True and cfg["rep"] == 3
# l'écran Réglages n'envoie que actif/h : les autres réglages sont conservés
T.rappels_evenement({"k": "set", "actif": True, "h": 18}); cfg = T._rap_lire(); assert cfg["rep"] == 3 and cfg["m"] == 30 and cfg["types"]["vote"] is False
print("ok : l'ancien interrupteur de Réglages (actif/h) ne remet pas les autres réglages à zéro")
T.rappels_evenement({"k": "set", "h": 21, "m": 45}); assert (T._rap_lire()["h"], T._rap_lire()["m"]) == (21, 30), "jamais après 21 h 30"
T.rappels_evenement({"k": "set", "h": 3, "rep": 9}); c2 = T._rap_lire(); assert c2["h"] == 18 and c2["rep"] == 2, "valeurs absurdes ramenées à des valeurs sûres"
print("ok : heures/répétitions absurdes corrigées (21 h 45 -> 21 h 30)")
# type « quotidien » coupé
T.rappels_evenement({"k": "set", "types": {"quotidien": False}}); assert R.vus("quotidienArreter"), "rappel du jour coupé -> arrêté côté Java"
# opportunité : texte venu de la page + bon moment (heure de jeu), décalée si elle tombe sur le rappel du jour
T.rappels_evenement({"k": "set", "types": {"quotidien": True}, "h": 17, "m": 0})
T.sauver_etat(etat(nflash=23), resume={"serie": 3, "maj": time.strftime("%Y-%m-%d"), "opp": {"id": "flash25:2", "t": "Plus que 2 flashs pour le trophée « 25 flashs » ! 🏅", "solo": False}, "hh": 17})
o = R.vus("opportunite")[-1]
assert o[3] == "Plus que 2 flashs pour le trophée « 25 flashs » ! 🏅" and o[4] == 19 and o[5] is False and o[6] == "flash25:2", o
print("ok : « plus que 2 flashs » est proposé à 19 h (l'élève joue vers 17 h, pile sur le rappel du jour : décalé de 2 h)")
T.sauver_etat(etat(nflash=23), resume={"serie": 3, "maj": time.strftime("%Y-%m-%d"), "hh": 20})
assert R.vus("opportuniteArreter"), "plus d'opportunité : annulée"
T.rappels_evenement({"k": "set", "actif": False}); assert R.vus("toutArreter")
print("ok : tout désactiver arrête tout")
print("\n✅ TEST DE BOUT EN BOUT (application ↔ serveur ↔ notifications) : tout passe")
