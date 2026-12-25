# -*- coding: utf-8 -*-
"""
defis_serveur.py — partage des solutions de défis : soumission, relecture, trophées de la communauté, « mur des solutions ».

Branchement dans flask_app.py (2 lignes, juste avant `if __name__ == "__main__":`) :

    from defis_serveur import installer
    installer(app, db=db, ok=ok, ko=ko, admin=_admin, limite=_trop_de_requetes, verif=verif_obligatoire)

Cycle de vie d'une solution (colonne `statut`) :
    soumis  -> envoyée par l'élève, visible seulement par lui, en attente de relecture
    verifie -> relue et validée par l'équipe (récompense 15 RP, à réclamer une seule fois)
    retenu  -> mise en avant sur le mur des solutions (récompense 30 RP en plus, une seule fois) ; votes 👍 possibles
    refuse  -> refusée, avec un motif (`note`) visible par l'élève
(« brouillon » et « en attente de connexion » n'existent que dans l'application.)

Routes (jeton Bearer obligatoire, comme toutes les routes non publiques de flask_app) :
    POST /api/defis/soumettre           envoyer une solution (idempotent grâce à `cid`)
    GET  /api/defis/mes_soumissions     mes solutions et leur statut
    POST /api/defis/reclamer            réclamer la récompense d'une solution validée
    GET  /api/defis/mur                 solutions retenues (filtre ?src=&niveau=)
    POST /api/defis/voter               voter / retirer son vote
Administration (en-tête X-Admin-Token) :
    GET  /api/admin/soumissions?statut=soumis
    POST /api/admin/soumissions/<id>    {"statut": "verifie|retenu|refuse|soumis", "note": "motif"}
"""
import json
import re
import time

SCHEMA = """
CREATE TABLE IF NOT EXISTS soumissions(
  id INTEGER PRIMARY KEY AUTOINCREMENT, cid TEXT, identifiant TEXT, src TEXT, titre TEXT, niveau TEXT,
  texte TEXT, etapes_json TEXT, score INTEGER, statut TEXT DEFAULT 'soumis', note TEXT DEFAULT '',
  rec_verifie INTEGER DEFAULT 0, rec_retenu INTEGER DEFAULT 0, cree_le REAL, maj REAL,
  UNIQUE(identifiant, cid));
CREATE INDEX IF NOT EXISTS idx_sou_statut ON soumissions(statut, niveau, src);
CREATE TABLE IF NOT EXISTS votes_solutions(
  soumission_id INTEGER, identifiant TEXT, ts REAL, PRIMARY KEY(soumission_id, identifiant));
"""

NIVEAUX = ("college", "lycee", "univ")
STATUTS = ("soumis", "verifie", "retenu", "refuse")
RE_CID = re.compile(r"^[A-Za-z0-9_-]{6,48}$")
RE_SRC = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
# pas de liens, e-mails ni numéros de téléphone dans un texte public (protection des élèves)
RE_COORDONNEES = re.compile(r"(https?://|www\.|[\w.+-]+@[\w-]+\.[a-z]{2,}|\+?\d[\d .-]{8,}\d)", re.I)
TEXTE_MIN, TEXTE_MAX = 120, 4000
SEUIL_LOGIQUE = 4                       # même seuil que dans l'application (4 critères sur 6)
REC_VERIFIE, REC_RETENU = 15, 30
MAX_PAR_HEURE, MAX_PAR_JOUR = 5, 15

# Les 6 critères de logique : mêmes expressions que dans l'application (le serveur ne croit jamais le score envoyé).
CRITERES = [
    re.compile(r"hypoth|on suppose|supposons|on pose|posons|soit |soient |on consid|on admet|on note", re.I),
    re.compile(r"\b(l|litres?|m|m²|m³|km|mm|kmf|fc|°c|h|heures?|min|minutes?|kg|s)\b|unit[ée]", re.I),
    re.compile(r"th[ée]or[èe]me|formule|identit[ée]|d[ée]riv|int[ée]gr|primitive|syst[èe]me|propri[ée]t[ée]|moyenne|somme|produit|trap[èe]ze|m[ée]thode|mod[èe]le|suite|fonction", re.I),
    None,   # calculs : un chiffre ET un signe =
    re.compile(r"\bcar\b|\bdonc\b|parce que|puisque|ainsi|d'o[ùu]|c'est pourquoi|alors", re.I),
    re.compile(r"conclu|en r[ée]sum[ée]|finalement|la r[ée]ponse|on en d[ée]duit|r[ée]sultat|au final", re.I),
]


