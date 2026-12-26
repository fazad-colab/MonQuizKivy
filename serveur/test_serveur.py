# -*- coding: utf-8 -*-
"""Test de bout en bout du serveur : python test_serveur.py"""
import os, tempfile, json, re
os.environ["MQ_DATA_DIR"] = tempfile.mkdtemp()
os.environ["ADMIN_TOKEN"] = "secret"
import flask_app as F

c = F.app.test_client()
TOK = {}                                   # identifiant -> jeton de session


def _jeton_pour(url, j):
    ident = j.get("identifiant") or j.get("hote_id")
    m = re.search(r"[?&]id=([^&]+)", url)
    ident = ident or (m.group(1) if m else None)
    return TOK.get(ident) or TOK.get("_defaut")       # sinon : un joueur quelconque connecté


def post(u, **j):
    t = _jeton_pour(u, j)
    return c.post(u, json=j, headers={"Authorization": f"Bearer {t}"} if t else {}).get_json()


def get(u, **h):
    t = _jeton_pour(u, {})
    if t:
        h = {"Authorization": f"Bearer {t}", **h}
    return c.get(u, headers=h).get_json()


def compte(nom, email, ile="Ngazidja", mdp="motdepasse1"):
    r = c.post("/api/inscription", json=dict(nom=nom, email=email, ile=ile, mot_de_passe=mdp)).get_json()
    assert r["status"] == "success", r
    TOK[r["identifiant"]] = r["jeton"]
    return r["identifiant"]


# --- sécurité des comptes ---------------------------------------------------------------
assert c.get("/api/joueurs/en_ligne").status_code == 401                      # rien sans compte
assert c.post("/api/sauvegarde", json=dict(identifiant="eleve01")).status_code == 401
assert c.post("/api/inscription", json=dict(nom="A", email="x", ile="Ngazidja", mot_de_passe="123456")).get_json()["status"] == "error"
assert c.post("/api/inscription", json=dict(nom="Sara", email="sara@ex.com", ile="Paris", mot_de_passe="123456")).get_json()["status"] == "error"
assert c.post("/api/inscription", json=dict(nom="Sara", email="sara@ex.com", ile="Maore", mot_de_passe="123")).get_json()["status"] == "error"
prof = compte("M. Ali", "ali@ex.com", "Ndzuani")
eleve1 = compte("Sara", "sara@ex.com", "Ngazidja")
eleve2 = compte("Omar", "omar@ex.com", "Mwali")
TOK["_defaut"] = TOK[eleve1]
assert c.post("/api/inscription", json=dict(nom="Autre", email="SARA@ex.com", ile="Maore", mot_de_passe="123456")).get_json()["status"] == "error"   # e-mail déjà pris
# connexion : SEULEMENT l'e-mail et le mot de passe ; en cas d'échec, aucune information n'est révélée
ok_ = dict(email="Sara@ex.com", mot_de_passe="motdepasse1")
r = c.post("/api/connexion", json=ok_).get_json(); assert r["status"] == "success" and r["compte"]["nom"] == "Sara" and "mdp_hash" not in json.dumps(r)
r = c.post("/api/connexion", json={**ok_, "nom": "n'importe quoi", "ile": "Maore"}).get_json()      # anciens champs ignorés
assert r["status"] == "success"
echecs = [c.post("/api/connexion", json=x) for x in (dict(email="sara@ex.com", mot_de_passe="mauvais123"),
                                                      dict(email="inconnu@ex.com", mot_de_passe="motdepasse1"))]
assert [e.status_code for e in echecs] == [401, 401]
assert echecs[0].get_json() == echecs[1].get_json(), "mauvais mot de passe et e-mail inconnu doivent donner la MÊME réponse"
assert "sara" not in json.dumps(echecs[0].get_json()).lower() and "compte" not in echecs[0].get_json().get("compte", "")
assert c.post("/api/connexion", json={**ok_, "mot_de_passe": "zzzzzz1"}).status_code in (401, 429)
assert c.post("/api/connexion", json={**ok_, "mot_de_passe": "zzzzzz2"}).status_code in (401, 429)
assert c.post("/api/connexion", json={**ok_, "mot_de_passe": "zzzzzz3"}).status_code in (401, 429)
assert c.post("/api/connexion", json={**ok_, "mot_de_passe": "zzzzzz4"}).status_code in (401, 429)   # blocage après 5 échecs
assert c.post("/api/connexion", json=ok_).status_code == 429, "le blocage anti force-brute doit s'activer"
F._limites.clear()
with F.app.app_context():
    F.db().execute("DELETE FROM echecs"); F.db().commit()
