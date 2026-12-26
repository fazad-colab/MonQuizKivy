# -*- coding: utf-8 -*-
"""
duels_serveur.py — défier un joueur depuis le site ou l'application

Parcours
--------
  1. A (site ou appli) envoie une invitation à B                 POST /api/duel/inviter   {cible, nb_questions?}
  2. B voit l'invitation sur le site ET dans l'application       GET  /api/duel/boite
  3. B accepte ou refuse                                         POST /api/duel/repondre  {id, accepter}
     -> si accepté : le serveur crée la salle de duel (A = hôte qui lance, B = joueur) et renvoie le code à 6 chiffres
  4. A et B ouvrent l'application : elle rejoint la salle toute seule ; A lance la partie. (Les questions ne sont jamais jouées sur le site.)
  5. A peut annuler tant que B n'a pas répondu                   POST /api/duel/annuler  {id}

Règles : 5 invitations en attente au maximum par joueur, 1 seule par paire, 20 invitations par heure, expiration au bout de 15 minutes.
"""
import time

DUREE_INVITATION = 15 * 60
MAX_EN_ATTENTE = 5
MAX_PAR_HEURE = 20

SCHEMA = """
CREATE TABLE IF NOT EXISTS invitations_duel(
  id INTEGER PRIMARY KEY AUTOINCREMENT, de_id TEXT, a_id TEXT, classe TEXT, nb_questions INTEGER DEFAULT 10,
  statut TEXT DEFAULT 'attente', salon_code TEXT DEFAULT '', cree_le REAL, expire_le REAL, maj REAL);
CREATE INDEX IF NOT EXISTS idx_inv_a ON invitations_duel(a_id, statut);
CREATE INDEX IF NOT EXISTS idx_inv_de ON invitations_duel(de_id, statut);
"""