def score_logique(texte):
    s = 0
    for i, c in enumerate(CRITERES):
        if c is None:
            s += 1 if (re.search(r"\d", texte) and "=" in texte) else 0
        elif c.search(texte):
            s += 1
    return s


def nettoyer_texte(t):
    t = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f<>]", " ", str(t or ""))
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()[:TEXTE_MAX]


def nettoyer_court(t, maxi):
    return re.sub(r"\s+", " ", re.sub(r"[\x00-\x1f\x7f<>]", " ", str(t or ""))).strip()[:maxi]


def installer(app, db, ok, ko, admin, limite, verif):
    from flask import g, request

    def pret():
        c = db()
        c.executescript(SCHEMA)
        return c

    def corps():
        return request.get_json(silent=True) or {}

    def compte_ok():
        """None si le compte peut partager, sinon une réponse d'erreur (e-mail non vérifié)."""
        r = pret().execute("SELECT nom, email_verifie FROM joueurs WHERE identifiant=?", (g.ident,)).fetchone()
        if not r:
            return ko("compte introuvable", 404)
        if verif() and not r["email_verifie"]:
            return ko("Vérifie ton adresse e-mail avant de partager une solution.", 403)
        return None

    def ligne(r, moi=None):
        return {"id": r["id"], "cid": r["cid"], "src": r["src"], "titre": r["titre"], "niveau": r["niveau"],
                "statut": r["statut"], "note": r["note"] or "", "maj": r["maj"]}

    @app.route("/api/defis/soumettre", methods=["POST"])
    def defis_soumettre():
        e = compte_ok()
        if e:
            return e
        d = corps()
        cid, src, niveau = str(d.get("cid", "")), str(d.get("src", "")), str(d.get("niveau", ""))
        if not RE_CID.match(cid) or not RE_SRC.match(src) or niveau not in NIVEAUX:
            return ko("Solution invalide.")
        c = pret()
        deja = c.execute("SELECT * FROM soumissions WHERE identifiant=? AND cid=?", (g.ident, cid)).fetchone()
        if deja:                                           # renvoi après coupure réseau : pas de doublon
            return ok(id=deja["id"], statut=deja["statut"], deja=True)
        now = time.time()
        if c.execute("SELECT COUNT(*) FROM soumissions WHERE identifiant=? AND cree_le>?", (g.ident, now - 3600)).fetchone()[0] >= MAX_PAR_HEURE \
                or c.execute("SELECT COUNT(*) FROM soumissions WHERE identifiant=? AND cree_le>?", (g.ident, now - 86400)).fetchone()[0] >= MAX_PAR_JOUR:
            return ko("Tu as déjà partagé beaucoup de solutions : réessaie un peu plus tard.", 429)
        texte = nettoyer_texte(d.get("texte"))
        if len(texte) < TEXTE_MIN:
            return ko("Ton explication est trop courte : développe-la (au moins %d caractères)." % TEXTE_MIN)
        if RE_COORDONNEES.search(texte):
            return ko("Retire les liens, e-mails et numéros de téléphone : on ne partage pas de coordonnées personnelles.")
        score = score_logique(texte)
        if score < SEUIL_LOGIQUE:
            return ko("Ton explication est incomplète (%d/6) : ajoute hypothèses, calculs, justification et conclusion." % score)
        etapes = []
        for x in (d.get("etapes") or [])[:12]:
            if isinstance(x, dict):
                etapes.append({"t": nettoyer_court(x.get("t"), 60), "ans": nettoyer_court(x.get("ans"), 80), "iu": int(x.get("iu", 0) or 0) if str(x.get("iu", 0)).lstrip("-").isdigit() else 0})
        cur = c.execute("INSERT INTO soumissions(cid,identifiant,src,titre,niveau,texte,etapes_json,score,statut,cree_le,maj) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                        (cid, g.ident, src, nettoyer_court(d.get("titre"), 80), niveau, texte, json.dumps(etapes, ensure_ascii=False), score, "soumis", now, now))
        c.commit()
        return ok(id=cur.lastrowid, statut="soumis", score=score)

    @app.route("/api/defis/mes_soumissions")
    def defis_mes_soumissions():
        c = pret()
        out = []
        for r in c.execute("SELECT * FROM soumissions WHERE identifiant=? ORDER BY id DESC LIMIT 100", (g.ident,)):
            x = ligne(r)
            x["votes"] = c.execute("SELECT COUNT(*) FROM votes_solutions WHERE soumission_id=?", (r["id"],)).fetchone()[0]
            x["a_reclamer"] = (r["statut"] in ("verifie", "retenu") and not r["rec_verifie"]) or (r["statut"] == "retenu" and not r["rec_retenu"])
            out.append(x)
        return ok(soumissions=out)

    @app.route("/api/defis/reclamer", methods=["POST"])
    def defis_reclamer():
        """Réclamation de la récompense d'une solution vérifiée / retenue.

        v2 (appli récente, `v: 2`) : EN DEUX TEMPS, pour qu'une coupure réseau ne fasse jamais perdre la récompense.
            1. {id, v:2}                  -> {rp, cle}   le serveur dit ce qui est dû, SANS rien marquer
            2. {id, v:2, confirme: cle}   -> {ok}        l'appli a crédité les RP : on marque « pris » (idempotent)
           `cle` = « <id>:v », « <id>:r » ou « <id>:vr » (vérifiée / retenue) : elle dit quels paliers ont été payés.
        Ancienne appli (pas de `v`) : comportement d'avant (le drapeau est écrit avant la réponse)."""
        d = corps()
        try:
            sid = int(d.get("id"))
        except (TypeError, ValueError):
            return ko("Solution invalide.")
        c = pret()
        r = c.execute("SELECT * FROM soumissions WHERE id=? AND identifiant=?", (sid, g.ident)).fetchone()
        if not r:
            return ko("Solution introuvable.", 404)
        du_v = r["statut"] in ("verifie", "retenu") and not r["rec_verifie"]
        du_r = r["statut"] == "retenu" and not r["rec_retenu"]
        if int(d.get("v") or 1) < 2:
            rp = 0
            if du_v:
                rp += REC_VERIFIE
                c.execute("UPDATE soumissions SET rec_verifie=1 WHERE id=?", (sid,))
            if du_r:
                rp += REC_RETENU
                c.execute("UPDATE soumissions SET rec_retenu=1 WHERE id=?", (sid,))
            c.commit()
            return ok(rp=rp, statut=r["statut"])
        confirme = str(d.get("confirme") or "")
        if confirme:
            m = re.match(r"^%d:([vr]{1,2})$" % sid, confirme)
            if not m:
                return ko("Confirmation invalide.")
            if "v" in m.group(1) and r["statut"] in ("verifie", "retenu"):
                c.execute("UPDATE soumissions SET rec_verifie=1 WHERE id=?", (sid,))
            if "r" in m.group(1) and r["statut"] == "retenu":
                c.execute("UPDATE soumissions SET rec_retenu=1 WHERE id=?", (sid,))
            c.commit()
            return ok(confirme=confirme, statut=r["statut"])
        cle = "%d:%s%s" % (sid, "v" if du_v else "", "r" if du_r else "")
        return ok(rp=(REC_VERIFIE if du_v else 0) + (REC_RETENU if du_r else 0), statut=r["statut"], cle=cle if (du_v or du_r) else "")

    @app.route("/api/defis/mur")
    def defis_mur():
        c = pret()
        req = ["statut='retenu'"]
        par = []
        if request.args.get("niveau") in NIVEAUX:
            req.append("s.niveau=?")
            par.append(request.args["niveau"])
        if RE_SRC.match(request.args.get("src", "")):
            req.append("s.src=?")
            par.append(request.args["src"])
        rows = c.execute("SELECT s.*, j.nom AS auteur, (SELECT COUNT(*) FROM votes_solutions v WHERE v.soumission_id=s.id) AS votes, "
                         "(SELECT COUNT(*) FROM votes_solutions v WHERE v.soumission_id=s.id AND v.identifiant=?) AS moi "
                         "FROM soumissions s LEFT JOIN joueurs j ON j.identifiant=s.identifiant WHERE " + " AND ".join(req) +
                         " ORDER BY votes DESC, s.maj DESC LIMIT 40", [g.ident] + par).fetchall()
        return ok(solutions=[{"id": r["id"], "src": r["src"], "titre": r["titre"], "niveau": r["niveau"], "texte": r["texte"],
                              "auteur": (r["auteur"] or "Élève")[:40], "votes": r["votes"], "moi": bool(r["moi"]),
                              "mien": r["identifiant"] == g.ident} for r in rows])

    @app.route("/api/defis/voter", methods=["POST"])
    def defis_voter():
        if limite("vote:" + g.ident, 30):
            return ko("Doucement ! Réessaie dans une minute.", 429)
        try:
            sid = int(corps().get("id"))
        except (TypeError, ValueError):
            return ko("Solution invalide.")
        c = pret()
        r = c.execute("SELECT identifiant, statut FROM soumissions WHERE id=?", (sid,)).fetchone()
        if not r or r["statut"] != "retenu":
            return ko("Cette solution n'est pas sur le mur.", 404)
        if r["identifiant"] == g.ident:
            return ko("Tu ne peux pas voter pour ta propre solution.")
        if c.execute("SELECT 1 FROM votes_solutions WHERE soumission_id=? AND identifiant=?", (sid, g.ident)).fetchone():
            c.execute("DELETE FROM votes_solutions WHERE soumission_id=? AND identifiant=?", (sid, g.ident))
            moi = False
        else:
            c.execute("INSERT INTO votes_solutions(soumission_id,identifiant,ts) VALUES(?,?,?)", (sid, g.ident, time.time()))
            moi = True
        c.commit()
        return ok(votes=c.execute("SELECT COUNT(*) FROM votes_solutions WHERE soumission_id=?", (sid,)).fetchone()[0], moi=moi)

    # ------------------------------------------------------------------ administration
    @app.route("/api/admin/soumissions")
    def admin_soumissions():
        e = admin()
        if e:
            return e
        statut = request.args.get("statut", "soumis")
        c = pret()
        rows = c.execute("SELECT s.*, j.nom AS auteur FROM soumissions s LEFT JOIN joueurs j ON j.identifiant=s.identifiant "
                         "WHERE s.statut=? ORDER BY s.id LIMIT 200", (statut,)).fetchall()
        return ok(soumissions=[{**ligne(r), "auteur": r["auteur"], "identifiant": r["identifiant"], "score": r["score"], "texte": r["texte"],
                                "etapes": json.loads(r["etapes_json"] or "[]")} for r in rows])

    @app.route("/api/admin/soumissions/<int:sid>", methods=["POST"])
    def admin_soumission_statut(sid):
        e = admin()
        if e:
            return e
        d = corps()
        statut = str(d.get("statut", ""))
        if statut not in STATUTS:
            return ko("statut invalide")
        c = pret()
        if not c.execute("SELECT 1 FROM soumissions WHERE id=?", (sid,)).fetchone():
            return ko("introuvable", 404)
        c.execute("UPDATE soumissions SET statut=?, note=?, maj=? WHERE id=?", (statut, nettoyer_court(d.get("note"), 300), time.time(), sid))
        c.commit()
        return ok(id=sid, statut=statut)