# usurpation : le jeton de Sara ne permet pas d'agir au nom d'Omar
assert c.post("/api/sauvegarde", json=dict(identifiant=eleve2, points_de_rang=9999),
              headers={"Authorization": f"Bearer {TOK[eleve1]}"}).status_code == 403
# le mot de passe n'est jamais stocké en clair
import sqlite3
con = sqlite3.connect(F.DB_PATH); h = con.execute("SELECT mdp_hash FROM joueurs WHERE identifiant=?", (eleve1,)).fetchone()[0]; con.close()
assert h and "motdepasse1" not in h
# vérification e-mail (code lu dans la base de test : en production il part par e-mail)
import hashlib
con = sqlite3.connect(F.DB_PATH); row = con.execute("SELECT code_hash FROM codes_email WHERE identifiant=?", (eleve1,)).fetchone(); con.close()
assert row and c.post("/api/verifier_email", json=dict(code="000000"), headers={"Authorization": f"Bearer {TOK[eleve1]}"}).get_json()["status"] == "error"
trouve = next(f"{n:06d}" for n in range(1000000) if hashlib.sha256((eleve1 + f"{n:06d}").encode()).hexdigest() == row[0])
assert c.post("/api/verifier_email", json=dict(code=trouve), headers={"Authorization": f"Bearer {TOK[eleve1]}"}).get_json()["compte"]["email_verifie"] is True

assert get("/api/ping")["status"] == "success"
for ident, nom in [(prof, "M. Ali"), (eleve1, "Sara"), (eleve2, "Omar")]:
    assert post("/api/sauvegarde", identifiant=ident, nom_utilisateur=nom, classe_utilisateur="3ème",
                points_de_rang=120 if ident == eleve1 else 10, consentement=True)["status"] == "success"

# --- professeur crée le salon (personnalisé)
r = post("/api/salon/creer", type="classe", hote_id=prof, hote_nom="M. Ali",
         config=dict(classe="3ème", chapitres=["Thales", "Equation et Inéquation"], nb_questions=3,
                     temps_par_question=0, avance="manuel", points_bonne=100))
code = r["code_pin"]; assert len(code) == 6 and r["nb_questions"] == 3
for i, n in [(eleve1, "Sara"), (eleve2, "Omar")]:
    assert post("/api/salon/rejoindre", code_pin=code, identifiant=i, nom=n)["status"] == "success"
assert get(f"/api/salon/{code}/etat?id={eleve1}")["statut"] == "attente"
assert post(f"/api/salon/{code}/lancer", hote_id=eleve1).get("message") == "réservé à l'hôte"   # un élève ne peut pas lancer
post(f"/api/salon/{code}/lancer", hote_id=prof)

for q in range(3):
    st = get(f"/api/salon/{code}/etat?id={eleve1}")
    assert st["statut"] == "question_active" and st["index_q"] == q
    qu = st["question"]
    assert "bonne_reponse" not in qu and "index_correct" not in qu and "explication" not in qu, "FUITE de la réponse !"
    assert get(f"/api/salon/{code}/etat?id={eleve1}")["a_repondu"] is False
    # Sara répond juste (via résultats hôte), Omar toujours 0
    det = get(f"/api/salon/{code}/resultats?id={prof}")
    bonne = det["questions"][q]["index_correct"]
    assert post(f"/api/salon/{code}/repondre", identifiant=eleve1, index_q=q, choix=bonne)["status"] == "success"
    assert post(f"/api/salon/{code}/repondre", identifiant=eleve2, index_q=q, choix=0)["status"] == "success"
    assert post(f"/api/salon/{code}/repondre", identifiant=eleve1, index_q=q, choix=bonne)["status"] == "error"  # 2e réponse refusée
    h = get(f"/api/salon/{code}/etat?id={prof}")
    assert h["eleves_ont_repondu"] == 2 and len(h["participants"]) == 2
    assert "participants" not in get(f"/api/salon/{code}/etat?id={eleve1}")           # élèves ne voient pas les autres
    post(f"/api/salon/{code}/suivante", hote_id=prof)

fin = get(f"/api/salon/{code}/etat?id={eleve2}")
assert fin["statut"] == "termine" and fin["classement"][0]["identifiant"] == eleve1 and fin["classement"][0]["score"] == 300
res = get(f"/api/salon/{code}/resultats?id={prof}"); assert len(res["questions"][0]["reponses"]) == 2
assert get(f"/api/salon/{code}/resultats?id={eleve1}")["message"] == "réservé à l'hôte"
post(f"/api/salon/{code}/cloturer_stats", hote_id=prof)

