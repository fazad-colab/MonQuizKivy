# -*- coding: utf-8 -*-
"""
boite_serveur.py — boîte de messagerie (avis, système, retours d'information) ENTIÈREMENT stockée dans mathquiz.db.

Pourquoi : l'ancienne route /api/avis recevait un appel par avis et tenait une table à part. Ici l'application fait AU PLUS
un appel groupé (`/api/boite/sync`) à l'ouverture de l'écran « Avis » et toutes les 10 minutes en arrière-plan : elle envoie
d'un coup ses messages en attente et récupère d'un coup les nouveautés. Tout est dans la base SQLite du serveur.

Branchement dans flask_app.py (juste avant `if __name__ == "__main__":`, après l'installation de defis_serveur) :

    from boite_serveur import installer as _installer_boite
    _installer_boite(app, db=db, ok=ok, ko=ko, admin=_admin, limite=_trop_de_requetes)

Tables : messages, groupes, pieces (photos jointes, 3 max par message, 300 Ko chacune).

Routes joueur (jeton Bearer) :
    POST /api/boite/sync     {dernier_id, envoyes:[{cid, categorie, texte, contexte, pieces:[{mime,b64}]}]}
                             -> {messages:[...], mes_statuts:{cid:{statut,reponse}}, dernier_id}
    POST /api/boite/recompense {cid}   -> le joueur confirme qu'il a bien reçu sa récompense (elle n'est jamais redonnée)
Récompenses : une proposition (« solution », « bug », « erreur », « manque ») VALIDÉE par l'administrateur rapporte des RP au joueur
(valeurs par défaut dans RECOMPENSES_DEFAUT, modifiables à chaque validation avec le champ `rp`). Le montant attend dans `rec_rp` tant que le
joueur ne l'a pas confirmé : une coupure réseau au mauvais moment ne fait donc jamais perdre la récompense.
Routes administrateur (en-tête X-Admin-Token) :
    GET  /api/admin/boite?categorie=&statut=&q=&limite=      messages reçus des joueurs (+ compteur de non traités)
    GET  /api/admin/boite/utilisateur?id=                     TOUT sur un joueur : profil, stats, défis, fil de discussion
    POST /api/admin/boite/ecrire    {cible_type: tous|joueur|groupe, cible, categorie, titre, corps, parent_id}
    POST /api/admin/boite/statut    {id, statut: valide|refuse|traite|lu, reponse, rp?}   (écrit aussi à l'élève ; rp = récompense en RP)
    GET/POST /api/admin/boite/groupes   {nom, membres:[ids], supprimer}
    GET  /api/admin/boite/piece/<id>                         photo jointe
"""
import base64
import json
import time

SCHEMA = """
CREATE TABLE IF NOT EXISTS messages(
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, expediteur TEXT, cible_type TEXT, cible TEXT,
  categorie TEXT, titre TEXT, corps TEXT, contexte TEXT DEFAULT '', cid TEXT DEFAULT '',
  statut TEXT DEFAULT 'nouveau', reponse TEXT DEFAULT '', parent_id INTEGER DEFAULT 0, maj REAL);
CREATE INDEX IF NOT EXISTS idx_m_cible ON messages(cible_type, cible, id);
CREATE INDEX IF NOT EXISTS idx_m_exp ON messages(expediteur, cid);
CREATE TABLE IF NOT EXISTS groupes(nom TEXT PRIMARY KEY, membres_json TEXT DEFAULT '[]', maj REAL);
CREATE TABLE IF NOT EXISTS pieces(id INTEGER PRIMARY KEY AUTOINCREMENT, message_id INTEGER, mime TEXT, donnees BLOB);
CREATE INDEX IF NOT EXISTS idx_p_msg ON pieces(message_id);
"""
CATEGORIES_JOUEUR = {"bug", "erreur", "manque", "message", "solution", "avis", "doute"}
CATEGORIES_ADMIN = {"annonce", "systeme", "maj", "a_venir", "reponse", "retour"}
STATUTS = {"nouveau", "lu", "valide", "refuse", "traite"}
MAX_PIECE = 300 * 1024
RECOMPENSES_DEFAUT = {"solution": 20, "bug": 10, "erreur": 10, "manque": 5}      # RP donnés quand l'administrateur VALIDE la proposition
RECOMPENSE_MAX = 200


