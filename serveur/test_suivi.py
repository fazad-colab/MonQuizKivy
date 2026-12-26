# -*- coding: utf-8 -*-
"""Tests du suivi synchronisé et des notifications : python test_suivi.py  (à lancer à côté de flask_app.py)"""
import base64
import gzip
import json
import os
import tempfile
import time

os.environ["MQ_DATA_DIR"] = tempfile.mkdtemp()
os.environ["ADMIN_TOKEN"] = "secret"
os.environ["MQ_EMAIL_OBLIGATOIRE"] = "0"
import flask_app as F
import suivi_fusion as S

c = F.app.test_client()
TOK = {}
ADM = {"X-Admin-Token": "secret"}


def compte(nom, email, ile="Ngazidja"):
    r = c.post("/api/inscription", json=dict(nom=nom, email=email, ile=ile, mot_de_passe="motdepasse1")).get_json()
    assert r["status"] == "success", r
    TOK[r["identifiant"]] = r["jeton"]
    return r["identifiant"]


def h(ident):
    return {"Authorization": "Bearer " + TOK[ident]}


def post(u, ident, **j):
    return c.post(u, json=j, headers=h(ident))


def get(u, ident):
    return c.get(u, headers=h(ident))


def etat(nflash=0, defis=(), badges=None, hist=None, **extra):
    s = {"hist": hist or {}, "badges": badges or {}, "nflash": nflash, "netapes": 0, "nindices": 0, "nexpl": 0, "nfin": 0}
    s.update(extra)
    return {"v": 2, "carnets": [], "cur": None, "niveau": "college", "defis": list(defis), "suivi": s, "xpj": {"d": "", "n": 0}, "sid": "abc12", "cpt": {"semaine": 0, "grand": 0}, "classeMem": ""}


def defi(i, ok_, total=3, statut=None, maj=1, typ="semaine"):
    return {"id": i, "type": typ, "niv": "college", "t": "Défi " + i, "debut": "2026-12-01", "statut": statut or ("termine" if ok_ == total else "en_cours"),
            "etapes": [{"t": "e%d" % k, "ok": k < ok_, "iu": 0} for k in range(total)], "journal": [], "maj": maj}


# ---------------------------------------------------------------- sécurité
assert c.post("/api/suivi/sync", json={}).status_code == 401
assert c.get("/api/suivi/lire").status_code == 401
assert c.get("/api/notifs/etat").status_code == 401
sara = compte("Sara", "sara@ex.com")
omar = compte("Omar", "omar@ex.com", "Mwali")
lina = compte("Lina", "lina@ex.com", "Ndzuani")

# ---------------------------------------------------------------- 1re synchronisation : le serveur n'a rien -> « inchangé »
A = etat(nflash=5, defis=[defi("d1", 2)], badges={"premier": "2026-12-02"}, hist={"2026-12-02": {"f": 1, "e": 0, "l": 0}})
r = post("/api/suivi/sync", sara, etat_gz=S.compresser(A), appareil="tel-A").get_json()
assert r["status"] == "success" and r.get("inchange") is True and "etat_gz" not in r, r
# restauration (réinstallation) : on retrouve tout
r = get("/api/suivi/lire", sara).get_json()
assert S.decompresser(r["etat_gz"])["suivi"]["nflash"] == 5 and len(S.decompresser(r["etat_gz"])["defis"]) == 1
assert get("/api/suivi/lire", omar).get_json()["etat_gz"] is None                    # chacun ne voit que SES données

# ---------------------------------------------------------------- 2e appareil : fusion, la progression ne recule jamais
B = etat(nflash=3, defis=[defi("d1", 3), defi("d2", 1)], badges={"serie3": "2026-12-03"}, hist={"2026-12-03": {"f": 2, "e": 1, "l": 0}}, netapes=9)
r = post("/api/suivi/sync", sara, etat_gz=S.compresser(B), appareil="tel-B").get_json()
assert "etat_gz" in r, r                                                              # le serveur apporte du nouveau (le trophée et le jour de A)
M = S.decompresser(r["etat_gz"])
assert M["suivi"]["nflash"] == 5 and M["suivi"]["netapes"] == 9                      # max de chaque compteur
assert set(M["suivi"]["badges"]) == {"premier", "serie3"}                            # union des trophées
assert set(M["suivi"]["hist"]) == {"2026-12-02", "2026-12-03"}                       # tous les jours d'activité
d1 = [d for d in M["defis"] if d["id"] == "d1"][0]
assert d1["statut"] == "termine" and len([e for e in d1["etapes"] if e["ok"]]) == 3  # le défi le plus avancé gagne
assert {d["id"] for d in M["defis"]} == {"d1", "d2"}
# un ancien appareil qui renvoie un état périmé ne fait pas reculer le serveur
r = post("/api/suivi/sync", sara, etat_gz=S.compresser(A), appareil="tel-A").get_json()
M2 = S.decompresser(r["etat_gz"])
assert M2["suivi"]["nflash"] == 5 and M2["suivi"]["netapes"] == 9 and [d for d in M2["defis"] if d["id"] == "d1"][0]["statut"] == "termine"
# idempotence : renvoyer le résultat fusionné ne change rien
r = post("/api/suivi/sync", sara, etat_gz=S.compresser(M2), appareil="tel-A").get_json()
assert r.get("inchange") is True, r