# --- recherche, en ligne, profil
p = get(f"/api/joueur/{eleve1}"); assert p["parties"] == 1 and p["total"] == 3 and p["precision"] == 100.0
assert [j["identifiant"] for j in get("/api/joueurs/recherche?q=Sara")["joueurs"]][:1] == [eleve1]
assert get("/api/joueurs/en_ligne")["nombre"] == 3
assert get("/api/joueur/inconnu123")["status"] == "error"

# --- duel en ligne (l'hôte joue aussi) + mode auto
d = post("/api/salon/creer", type="duel", hote_id=eleve1, hote_nom="Sara", config=dict(classe="6ème", nb_questions=2, avance="auto", temps_par_question=30))
assert d["config"]["hote_joue"] is True

# --- admin protégé
assert c.get("/api/admin/joueurs").status_code == 401
assert get("/api/admin/joueurs", **{"X-Admin-Token": "secret"})["joueurs"][0]["identifiant"]
csvtxt = c.get("/api/admin/joueurs?format=csv", headers={"X-Admin-Token": "secret"}).get_data(as_text=True)
assert csvtxt.startswith("identifiant,nom") and eleve1 in csvtxt
assert c.get("/api/voir_stats").status_code == 401
assert post("/api/joueur/supprimer", identifiant=eleve2)["status"] == "success"
assert get(f"/api/joueur/{eleve2}", **{})["status"] == "error"
# --- anti-triche : un profil ne peut pas s'attribuer des points impossibles
F._limites.clear()                                  # (limiteur d'inscriptions réinitialisé pour le test)
tr = compte("Tricheur", "tri@ex.com", "Maore")
r = post("/api/sauvegarde", identifiant=tr, points_de_rang=999999, xp=999999, niveau_profil=99, total=3)
assert r["points_rang_accepte"] <= 4 * 3 + 10 and r["niveau_profil_accepte"] <= 5, r
r = post("/api/sauvegarde", identifiant=tr, points_de_rang=999999, total=3)         # aucune réponse de plus
assert r["points_rang_accepte"] <= 22, r
r = post("/api/sauvegarde", identifiant=tr, points_de_rang=5, total=3)              # une baisse reste possible
assert r["points_rang_accepte"] == 5

# --- durcissement : en-têtes de sécurité, taille des requêtes, plafond par compte ---------------
r = c.get("/api/ping")
assert r.headers.get("X-Content-Type-Options") == "nosniff" and r.headers.get("Cache-Control") == "no-store"
r = c.post("/api/inscription", data="x" * 300000, content_type="application/json")
assert r.status_code == 413 and r.get_json()["status"] == "error", "les requêtes de plus de 256 Ko doivent être refusées"
assert F._nettoyer_court("Terminale <script>{x}</script>\n`ignore`", 40) == "Terminale script x /script ignore"


