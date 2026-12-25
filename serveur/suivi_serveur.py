# -*- coding: utf-8 -*-
"""
suivi_serveur.py — synchronisation du suivi des défis (atelier.json) et état des notifications.

Pourquoi : jusqu'ici le serveur ne gardait que le profil de base. La progression des défis (série, trophées, défis en cours et
terminés, carnets) ne vivait que dans le téléphone : réinstallation ou changement d'appareil = tout perdu, et le serveur ne
pouvait rien en dire à l'administrateur. Ici, chaque appareil envoie son état, le serveur le FUSIONNE avec ce qu'il connaît
(la progression ne recule jamais, voir suivi_fusion.py) et renvoie le résultat. Les deux côtés convergent toujours.

Branchement dans flask_app.py (après l'installation de duels_serveur, avant `if __name__ == "__main__":`) :

    from suivi_serveur import installer as _installer_suivi
    _installer_suivi(app, db=db, ok=ok, ko=ko, admin=_admin, limite=_trop_de_requetes)

Table : suivi_joueurs (un état fusionné et compressé par joueur ; quelques chiffres clés en clair pour l'administration).

Routes joueur (jeton Bearer, comme toutes les routes /api) :
    POST /api/suivi/sync   {etat_gz, appareil}  -> {maj, inchange:true}  ou  {maj, etat_gz}  (si le serveur apporte du nouveau)
    GET  /api/suivi/lire                         -> {etat_gz|null, maj}     (restauration après réinstallation)
    GET  /api/notifs/etat?msg=<dernier id vu>&votes=<horodatage vu>
                                                 -> tout ce qui mérite une notification, en UN appel léger :
                                                    duels reçus, nouveaux messages, nouveaux 👍, solutions vérifiées/retenues/refusées
Routes administrateur (en-tête X-Admin-Token) :
    GET  /api/admin/suivi[?id=]                  résumé du suivi des joueurs (série, flashs, étapes, trophées, dernier jour actif)
"""
import base64
import gzip
import json
import sqlite3
import time

import suivi_fusion as F

SCHEMA = """
CREATE TABLE IF NOT EXISTS suivi_joueurs(
  identifiant TEXT PRIMARY KEY, etat BLOB NOT NULL, maj REAL NOT NULL, appareil TEXT DEFAULT '',
  nflash INTEGER DEFAULT 0, netapes INTEGER DEFAULT 0, nfin INTEGER DEFAULT 0, nbadges INTEGER DEFAULT 0,
  dernier_jour TEXT DEFAULT '', octets INTEGER DEFAULT 0);
"""