def installer(app, o):
    """o : db, ok, ko, limite, RE_ID, CLASSES, creer_salon(hote_id, hote_nom, type_, cfg) -> (code, cfg), grade(points)."""
    from flask import g, request

    def pret():
        c = o.db()
        if not getattr(g, "_duel_ok", False):
            c.executescript(SCHEMA)
            g._duel_ok = True
        return c

    def nettoyer(c):
        now = time.time()
        c.execute("UPDATE invitations_duel SET statut='expire', maj=? WHERE statut='attente' AND expire_le<?", (now, now))
        c.execute("DELETE FROM invitations_duel WHERE cree_le<?", (now - 3 * 86400,))
        c.commit()

    EQUIV = {"1ère": "1ére", "1ère année": "1ére année", "2ème année": "2éme année", "3ème année": "2éme année"}

    def classe_de(r):
        niv = EQUIV.get((r["niveau"] or "").strip(), (r["niveau"] or "").strip())
        return niv if niv in o.CLASSES else "3ème"

    def carte(c, row, moi):
        autre_id = row["a_id"] if row["de_id"] == moi else row["de_id"]
        j = c.execute("SELECT nom, points_rang, derniere_connexion FROM joueurs WHERE identifiant=?", (autre_id,)).fetchone()
        return {"id": row["id"], "sens": "envoyee" if row["de_id"] == moi else "recue", "joueur_id": autre_id,
                "joueur_nom": j["nom"] if j else "Joueur supprimé", "grade": o.grade(j["points_rang"]) if j else "",
                "en_ligne": bool(j and j["derniere_connexion"] and time.time() - j["derniere_connexion"] < 90),
                "statut": row["statut"], "classe": row["classe"], "nb_questions": row["nb_questions"],
                "code_pin": row["salon_code"] if row["statut"] == "accepte" else "", "expire_dans": max(0, int(row["expire_le"] - time.time())),
                "cree_le": row["cree_le"]}

    @app.route("/api/duel/inviter", methods=["POST"])
    def duel_inviter():
        moi = g.ident
        if o.limite("duelinv:" + moi, 10):
            return o.ko("Trop d'invitations, patiente une minute.", 429)
        d = request.get_json(silent=True) or {}
        cible = str(d.get("cible", "")).strip().lower()
        if not o.RE_ID.match(cible):
            return o.ko("Identifiant du joueur invalide.")
        if cible == moi:
            return o.ko("Tu ne peux pas te défier toi-même.")
        c = pret()
        nettoyer(c)
        adv = c.execute("SELECT * FROM joueurs WHERE identifiant=?", (cible,)).fetchone()
        lui = c.execute("SELECT * FROM joueurs WHERE identifiant=?", (moi,)).fetchone()
        if not adv or not lui:
            return o.ko("Joueur introuvable.", 404)
        now = time.time()
        if c.execute("SELECT COUNT(*) FROM invitations_duel WHERE de_id=? AND cree_le>?", (moi, now - 3600)).fetchone()[0] >= MAX_PAR_HEURE:
            return o.ko("Limite d'invitations atteinte pour cette heure.", 429)
        if c.execute("SELECT COUNT(*) FROM invitations_duel WHERE de_id=? AND statut='attente'", (moi,)).fetchone()[0] >= MAX_EN_ATTENTE:
            return o.ko("Tu as déjà %d invitations en attente : attends une réponse ou annule-en une." % MAX_EN_ATTENTE)
        if c.execute("SELECT 1 FROM invitations_duel WHERE statut='attente' AND ((de_id=? AND a_id=?) OR (de_id=? AND a_id=?))",
                     (moi, cible, cible, moi)).fetchone():
            return o.ko("Une invitation est déjà en attente avec ce joueur.")
        try:
            nb = max(5, min(int(d.get("nb_questions", 10)), 20))
        except (TypeError, ValueError):
            nb = 10
        cur = c.execute("INSERT INTO invitations_duel(de_id,a_id,classe,nb_questions,statut,cree_le,expire_le,maj) VALUES(?,?,?,?,?,?,?,?)",
                        (moi, cible, classe_de(lui), nb, "attente", now, now + DUREE_INVITATION, now))
        c.commit()
        row = c.execute("SELECT * FROM invitations_duel WHERE id=?", (cur.lastrowid,)).fetchone()
        return o.ok(invitation=carte(c, row, moi), message="Invitation envoyée à %s." % adv["nom"])

    @app.route("/api/duel/boite")
    def duel_boite():
        moi = g.ident
        c = pret()
        nettoyer(c)
        now = time.time()
        rows = c.execute("SELECT * FROM invitations_duel WHERE (a_id=? OR de_id=?) AND (statut='attente' OR maj>?) ORDER BY id DESC LIMIT 30",
                         (moi, moi, now - 3600)).fetchall()
        cartes = [carte(c, r, moi) for r in rows]
        return o.ok(invitations=cartes, a_repondre=sum(1 for x in cartes if x["sens"] == "recue" and x["statut"] == "attente"))

    @app.route("/api/duel/repondre", methods=["POST"])
    def duel_repondre():
        moi = g.ident
        d = request.get_json(silent=True) or {}
        c = pret()
        nettoyer(c)
        try:
            iid = int(d.get("id"))
        except (TypeError, ValueError):
            return o.ko("Invitation invalide.")
        row = c.execute("SELECT * FROM invitations_duel WHERE id=? AND a_id=?", (iid, moi)).fetchone()
        if not row:
            return o.ko("Invitation introuvable.", 404)
        if row["statut"] != "attente":
            return o.ko("Cette invitation n'est plus valable.", 410)
        now = time.time()
        if not d.get("accepter"):
            c.execute("UPDATE invitations_duel SET statut='refuse', maj=? WHERE id=?", (now, iid))
            c.commit()
            return o.ok(message="Invitation refusée.")
        hote = c.execute("SELECT * FROM joueurs WHERE identifiant=?", (row["de_id"],)).fetchone()
        moi_r = c.execute("SELECT * FROM joueurs WHERE identifiant=?", (moi,)).fetchone()
        if not hote:
            return o.ko("Le joueur qui t'a défié n'existe plus.", 404)
        code, cfg = o.creer_salon(row["de_id"], hote["nom"], "duel", {"classe": row["classe"], "nb_questions": row["nb_questions"],
                                                                      "temps_par_question": 30, "avance": "auto", "titre": "Duel"})
        c.execute("INSERT OR REPLACE INTO participants(code,identifiant,nom,score,joint_le) VALUES(?,?,?,0,?)", (code, moi, moi_r["nom"] or "", now))
        c.execute("UPDATE invitations_duel SET statut='accepte', salon_code=?, maj=?, expire_le=? WHERE id=?", (code, now, now + 3600, iid))
        c.commit()
        return o.ok(message="Défi accepté !", code_pin=code, config=cfg, hote=hote["nom"])

    @app.route("/api/duel/annuler", methods=["POST"])
    def duel_annuler():
        moi = g.ident
        try:
            iid = int((request.get_json(silent=True) or {}).get("id"))
        except (TypeError, ValueError):
            return o.ko("Invitation invalide.")
        c = pret()
        cur = c.execute("UPDATE invitations_duel SET statut='annule', maj=? WHERE id=? AND de_id=? AND statut='attente'", (time.time(), iid, moi))
        c.commit()
        return o.ok() if cur.rowcount else o.ko("Invitation introuvable ou déjà traitée.", 404)