# --- récupération de compte par e-mail (lien « Se connecter ») -----------------------------------
ENVOYES = []
F._envoyer_email = lambda dest, sujet, texte, html=None, nom_exp="x": (ENVOYES.append((dest, sujet, texte, html, nom_exp)), True)[1]
import recuperation_serveur as R
import time as _t
F._limites.clear()
rep_ok = c.post("/api/mdp_oublie", json=dict(email="sara@ex.com")).get_json()
rep_inconnu = c.post("/api/mdp_oublie", json=dict(email="personne@ex.com")).get_json()
rep_mauvais_id = c.post("/api/mdp_oublie", json=dict(identifiant=eleve1, nom="Faux", ile="Ngazidja")).get_json()
assert rep_ok == rep_inconnu == rep_mauvais_id, "la réponse doit être identique : aucun compte n'est jamais affiché"
_t.sleep(0.4)
assert len(ENVOYES) == 1 and ENVOYES[0][0] == "sara@ex.com", ENVOYES                 # un seul e-mail : pour le vrai compte
dest, sujet, texte, html_mail, exp = ENVOYES[0]
assert "Se connecter" in html_mail and "Math Quiz Arène des Maths" in html_mail and "Omnimath" in html_mail
assert "Claude" not in html_mail and "Anthropic" not in html_mail and "10 minutes" in html_mail
lien = re.search(r"/connexion/([A-Za-z0-9_\-]+)", html_mail).group(1)
# e-mail oublié : identifiant + nom + île
F._limites.clear()
c.post("/api/mdp_oublie", json=dict(identifiant=eleve1, nom="sara", ile="Ngazidja")); _t.sleep(0.4)
assert len(ENVOYES) == 2 and ENVOYES[1][0] == "sara@ex.com"
# page web du lien : valide, puis inconnue
pg = c.get("/connexion/" + lien); assert pg.status_code == 200 and b"omnimath://connexion" in pg.data and b"Sara" in pg.data
assert c.get("/connexion/inconnu_inconnu_inconnu_123").status_code == 410
assert c.get("/mot-de-passe-oublie").status_code == 200
# échange du lien : session + ticket, usage unique
r = c.post("/api/lien/echanger", json=dict(token=lien)).get_json()
assert r["status"] == "success" and r["jeton"] and r["ticket"] and r["compte"]["email"] == "sara@ex.com" and "mdp_hash" not in json.dumps(r)
assert c.post("/api/lien/echanger", json=dict(token=lien)).status_code == 410, "un lien ne sert qu'une fois"
assert c.get("/connexion/" + lien).status_code == 410
# nouveau mot de passe depuis l'application (ticket + session)
H = {"Authorization": "Bearer " + r["jeton"]}
assert c.post("/api/lien/nouveau_mdp", json=dict(ticket=r["ticket"], nouveau="123"), headers=H).get_json()["status"] == "error"
assert c.post("/api/lien/nouveau_mdp", json=dict(ticket="faux", nouveau="nouveaumdp1"), headers=H).status_code == 410
assert c.post("/api/lien/nouveau_mdp", json=dict(ticket=r["ticket"], nouveau="nouveaumdp1")).status_code == 410      # sans session : refusé
assert c.post("/api/lien/nouveau_mdp", json=dict(ticket=r["ticket"], nouveau="nouveaumdp1"), headers=H).get_json()["status"] == "success"
F._limites.clear()
assert c.post("/api/connexion", json=dict(email="sara@ex.com", mot_de_passe="motdepasse1")).status_code == 401      # l'ancien ne marche plus
assert c.post("/api/connexion", json=dict(email="sara@ex.com", mot_de_passe="nouveaumdp1")).get_json()["status"] == "success"
# lien expiré
F._limites.clear()
c.post("/api/mdp_oublie", json=dict(email="sara@ex.com")); _t.sleep(0.4)
l2 = re.search(r"/connexion/([A-Za-z0-9_\-]+)", ENVOYES[-1][3]).group(1)
with F.app.app_context():
    F.db().execute("UPDATE liens_connexion SET expire_le=?", (_t.time() - 5,)); F.db().commit()
assert c.post("/api/lien/echanger", json=dict(token=l2)).status_code == 410
# anti-spam : 3 e-mails maximum par compte et par 10 minutes (le 4e n'est pas envoyé, la réponse reste identique)
n_avant = len(ENVOYES)
F._limites.clear(); c.post("/api/mdp_oublie", json=dict(email="sara@ex.com")); _t.sleep(0.3)
assert len(ENVOYES) == n_avant, "au-delà de 3 liens en 10 minutes, plus d'envoi"
with F.app.app_context():
    F.db().execute("DELETE FROM liens_connexion"); F.db().commit()
# repli web : nouveau mot de passe depuis la page
F._limites.clear()
c.post("/api/mdp_oublie", json=dict(email="sara@ex.com")); _t.sleep(0.4)
l3 = re.search(r"/connexion/([A-Za-z0-9_\-]+)", ENVOYES[-1][3]).group(1)
assert c.post("/api/lien/web_nouveau_mdp", json=dict(token=l3, nouveau="webmdp123")).get_json()["status"] == "success"
assert c.post("/api/connexion", json=dict(email="sara@ex.com", mot_de_passe="webmdp123")).get_json()["status"] == "success"

# --- profil : les modifications arrivent sur le serveur --------------------------------------------
tj = c.post("/api/connexion", json=dict(email="sara@ex.com", mot_de_passe="webmdp123")).get_json()["jeton"]; TOK[eleve1] = TOK["_defaut"] = tj
r = post("/api/compte/profil", nom="Sara Mze", niveau_utilisateur="3ème", classe_utilisateur="Collège", age="14", sexe="Féminin")
assert r["status"] == "success" and r["compte"]["nom"] == "Sara Mze" and r["compte"]["niveau"] == "3ème" and r["compte"]["age"] == "14"
assert post("/api/compte/profil", nom="Sara", niveau_utilisateur="9ème", classe_utilisateur="Collège")["status"] == "error"
assert get("/api/moi")["compte"]["nom"] == "Sara Mze"