def installer(app, db, ok, ko, admin, limite):
    from flask import g, request

    def pret():
        c = db()
        if not getattr(g, "_suivi_ok", False):
            c.executescript(SCHEMA)
            g._suivi_ok = True
        return c

    def lire(c, ident):
        r = c.execute("SELECT etat, maj FROM suivi_joueurs WHERE identifiant=?", (ident,)).fetchone()
        if not r:
            return None, 0.0
        try:
            return F.decompresser(base64.b64encode(r["etat"]).decode("ascii")), float(r["maj"])
        except ValueError:
            return None, float(r["maj"])

    # ------------------------------------------------------------------ synchronisation
    @app.route("/api/suivi/sync", methods=["POST"])
    def suivi_sync():
        ident = g.ident
        if limite("suivi:" + ident, 20):
            return ko("Trop de synchronisations, patiente une minute.", 429)
        d = request.get_json(silent=True) or {}
        try:
            recu = F.assainir(F.decompresser(str(d.get("etat_gz", ""))))
        except ValueError as e:
            return ko(str(e), 400)
        err = F.forme_valide(recu)
        if err:
            return ko(err, 400)
        c = pret()
        stocke, _ = lire(c, ident)
        fusion = F.fusionner(recu, stocke) if stocke else F.fusionner(recu, {})
        # le serveur apporte-t-il quelque chose que l'appareil n'a pas ? (on compare à la version « normalisée » de ce qu'il a envoyé)
        apport = F.canon(fusion) != F.canon(F.fusionner(recu, {}))
        brut = gzip.compress(F.canon(fusion).encode("utf-8"), 6)
        r = F.resume(fusion)
        now = time.time()
        c.execute("INSERT INTO suivi_joueurs(identifiant,etat,maj,appareil,nflash,netapes,nfin,nbadges,dernier_jour,octets) VALUES(?,?,?,?,?,?,?,?,?,?) "
                  "ON CONFLICT(identifiant) DO UPDATE SET etat=excluded.etat, maj=excluded.maj, appareil=excluded.appareil, nflash=excluded.nflash, "
                  "netapes=excluded.netapes, nfin=excluded.nfin, nbadges=excluded.nbadges, dernier_jour=excluded.dernier_jour, octets=excluded.octets",
                  (ident, brut, now, str(d.get("appareil", ""))[:40], r["nflash"], r["netapes"], r["nfin"], r["nbadges"], r["dernier_jour"], len(brut)))
        c.commit()
        if apport:
            return ok(maj=now, etat_gz=F.compresser(fusion))
        return ok(maj=now, inchange=True)

    @app.route("/api/suivi/lire")
    def suivi_lire():
        c = pret()
        etat, maj = lire(c, g.ident)
        return ok(maj=maj, etat_gz=F.compresser(etat) if etat else None)

    # ------------------------------------------------------------------ notifications : un seul appel léger
    def requete(c, sql, args=()):
        """Une table peut ne pas exister encore (fonction jamais utilisée) : on répond « rien » plutôt que de planter."""
        try:
            return c.execute(sql, args).fetchall()
        except sqlite3.OperationalError:
            return []

    @app.route("/api/notifs/etat")
    def notifs_etat():
        ident = g.ident
        if limite("notif:" + ident, 20):
            return ko("Trop de demandes, patiente une minute.", 429)
        try:
            dernier = int(request.args.get("msg", 0) or 0)
            depuis = float(request.args.get("votes", 0) or 0)
        except ValueError:
            return ko("paramètres invalides", 400)
        c = db()
        now = time.time()
        # 1. défis (duels) reçus et encore valables
        duels = []
        for r in requete(c, "SELECT i.id, i.de_id, i.classe, i.expire_le, COALESCE(j.nom, i.de_id) AS nom FROM invitations_duel i "
                            "LEFT JOIN joueurs j ON j.identifiant=i.de_id WHERE i.a_id=? AND i.statut='attente' AND i.expire_le>? ORDER BY i.id DESC LIMIT 5", (ident, now)):
            duels.append({"id": r["id"], "de": str(r["nom"] or "Un joueur")[:40], "expire_dans": max(0, int(r["expire_le"] - now))})
        # 2. nouveaux messages (mêmes destinataires que /api/boite/sync)
        grp = []
        for r in requete(c, "SELECT nom, membres_json FROM groupes"):
            try:
                if ident in json.loads(r["membres_json"] or "[]"):
                    grp.append(r["nom"])
            except Exception:
                pass
        req = "SELECT id, titre, categorie FROM messages WHERE id>? AND expediteur<>? AND (cible_type='tous' OR (cible_type='joueur' AND cible=?)"
        args = [dernier, ident, ident]
        if grp:
            req += " OR (cible_type='groupe' AND cible IN (%s))" % ",".join("?" * len(grp))
            args += grp
        req += ") ORDER BY id DESC LIMIT 50"
        msgs = requete(c, req, args)
        messages = {"n": len(msgs), "dernier_id": max([dernier] + [m["id"] for m in msgs]),
                    "titre": str(msgs[0]["titre"] or "")[:80] if msgs else ""}
        # 3. nouveaux 👍 sur mes solutions (les miens ne comptent pas)
        votes = [{"id": r["id"], "titre": str(r["titre"] or "ta solution")[:60], "n": r["n"], "ts": r["dernier"]} for r in requete(
            c, "SELECT s.id AS id, s.titre AS titre, COUNT(*) AS n, MAX(v.ts) AS dernier FROM votes_solutions v JOIN soumissions s ON s.id=v.soumission_id "
               "WHERE s.identifiant=? AND v.identifiant<>? AND v.ts>? GROUP BY s.id ORDER BY dernier DESC LIMIT 10", (ident, ident, depuis))]
        # 4. solutions partagées dont le statut a changé (vérifiée, retenue, refusée) : remplace l'ancienne surveillance séparée
        solutions = [{"id": r["id"], "statut": r["statut"], "titre": str(r["titre"] or "")[:60]} for r in requete(
            c, "SELECT id, statut, titre FROM soumissions WHERE identifiant=? AND statut IN ('verifie','retenu','refuse') ORDER BY id DESC LIMIT 30", (ident,))]
        return ok(maintenant=now, duels=duels, messages=messages, votes=votes, solutions=solutions)

    # ------------------------------------------------------------------ administrateur
    @app.route("/api/admin/suivi")
    def suivi_admin():
        e = admin()
        if e:
            return e
        c = pret()
        ident = request.args.get("id", "").strip()
        if ident:
            rows = c.execute("SELECT identifiant,maj,appareil,nflash,netapes,nfin,nbadges,dernier_jour,octets FROM suivi_joueurs WHERE identifiant=?", (ident,)).fetchall()
        else:
            rows = c.execute("SELECT identifiant,maj,appareil,nflash,netapes,nfin,nbadges,dernier_jour,octets FROM suivi_joueurs ORDER BY maj DESC LIMIT 300").fetchall()
        return ok(suivis=[{k: r[k] for k in r.keys()} for r in rows])
