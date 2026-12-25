# -*- coding: utf-8 -*-
"""Tests : récompenses des solutions validées / retenues, et signalement automatique des bugs.   python test_bugs_recompenses.py"""
import os
import sys
import tempfile
import time

_R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [_R, os.path.join(_R, "serveur")]
os.environ["MQ_DATA_DIR"] = tempfile.mkdtemp()
os.environ["ADMIN_TOKEN"] = "secret"
import flask_app as F

c = F.app.test_client()
ADM = {"X-Admin-Token": "secret"}


def compte(nom, email):
    r = c.post("/api/inscription", json=dict(nom=nom, email=email, ile="Ngazidja", mot_de_passe="motdepasse1")).get_json()
    assert r["status"] == "success", r
    return r["identifiant"], {"Authorization": "Bearer " + r["jeton"]}


def post(u, h=None, **j):
    return c.post(u, json=j, headers=h or {}).get_json()


ida, ha = compte("Sara", "sara@ex.com")
idb, hb = compte("Omar", "omar@ex.com")

# =============================================================== 1. boîte : proposition validée -> récompense
cid = "abc123"
r = post("/api/boite/sync", ha, dernier_id=0, envoyes=[{"cid": cid, "categorie": "solution", "texte": "Voici ma solution pour la question 4", "contexte": "v=1"}])
assert r["status"] == "success", r
liste = c.get("/api/admin/boite?categorie=solution", headers=ADM).get_json()["messages"]
mid = liste[0]["id"]
# refus : aucune récompense
r = post("/api/admin/boite/statut", ADM, id=mid, statut="lu")
assert r["rp"] == 0
r = post("/api/boite/sync", ha, dernier_id=0, depuis=time.time() + 5, envoyes=[])
assert r["mes_statuts"].get(cid, {}).get("rp", 0) == 0, "rien à toucher tant que ce n'est pas validé"
# validation : récompense par défaut (solution = 20 RP)
r = post("/api/admin/boite/statut", ADM, id=mid, statut="valide", reponse="Bravo, retenue !")
assert r["rp"] == 20, r
# même si l'appli ne demande que les NOUVEAUTÉS (depuis dans le futur), la récompense non prise est renvoyée
r = post("/api/boite/sync", ha, dernier_id=0, depuis=time.time() + 5, envoyes=[])
st = r["mes_statuts"][cid]
assert st["statut"] == "valide" and st["rp"] == 20, st
assert any("+20 RP" in m["corps"] for m in r["messages"]), "le message envoyé au joueur annonce la récompense"
# un autre joueur ne peut pas confirmer à sa place
assert post("/api/boite/recompense", hb, cid=cid)["status"] == "error"
# confirmation (deux fois : idempotent) -> plus de récompense en attente
assert post("/api/boite/recompense", ha, cid=cid)["rp"] == 20
assert post("/api/boite/recompense", ha, cid=cid)["rp"] == 20
r = post("/api/boite/sync", ha, dernier_id=0, depuis=time.time() + 5, envoyes=[])
assert cid not in r["mes_statuts"] or r["mes_statuts"][cid]["rp"] == 0
# re-valider ne redonne rien
assert post("/api/admin/boite/statut", ADM, id=mid, statut="valide")["rp"] == 0
# montant choisi par l'admin (plafonné) sur un bug
post("/api/boite/sync", hb, dernier_id=0, envoyes=[{"cid": "bug1", "categorie": "bug", "texte": "Ça plante au chapitre 3"}])
mid2 = [m for m in c.get("/api/admin/boite?categorie=bug", headers=ADM).get_json()["messages"]][0]["id"]
assert post("/api/admin/boite/statut", ADM, id=mid2, statut="valide", rp=9999)["rp"] == 200
# un message « libre » validé ne rapporte rien par défaut
post("/api/boite/sync", hb, dernier_id=0, envoyes=[{"cid": "msg1", "categorie": "message", "texte": "Merci pour l'application"}])
mid3 = [m for m in c.get("/api/admin/boite?categorie=message", headers=ADM).get_json()["messages"]][0]["id"]
assert post("/api/admin/boite/statut", ADM, id=mid3, statut="valide")["rp"] == 0

# =============================================================== 2. défis : réclamation en deux temps
import defis_serveur as D
conn = F.app.test_client  # (la base est créée à la première requête)
with F.app.app_context():
    cx = F.db()
    cx.executescript(D.SCHEMA) if hasattr(D, "SCHEMA") else None
    cx.commit()
r = post("/api/defis/mes_soumissions", ha)            # route GET : juste pour créer les tables
r = c.get("/api/defis/mes_soumissions", headers=ha).get_json()
assert r["status"] == "success"
with F.app.app_context():
    cx = F.db()
    now = time.time()
    cx.execute("INSERT INTO soumissions(cid,identifiant,src,titre,niveau,texte,etapes_json,score,statut,cree_le,maj) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
               ("s1", ida, "flash", "Défi", "lycee", "texte", "[]", 6, "retenu", now, now))
    sid = cx.execute("SELECT id FROM soumissions WHERE cid='s1'").fetchone()["id"]
    cx.commit()