def installer(app, db, ok, ko, admin, limite):
    from flask import g, request, Response

    def pret():
        c = db()
        if not getattr(g, "_boite_ok", False):
            c.executescript(SCHEMA)
            for col in ("rec_rp INTEGER DEFAULT 0", "rec_pris INTEGER DEFAULT 0"):          # migration d'une base créée avant les récompenses
                try:
                    c.execute("ALTER TABLE messages ADD COLUMN " + col)
                except Exception:
                    pass
            # reprise des anciens avis (table `avis`) : une seule fois
            try:
                if c.execute("SELECT COUNT(*) FROM messages").fetchone()[0] == 0:
                    for r in c.execute("SELECT ts,json FROM avis ORDER BY id").fetchall():
                        try:
                            d = json.loads(r["json"])
                        except Exception:
                            d = {"msg": r["json"]}
                        c.execute("INSERT INTO messages(ts,expediteur,cible_type,cible,categorie,titre,corps,maj) VALUES(?,?,?,?,?,?,?,?)",
                                  (r["ts"], str(d.get("user", "ancien"))[:60], "admin", "", "avis", "Avis (ancien format)", str(d.get("msg", ""))[:5000], r["ts"]))
            except Exception:
                pass
            c.commit()
            g._boite_ok = True
        return c

    def ligne(r):
        return {k: r[k] for k in ("id", "ts", "expediteur", "cible_type", "cible", "categorie", "titre", "corps", "statut", "reponse", "parent_id", "cid")}

    def groupes_de(c, ident):
        out = []
        for r in c.execute("SELECT nom, membres_json FROM groupes"):
            try:
                if ident in json.loads(r["membres_json"] or "[]"):
                    out.append(r["nom"])
            except Exception:
                pass
        return out

    # ------------------------------------------------------------------ joueur : UNE seule route groupée
    @app.route("/api/boite/sync", methods=["POST"])
    def boite_sync():
        ident = getattr(g, "ident", None)
        if not ident:
            return ko("connexion requise", 401)
        if limite("boite:" + ident, 6):
            return ko("Trop de synchronisations, patiente une minute.", 429)
        d = request.get_json(silent=True) or {}
        c = pret()
        now = time.time()
        for m in (d.get("envoyes") or [])[:10]:
            cid = str(m.get("cid", ""))[:40]
            cat = m.get("categorie") if m.get("categorie") in CATEGORIES_JOUEUR else "message"
            texte = str(m.get("texte", ""))[:4000]
            if not texte.strip():
                continue
            if cid and c.execute("SELECT 1 FROM messages WHERE expediteur=? AND cid=?", (ident, cid)).fetchone():
                continue                                        # déjà reçu (réémission après coupure réseau)
            cur = c.execute("INSERT INTO messages(ts,expediteur,cible_type,cible,categorie,titre,corps,contexte,cid,statut,maj) "
                            "VALUES(?,?,?,?,?,?,?,?,?,?,?)", (now, ident, "admin", "", cat, str(m.get("titre", ""))[:120], texte,
                                                              str(m.get("contexte", ""))[:1500], cid, "nouveau", now))
            for p in (m.get("pieces") or [])[:3]:
                try:
                    raw = base64.b64decode(p.get("b64", ""), validate=False)
                except Exception:
                    continue
                if 0 < len(raw) <= MAX_PIECE and str(p.get("mime", "")).startswith("image/"):
                    c.execute("INSERT INTO pieces(message_id,mime,donnees) VALUES(?,?,?)", (cur.lastrowid, p["mime"][:40], raw))
        c.commit()
        dernier = int(d.get("dernier_id") or 0)
        grp = groupes_de(c, ident)
        req = "SELECT * FROM messages WHERE id>? AND expediteur<>? AND (cible_type='tous' OR (cible_type='joueur' AND cible=?)"
        args = [dernier, ident, ident]
        if grp:
            req += " OR (cible_type='groupe' AND cible IN (%s))" % ",".join("?" * len(grp))
            args += grp
        req += ") ORDER BY id LIMIT 100"
        msgs = [ligne(r) for r in c.execute(req, args)]
        # statuts / réponses de MES messages (validé, refusé, traité…)
        since = float(d.get("depuis") or 0)
        mes = {r["cid"]: {"statut": r["statut"], "reponse": r["reponse"], "rp": (r["rec_rp"] or 0) if not r["rec_pris"] else 0} for r in c.execute(
            "SELECT cid,statut,reponse,rec_rp,rec_pris FROM messages WHERE expediteur=? AND cid<>'' AND (maj>? OR (rec_rp>0 AND rec_pris=0))", (ident, since))}
        return ok(messages=msgs, mes_statuts=mes, dernier_id=max([dernier] + [m["id"] for m in msgs]), maintenant=now)

    @app.route("/api/boite/recompense", methods=["POST"])
    def boite_recompense():
        """Le joueur a crédité la récompense : on la marque prise (idempotent : un deuxième appel ne change rien)."""
        ident = getattr(g, "ident", None)
        if not ident:
            return ko("connexion requise", 401)
        cid = str((request.get_json(silent=True) or {}).get("cid", ""))[:40]
        c = pret()
        r = c.execute("SELECT id, rec_rp FROM messages WHERE expediteur=? AND cid=?", (ident, cid)).fetchone()
        if not r:
            return ko("message introuvable", 404)
        c.execute("UPDATE messages SET rec_pris=1 WHERE id=?", (r["id"],))
        c.commit()
        return ok(rp=r["rec_rp"] or 0)

    # ------------------------------------------------------------------ administrateur
    @app.route("/api/admin/boite")
    def boite_admin_liste():
        e = admin()
        if e:
            return e
        c = pret()
        cat, st, q = request.args.get("categorie", ""), request.args.get("statut", ""), request.args.get("q", "").strip()
        lim = min(int(request.args.get("limite", 200) or 200), 1000)
        req, args = "SELECT * FROM messages WHERE cible_type='admin'", []
        if cat:
            req += " AND categorie=?"; args.append(cat)
        if st:
            req += " AND statut=?"; args.append(st)
        if q:
            req += " AND (corps LIKE ? OR titre LIKE ? OR expediteur LIKE ?)"; args += ["%" + q + "%"] * 3
        req += " ORDER BY id DESC LIMIT ?"
        args.append(lim)
        rows = []
        for r in c.execute(req, args):
            x = ligne(r)
            x["contexte"] = r["contexte"]
            x["rec_rp"], x["rec_pris"] = r["rec_rp"] or 0, r["rec_pris"] or 0
            x["pieces"] = [p["id"] for p in c.execute("SELECT id FROM pieces WHERE message_id=?", (r["id"],))]
            nom = c.execute("SELECT nom, classe FROM joueurs WHERE identifiant=?", (r["expediteur"],)).fetchone()
            x["nom"], x["classe"] = (nom["nom"], nom["classe"]) if nom else ("", "")
            rows.append(x)
        nb = c.execute("SELECT COUNT(*) FROM messages WHERE cible_type='admin' AND statut='nouveau'").fetchone()[0]
        return ok(messages=rows, non_traites=nb)

    @app.route("/api/admin/boite/utilisateur")
    def boite_admin_utilisateur():
        e = admin()
        if e:
            return e
        c = pret()
        ident = request.args.get("id", "").strip()
        j = c.execute("SELECT * FROM joueurs WHERE identifiant=?", (ident,)).fetchone()
        if not j:
            return ko("joueur inconnu", 404)
        profil = {k: j[k] for k in j.keys() if k not in ("mdp_hash",)}
        out = {"profil": profil}
        try:
            out["stats"] = json.loads(j["stats_json"] or "{}")
        except Exception:
            out["stats"] = {}
        sp = c.execute("SELECT json FROM site_profils WHERE identifiant=?", (ident,)).fetchone()
        out["site"] = json.loads(sp["json"]) if sp else {}
        try:
            out["defis"] = [dict(r) for r in c.execute("SELECT * FROM defis_soumissions WHERE identifiant=? ORDER BY id DESC LIMIT 100", (ident,))]
        except Exception:
            out["defis"] = []
        out["groupes"] = groupes_de(c, ident)
        out["fil"] = [ligne(r) for r in c.execute(
            "SELECT * FROM messages WHERE expediteur=? OR (cible_type='joueur' AND cible=?) ORDER BY id DESC LIMIT 300", (ident, ident))]
        return ok(**out)

    @app.route("/api/admin/boite/ecrire", methods=["POST"])
    def boite_admin_ecrire():
        e = admin()
        if e:
            return e
        d = request.get_json(silent=True) or {}
        ct = d.get("cible_type")
        if ct not in ("tous", "joueur", "groupe"):
            return ko("cible_type : tous, joueur ou groupe")
        cible = str(d.get("cible", "")).strip()
        if ct != "tous" and not cible:
            return ko("cible manquante")
        corps = str(d.get("corps", "")).strip()
        if not corps:
            return ko("message vide")
        cat = d.get("categorie") if d.get("categorie") in CATEGORIES_ADMIN else "annonce"
        c = pret()
        now = time.time()
        cur = c.execute("INSERT INTO messages(ts,expediteur,cible_type,cible,categorie,titre,corps,parent_id,statut,maj) VALUES(?,?,?,?,?,?,?,?,?,?)",
                        (now, "admin", ct, cible, cat, str(d.get("titre", ""))[:120], corps[:6000], int(d.get("parent_id") or 0), "nouveau", now))
        c.commit()
        return ok(id=cur.lastrowid)

    @app.route("/api/admin/boite/statut", methods=["POST"])
    def boite_admin_statut():
        e = admin()
        if e:
            return e
        d = request.get_json(silent=True) or {}
        st = d.get("statut")
        if st not in STATUTS:
            return ko("statut invalide")
        c = pret()
        r = c.execute("SELECT * FROM messages WHERE id=?", (int(d.get("id") or 0),)).fetchone()
        if not r:
            return ko("message introuvable", 404)
        rep = str(d.get("reponse", ""))[:2000]
        now = time.time()
        # récompense : seulement à la VALIDATION d'un message de joueur, une seule fois (jamais réduite après que le joueur l'a prise)
        rp = 0
        if st == "valide" and r["expediteur"] not in ("admin", "") and r["cible_type"] == "admin" and not (r["rec_pris"] or 0):
            try:
                rp = int(d["rp"]) if d.get("rp") not in (None, "") else RECOMPENSES_DEFAUT.get(r["categorie"], 0)
            except (TypeError, ValueError):
                rp = RECOMPENSES_DEFAUT.get(r["categorie"], 0)
            rp = max(0, min(RECOMPENSE_MAX, rp))
            c.execute("UPDATE messages SET rec_rp=? WHERE id=?", (rp, r["id"]))
        c.execute("UPDATE messages SET statut=?, reponse=?, maj=? WHERE id=?", (st, rep, now, r["id"]))
        if (rep.strip() or rp) and r["expediteur"] not in ("admin", ""):
            titre = {"valide": "✅ Ta proposition a été validée", "refuse": "❌ Ta proposition n'a pas été retenue"}.get(st, "Réponse du développeur")
            corps = rep.strip() + (("\n\n🎁 Récompense : +%d RP" % rp) if rp else "")
            c.execute("INSERT INTO messages(ts,expediteur,cible_type,cible,categorie,titre,corps,parent_id,statut,maj) VALUES(?,?,?,?,?,?,?,?,?,?)",
                      (now, "admin", "joueur", r["expediteur"], "reponse", titre, corps.strip(), r["id"], "nouveau", now))
        c.commit()
        return ok(rp=rp)

    @app.route("/api/admin/boite/groupes", methods=["GET", "POST"])
    def boite_admin_groupes():
        e = admin()
        if e:
            return e
        c = pret()
        if request.method == "POST":
            d = request.get_json(silent=True) or {}
            nom = str(d.get("nom", "")).strip()[:40]
            if not nom:
                return ko("nom manquant")
            if d.get("supprimer"):
                c.execute("DELETE FROM groupes WHERE nom=?", (nom,))
            else:
                mem = [str(x) for x in (d.get("membres") or [])][:5000]
                c.execute("INSERT INTO groupes(nom,membres_json,maj) VALUES(?,?,?) ON CONFLICT(nom) DO UPDATE SET membres_json=excluded.membres_json, maj=excluded.maj",
                          (nom, json.dumps(mem), time.time()))
            c.commit()
        return ok(groupes=[{"nom": r["nom"], "membres": json.loads(r["membres_json"] or "[]")} for r in c.execute("SELECT * FROM groupes ORDER BY nom")])

    @app.route("/api/admin/boite/piece/<int:pid>")
    def boite_admin_piece(pid):
        e = admin()
        if e:
            return e
        r = pret().execute("SELECT mime, donnees FROM pieces WHERE id=?", (pid,)).fetchone()
        if not r:
            return ko("introuvable", 404)
        return Response(r["donnees"], mimetype=r["mime"])

    return app