# ---------------------------------------------------------------- entrées malveillantes
assert post("/api/suivi/sync", sara, etat_gz="pas-du-base64!!").status_code == 400
assert post("/api/suivi/sync", sara, etat_gz=base64.b64encode(b"pas du gzip").decode()).status_code == 400
bombe = base64.b64encode(gzip.compress(b'{"defis":[],"x":"' + b"a" * (5 * 1024 * 1024) + b'"}')).decode()      # 5 Mo une fois décompressé
assert len(bombe) < 20000 and post("/api/suivi/sync", sara, etat_gz=bombe).status_code == 400
liste = base64.b64encode(gzip.compress(b"[1,2,3]")).decode()
assert post("/api/suivi/sync", sara, etat_gz=liste).status_code == 400
trop = etat(defis=[defi("x%d" % i, 1) for i in range(450)])
assert post("/api/suivi/sync", sara, etat_gz=S.compresser(trop)).status_code == 400
etranger = etat(nflash=7)
etranger["identifiant"] = sara
assert post("/api/suivi/sync", omar, etat_gz=S.compresser(etranger)).status_code in (200,)      # le jeton fait foi : stocké chez Omar, jamais chez Sara
assert S.decompresser(get("/api/suivi/lire", sara).get_json()["etat_gz"])["suivi"]["nflash"] == 5

# ---------------------------------------------------------------- administrateur
assert c.get("/api/admin/suivi").status_code in (401, 403)
adm = c.get("/api/admin/suivi", headers=ADM).get_json()
ids = {x["identifiant"]: x for x in adm["suivis"]}
assert ids[sara]["nflash"] == 5 and ids[sara]["netapes"] == 9 and ids[sara]["nbadges"] == 2 and ids[sara]["dernier_jour"] == "2026-12-03"

# ---------------------------------------------------------------- notifications : un seul appel, tout dedans
n = get("/api/notifs/etat", lina).get_json()
assert n["status"] == "success" and n["duels"] == [] and n["messages"]["n"] == 0 and n["votes"] == [] and n["solutions"] == []
# défi reçu
r = post("/api/duel/inviter", omar, cible=lina).get_json()
assert r["status"] == "success", r
n = get("/api/notifs/etat", lina).get_json()
assert len(n["duels"]) == 1 and n["duels"][0]["de"] == "Omar" and 0 < n["duels"][0]["expire_dans"] <= 900
assert get("/api/notifs/etat", omar).get_json()["duels"] == []                       # l'invitation n'est pas « reçue » par celui qui l'envoie
# message de l'administrateur
c.post("/api/admin/boite/ecrire", json=dict(cible_type="tous", categorie="annonce", titre="Nouveau défi !", corps="Viens jouer"), headers=ADM)
n = get("/api/notifs/etat?msg=0", lina).get_json()
assert n["messages"]["n"] == 1 and n["messages"]["titre"] == "Nouveau défi !"
dernier = n["messages"]["dernier_id"]
assert get("/api/notifs/etat?msg=%d" % dernier, lina).get_json()["messages"]["n"] == 0        # déjà vu : plus rien
c.post("/api/admin/boite/ecrire", json=dict(cible_type="joueur", cible=lina, categorie="systeme", titre="Pour toi", corps="x"), headers=ADM)
assert get("/api/notifs/etat?msg=%d" % dernier, lina).get_json()["messages"]["n"] == 1
assert get("/api/notifs/etat?msg=%d" % dernier, omar).get_json()["messages"]["n"] == 0        # message personnel : Omar ne le voit pas
# solution partagée -> retenue -> 👍 reçus
texte = ("On suppose que le débit est constant. Données : 8000 L par jour, soit 240 m³ grâce à la formule du volume = débit × durée. "
         "Calcul : 8000 × 30 = 240000 L. Donc il faut 24 citernes car chaque citerne contient 10 m³. Conclusion : le plan est réalisable.")
r = post("/api/defis/soumettre", lina, cid="cid-test-0001", src="g1k3j9x", titre="Eau pour mon quartier", niveau="college", texte=texte, etapes=[]).get_json()
assert r["status"] == "success", r
sid = r["id"]
assert c.post("/api/admin/soumissions/%d" % sid, json=dict(statut="retenu", note=""), headers=ADM).get_json()["status"] == "success"
n = get("/api/notifs/etat", lina).get_json()
assert [(s["id"], s["statut"]) for s in n["solutions"]] == [(sid, "retenu")]
t0 = n["maintenant"]
assert post("/api/defis/voter", omar, id=sid).get_json()["status"] == "success"
n = get("/api/notifs/etat?votes=%f" % t0, lina).get_json()
assert len(n["votes"]) == 1 and n["votes"][0]["n"] == 1 and n["votes"][0]["titre"] == "Eau pour mon quartier"
assert get("/api/notifs/etat?votes=%f" % (n["votes"][0]["ts"] + 0.001), lina).get_json()["votes"] == []      # curseur : pas de doublon
assert get("/api/notifs/etat?msg=abc", lina).status_code == 400

# ---------------------------------------------------------------- droit à l'effacement
assert post("/api/joueur/supprimer", sara).get_json()["status"] == "success"
assert c.get("/api/admin/suivi?id=" + sara, headers=ADM).get_json()["suivis"] == []

print("✅ Tests du suivi synchronisé et des notifications : tout passe")