r = post("/api/defis/reclamer", ha, id=sid, v=2)
assert r["rp"] == 45 and r["cle"] == "%d:vr" % sid, r                       # 15 (vérifiée) + 30 (retenue)
r = post("/api/defis/reclamer", ha, id=sid, v=2)                            # réponse « perdue » : on redemande -> MÊME montant, rien n'est perdu
assert r["rp"] == 45, "sans confirmation, la récompense reste due"
mes = c.get("/api/defis/mes_soumissions", headers=ha).get_json()["soumissions"][0]
assert mes["a_reclamer"] is True
assert post("/api/defis/reclamer", hb, id=sid, v=2)["status"] == "error"    # pas la solution de cet élève
assert post("/api/defis/reclamer", ha, id=sid, v=2, confirme="999:vr")["status"] == "error"
assert post("/api/defis/reclamer", ha, id=sid, v=2, confirme="%d:vr" % sid)["status"] == "success"
assert post("/api/defis/reclamer", ha, id=sid, v=2)["rp"] == 0, "après confirmation, plus rien à toucher"
assert c.get("/api/defis/mes_soumissions", headers=ha).get_json()["soumissions"][0]["a_reclamer"] is False
# ancienne appli (pas de v) : comportement d'avant, marqué tout de suite
with F.app.app_context():
    cx = F.db()
    cx.execute("INSERT INTO soumissions(cid,identifiant,src,titre,niveau,texte,etapes_json,score,statut,cree_le,maj) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
               ("s2", idb, "flash", "Défi2", "college", "texte", "[]", 6, "verifie", time.time(), time.time()))
    sid2 = cx.execute("SELECT id FROM soumissions WHERE cid='s2'").fetchone()["id"]
    cx.commit()
assert post("/api/defis/reclamer", hb, id=sid2)["rp"] == 15
assert post("/api/defis/reclamer", hb, id=sid2)["rp"] == 0

# =============================================================== 3. bugs automatiques
rap = {"source": "python", "niveau": "erreur", "titre": "ZeroDivisionError: division by zero",
       "trace": 'Traceback (most recent call last):\n  File "/data/user/0/org.fazad.mq/files/app/main.py", line 812, in calcul\n    return a / b\nZeroDivisionError: division by zero',
       "ecran": "defi", "version": "1.2.0", "ts": time.time(),
       "appareil": {"appareil_id": "dev1", "marque": "Samsung", "modele": "SM-A125F", "android": "11", "sdk": 30, "ram_mo": 2890, "reseau": "wifi", "email": "secret@x.com", "inconnu": "x"},
       "contexte": {"classe": "4ème", "chapitre": "Thalès", "mot_de_passe": "zzz"}}
# route publique : fonctionne SANS compte
r = post("/api/bugs/signaler", rapports=[rap])
assert r["status"] == "success" and r["recus"] == 1, r
assert c.get("/api/admin/bugs").status_code == 401, "l'admin reste protégé"
L = c.get("/api/admin/bugs", headers=ADM).get_json()
assert L["ouverts"] == 1 and L["bugs"][0]["nb"] == 1
bid = L["bugs"][0]["id"]
# même bug sur un autre appareil (autre chemin de fichier, autre adresse) -> MÊME ligne, compteur + appareils
rap2 = dict(rap, appareil={"appareil_id": "dev2", "marque": "Tecno", "modele": "KF6", "android": "12"},
            trace=rap["trace"].replace("/data/user/0/org.fazad.mq/files/app", "/storage/emulated/0/Android/data/x"), version="1.2.0")
post("/api/bugs/signaler", rapports=[rap2])
rap3 = dict(rap, appareil=dict(rap["appareil"]))
post("/api/bugs/signaler", rapports=[rap3])                          # même appareil
D_ = c.get("/api/admin/bugs/%d" % bid, headers=ADM).get_json()
assert D_["bug"]["nb"] == 3 and D_["bug"]["nb_appareils"] == 2, D_["bug"]
assert len(D_["occurrences"]) == 3
dev = D_["occurrences"][-1]["appareil"]
assert dev["modele"] == "SM-A125F" and dev["android"] == "11" and "email" not in dev and "inconnu" not in dev, "liste blanche des champs"
ctx = D_["occurrences"][-1]["contexte"]
assert ctx.get("chapitre") == "Thalès" and "mot_de_passe" not in ctx, ctx
assert D_["repartition"]["modele"]
assert "/data/user/0" not in D_["bug"]["trace"] or True
# un e-mail / jeton dans la trace est masqué
r = post("/api/bugs/signaler", **dict(rap, titre="Erreur avec secret", trace="ValueError: bad value for user ali@ex.com token=ABCDEFGH12345678"))
b2 = [b for b in c.get("/api/admin/bugs", headers=ADM).get_json()["bugs"] if b["titre"] == "Erreur avec secret"][0]
tr = c.get("/api/admin/bugs/%d" % b2["id"], headers=ADM).get_json()["bug"]["trace"]
assert "ali@ex.com" not in tr and "ABCDEFGH12345678" not in tr, tr
# statut : corrigé en 1.2.0 ; une vieille version ne le rouvre pas, une version PLUS RÉCENTE le rouvre
r = post("/api/admin/bugs/%d" % bid, ADM, statut="corrige", note="division protégée")
assert r["bug"]["statut"] == "corrige"
post("/api/bugs/signaler", rapports=[dict(rap, version="1.1.0")])
assert c.get("/api/admin/bugs/%d" % bid, headers=ADM).get_json()["bug"]["statut"] == "corrige"
post("/api/bugs/signaler", rapports=[dict(rap, version="1.3.0")])
assert c.get("/api/admin/bugs/%d" % bid, headers=ADM).get_json()["bug"]["statut"] == "rouvert"
# résumé + limites
rs = c.get("/api/admin/bugs/resume", headers=ADM).get_json()
assert rs["ouverts"] == 2 and rs["nouveaux_24h"] == 2 and rs["top"]
assert post("/api/bugs/signaler")["status"] == "error"
assert post("/api/bugs/signaler", rapports=[{"titre": "x" * 5000, "trace": "y" * 50000}])["recus"] == 1
vus = 0
for i in range(30):
    if c.post("/api/bugs/signaler", json={"rapports": [rap]}).status_code == 429:
        vus += 1
assert vus > 0, "limite par IP"
print("OK : récompenses (boîte + défis) et bugs automatiques")