# --- Studio : la page existe (plus de 404) et l'API admin fonctionne -------------------------------
assert c.get("/studio").status_code == 200 and b"OmniMath Studio" in c.get("/studio").data
assert c.get("/api/admin/dump").status_code == 401
d = c.get("/api/admin/dump?app=mathquiz", headers={"X-Admin-Token": "secret"}).get_json()
assert d["status"] == "success" and "joueurs" in d["tables"] and d["stats"]["joueurs"] >= 3 and "mdp_hash" in [x["name"] for x in d["schema"]["joueurs"]]
assert all(row["mdp_hash"] in (None, "", "••••••") for row in d["tables"]["joueurs"]), "les hachages ne sortent jamais"
sq = c.post("/api/admin/sql", json=dict(app="mathquiz", query="SELECT identifiant, nom FROM joueurs LIMIT 2"), headers={"X-Admin-Token": "secret"}).get_json()
assert sq["status"] == "success" and len(sq["rows"]) == 2
assert c.post("/api/admin/sql", json=dict(app="mathquiz", query="DELETE FROM joueurs"), headers={"X-Admin-Token": "secret"}).get_json()["status"] == "error"
assert c.post("/api/admin/sql", json=dict(app="mathquiz", query="SELECT 1; DROP TABLE joueurs", ecriture=True), headers={"X-Admin-Token": "secret"}).get_json()["status"] == "error"
assert c.post("/api/admin/sql", json=dict(app="mathquiz", query="SELECT 1"), headers={}).status_code == 401
assert c.get("/api/admin/dump?app=korastudio", headers={"X-Admin-Token": "secret"}).get_json()["status"] == "success"


# --- défis entre joueurs ---------------------------------------------------------------------------
F._limites.clear()
a1 = compte("Duel A", "duela@ex.com", "Ngazidja"); a2 = compte("Duel B", "duelb@ex.com", "Maore")
TOK["_defaut"] = TOK[a1]
assert post("/api/duel/inviter", cible=a1)["status"] == "error"                       # pas soi-même
assert post("/api/duel/inviter", cible="id000000")["status"] == "error"               # inconnu
r = post("/api/duel/inviter", cible=a2, nb_questions=8); assert r["status"] == "success" and r["invitation"]["sens"] == "envoyee"
assert post("/api/duel/inviter", cible=a2)["status"] == "error"                       # une seule par paire
iid = r["invitation"]["id"]
TOK["_defaut"] = TOK[a2]
b = get("/api/duel/boite"); assert b["a_repondre"] == 1 and b["invitations"][0]["sens"] == "recue" and b["invitations"][0]["code_pin"] == ""
assert post("/api/duel/repondre", id=iid + 99, accepter=True)["status"] == "error"
r = post("/api/duel/repondre", id=iid, accepter=True)
assert r["status"] == "success" and re.fullmatch(r"\d{6}", r["code_pin"]) and r["config"]["nb_questions"] == 8
code_duel = r["code_pin"]
assert post("/api/duel/repondre", id=iid, accepter=True)["status"] == "error"         # déjà traitée
st = get(f"/api/salon/{code_duel}/etat?id={a2}"); assert st["etat"] == "attente" and st["nombre_eleves"] == 2 and st["type"] == "duel"
TOK["_defaut"] = TOK[a1]
b = get("/api/duel/boite"); assert b["invitations"][0]["statut"] == "accepte" and b["invitations"][0]["code_pin"] == code_duel
assert post("/api/salon/" + code_duel + "/lancer", hote_id=a1)["status"] == "success"
# refus et annulation
r = post("/api/duel/inviter", cible=a2); iid2 = r["invitation"]["id"]
assert post("/api/duel/annuler", id=iid2)["status"] == "success"
assert post("/api/duel/annuler", id=iid2)["status"] == "error"
r = post("/api/duel/inviter", cible=a2); iid3 = r["invitation"]["id"]
TOK["_defaut"] = TOK[a2]
assert post("/api/duel/repondre", id=iid3, accepter=False)["status"] == "success"
assert get("/api/duel/boite")["a_repondre"] == 0
# expiration
TOK["_defaut"] = TOK[a1]
r = post("/api/duel/inviter", cible=a2); iid4 = r["invitation"]["id"]
with F.app.app_context():
    F.db().execute("UPDATE invitations_duel SET expire_le=? WHERE id=?", (_t.time() - 1, iid4)); F.db().commit()
TOK["_defaut"] = TOK[a2]
assert post("/api/duel/repondre", id=iid4, accepter=True)["status"] == "error"
assert c.get("/api/duel/boite").status_code == 401                                    # connexion exigée

print("✅ Tous les tests serveur passent (salon classe, anti-triche, stats, recherche, en ligne, admin, suppression)")
