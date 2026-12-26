# -*- coding: utf-8 -*-
"""
bugs_serveur.py — signalement AUTOMATIQUE des bugs de l'application (et de son interface HTML), stocké dans mathquiz.db.

Pourquoi : jusqu'ici un bug n'arrivait que si l'élève pensait à écrire un « retour d'information ». Maintenant l'appli intercepte elle-même
les plantages (exceptions Python, erreurs JavaScript de la WebView, bugs détectés par le code) et les envoie ici avec les informations de
l'appareil utiles pour reproduire le problème : modèle, version d'Android, mémoire, écran, langue, réseau, version de l'appli, écran affiché…
AUCUN contenu personnel n'est envoyé (pas de mot de passe, pas de texte saisi) : seulement la trace technique + l'état de l'appareil.

Regroupement : deux bugs identiques (même « empreinte » = type d'erreur + fichier + ligne) ne font qu'UNE ligne dans `bugs` avec un compteur ;
chaque occurrence (appareil, version, date, écran) est gardée dans `bug_occurrences` (50 dernières par bug). Un bug marqué « corrigé »
qui revient dans une version PLUS RÉCENTE que celle où il a été corrigé est automatiquement rouvert (statut `rouvert`).

Branchement dans flask_app.py (route publique : un plantage peut arriver AVANT la connexion) :
    ROUTES_PUBLIQUES  ← ajouter "/api/bugs/signaler"
    from bugs_serveur import installer as _installer_bugs
    _installer_bugs(app, db=db, ok=ok, ko=ko, admin=_admin, limite=_trop_de_requetes, ident=_ident_jeton)

Routes :
    POST /api/bugs/signaler        {rapports:[{empreinte?, source, niveau, titre, trace, ecran, version, appareil:{...}, contexte:{...}, ts}]}  (20 max)
    GET  /api/admin/bugs           ?statut=&q=&source=&limite=      liste groupée + compteurs
    GET  /api/admin/bugs/<id>      détail + 50 dernières occurrences + répartition par modèle / Android / version
    POST /api/admin/bugs/<id>      {statut: nouveau|en_cours|corrige|ignore|rouvert, note}
    GET  /api/admin/bugs/resume    nombre de bugs ouverts, top 5, nouveaux depuis 24 h (tableau de bord)
"""
import hashlib
import json
import re
import time

SCHEMA = """
CREATE TABLE IF NOT EXISTS bugs(
  id INTEGER PRIMARY KEY AUTOINCREMENT, empreinte TEXT UNIQUE, source TEXT, niveau TEXT, titre TEXT, trace TEXT,
  ecran TEXT DEFAULT '', premiere REAL, derniere REAL, nb INTEGER DEFAULT 1, nb_appareils INTEGER DEFAULT 1,
  statut TEXT DEFAULT 'nouveau', note TEXT DEFAULT '', version_min TEXT DEFAULT '', version_max TEXT DEFAULT '', version_corrige TEXT DEFAULT '');
CREATE INDEX IF NOT EXISTS idx_bugs_statut ON bugs(statut, derniere);
CREATE TABLE IF NOT EXISTS bug_occurrences(
  id INTEGER PRIMARY KEY AUTOINCREMENT, bug_id INTEGER, ts REAL, identifiant TEXT DEFAULT '', appareil_id TEXT DEFAULT '',
  version TEXT DEFAULT '', ecran TEXT DEFAULT '', appareil_json TEXT DEFAULT '{}', contexte_json TEXT DEFAULT '{}', ip_hash TEXT DEFAULT '');
CREATE INDEX IF NOT EXISTS idx_bugocc ON bug_occurrences(bug_id, id);
"""
SOURCES = {"python", "js", "kivy", "thread", "manuel", "logique", "reseau", "java"}
NIVEAUX = {"critique", "erreur", "avertissement"}
STATUTS = {"nouveau", "en_cours", "corrige", "ignore", "rouvert"}
MAX_TRACE, MAX_TITRE, MAX_OCC = 8000, 200, 50

# Champs d'appareil conservés (liste blanche : on ne stocke jamais autre chose que ce qui sert à reproduire un bug)
CHAMPS_APPAREIL = ("appareil_id", "marque", "modele", "fabricant", "produit", "android", "sdk", "abi", "ram_mo", "ram_libre_mo", "stockage_libre_mo",
                   "ecran", "densite", "taille_fenetre", "orientation", "langue", "fuseau", "reseau", "batterie", "economie_batterie",
                   "webview", "plateforme", "python", "kivy", "version_appli", "build", "installe_depuis", "uptime_s", "locale_clavier")

_RE_ADRESSE = re.compile(r"(0x[0-9a-fA-F]{6,}|/data/(?:user|data)/\d*/?[\w.]+|/storage/emulated/\d+|/sdcard)")
_RE_SECRET = re.compile(r"(?i)(bearer\s+[A-Za-z0-9._\-]{8,}|mdp[\"'=: ]+\S+|password[\"'=: ]+\S+|token[\"'=: ]+[A-Za-z0-9._\-]{8,}|[\w.+-]+@[\w-]+\.[\w.-]+)")


def nettoyer(t, maxi):
    """Texte tronqué, sans e-mail / jeton / mot de passe égaré dans une trace."""
    t = str(t or "")
    t = _RE_SECRET.sub("[masqué]", t)
    return t.replace("\x00", "")[:maxi]


def normaliser_trace(trace):
    """Trace sans adresses mémoire ni chemins propres à chaque appareil : deux appareils donnent la même empreinte."""
    return _RE_ADRESSE.sub("·", trace or "")


def calculer_empreinte(source, titre, trace):
    """Type d'erreur + 3 dernières lignes « File … line N » (là où ça casse) : stable d'un appareil à l'autre."""
    lignes = [l.strip() for l in normaliser_trace(trace).splitlines() if l.strip()]
    repere = [re.sub(r'^File ".*[/\\]', 'File "', l) for l in lignes if l.startswith("File ") or " at " in l or re.search(r":\d+(:\d+)?$", l)][-3:]
    base = "|".join([source, re.sub(r"\d+", "N", str(titre))[:120]] + repere)
    return hashlib.sha1(base.encode("utf-8", "ignore")).hexdigest()[:20]


def appareil_propre(d):
    out = {}
    for k in CHAMPS_APPAREIL:
        v = (d or {}).get(k)
        if isinstance(v, (int, float, bool)):
            out[k] = v
        elif v not in (None, ""):
            out[k] = nettoyer(v, 80)
    return out


_CLE_SENSIBLE = re.compile(r"(?i)pass|mdp|mot_?de|token|jeton|secret|mail|phone|tel|adresse|nom_?complet")


def contexte_propre(d):
    """Contexte du bug (classe, chapitre, mode…) : les clés qui ressemblent à un secret ou à une donnée personnelle sont écartées."""
    out = {}
    if isinstance(d, dict):
        for k, v in list(d.items())[:25]:
            k = re.sub(r"[^A-Za-z0-9_]", "", str(k))[:30]
            if not k or _CLE_SENSIBLE.search(k):
                continue
            if isinstance(v, (int, float, bool)):
                out[k] = v
            elif v not in (None, ""):
                out[k] = nettoyer(v, 120)
    return out


def comparer_versions(a, b):
    def n(v):
        return [int(x) if x.isdigit() else 0 for x in re.split(r"[.\-+]", str(v or "0"))][:4]
    return (n(a) > n(b)) - (n(a) < n(b))


def installer(app, db, ok, ko, admin, limite, ident=None):
    from flask import g, request

    def pret():
        c = db()
        if not getattr(g, "_bugs_ok", False):
            c.executescript(SCHEMA)
            c.commit()
            g._bugs_ok = True
        return c

    def enregistrer(c, r, ip_hash, ident_jeton):
        """Un rapport -> une ligne `bugs` (créée ou incrémentée) + une occurrence. Retourne (id, nouveau)."""
        source = r.get("source") if r.get("source") in SOURCES else "python"
        niveau = r.get("niveau") if r.get("niveau") in NIVEAUX else "erreur"
        titre = nettoyer(r.get("titre"), MAX_TITRE) or "Erreur sans titre"
        trace = nettoyer(r.get("trace"), MAX_TRACE)
        ecran = nettoyer(r.get("ecran"), 60)
        version = nettoyer(r.get("version") or (r.get("appareil") or {}).get("version_appli"), 20)
        app_ = appareil_propre(r.get("appareil"))
        ctx = contexte_propre(r.get("contexte"))
        emp = nettoyer(r.get("empreinte"), 40)
        emp = emp if re.match(r"^[0-9a-f]{12,40}$", emp or "") else calculer_empreinte(source, titre, trace)
        now = time.time()
        ts = float(r.get("ts") or now)
        ts = ts if now - 30 * 86400 < ts <= now + 300 else now
        ligne = c.execute("SELECT * FROM bugs WHERE empreinte=?", (emp,)).fetchone()
        nouveau = ligne is None
        appareil_id = app_.get("appareil_id", "") or ip_hash
        if nouveau:
            cur = c.execute("INSERT INTO bugs(empreinte,source,niveau,titre,trace,ecran,premiere,derniere,nb,nb_appareils,statut,version_min,version_max) "
                            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (emp, source, niveau, titre, trace, ecran, ts, ts, 1, 1, "nouveau", version, version))
            bug_id = cur.lastrowid
        else:
            bug_id = ligne["id"]
            deja = c.execute("SELECT 1 FROM bug_occurrences WHERE bug_id=? AND appareil_id=? LIMIT 1", (bug_id, appareil_id)).fetchone()
            statut = ligne["statut"]
            if statut == "corrige" and version and comparer_versions(version, ligne["version_corrige"] or "0") > 0:
                statut = "rouvert"          # le bug revient dans une version PLUS RÉCENTE que celle où il était corrigé : la correction n'a pas suffi
                                            # (un élève resté sur une vieille version ne rouvre pas un bug déjà réglé)
            vmin, vmax = ligne["version_min"] or version, ligne["version_max"] or version
            if version:
                vmin = version if comparer_versions(version, vmin) < 0 else vmin
                vmax = version if comparer_versions(version, vmax) > 0 else vmax
            c.execute("UPDATE bugs SET nb=nb+1, nb_appareils=nb_appareils+?, derniere=?, statut=?, version_min=?, version_max=?, "
                      "niveau=CASE WHEN ?='critique' THEN 'critique' ELSE niveau END WHERE id=?",
                      (0 if deja else 1, max(ts, ligne["derniere"] or 0), statut, vmin, vmax, niveau, bug_id))
        c.execute("INSERT INTO bug_occurrences(bug_id,ts,identifiant,appareil_id,version,ecran,appareil_json,contexte_json,ip_hash) VALUES(?,?,?,?,?,?,?,?,?)",
                  (bug_id, ts, ident_jeton or "", appareil_id, version, ecran, json.dumps(app_, ensure_ascii=False), json.dumps(ctx, ensure_ascii=False), ip_hash))
        c.execute("DELETE FROM bug_occurrences WHERE bug_id=? AND id NOT IN (SELECT id FROM bug_occurrences WHERE bug_id=? ORDER BY id DESC LIMIT ?)",
                  (bug_id, bug_id, MAX_OCC))
        return bug_id, nouveau

    # ------------------------------------------------------------------ côté appli : route publique, très protégée contre l'abus
    @app.route("/api/bugs/signaler", methods=["POST"])
    def bugs_signaler():
        ip = (request.headers.get("X-Forwarded-For") or request.remote_addr or "?").split(",")[0].strip()
        if limite("bug:" + ip, 12):
            return ko("Trop de rapports, patiente une minute.", 429)
        d = request.get_json(silent=True) or {}
        liste = d.get("rapports") if isinstance(d.get("rapports"), list) else ([d] if d.get("titre") or d.get("trace") else [])
        if not liste:
            return ko("aucun rapport")
        c = pret()
        ip_hash = hashlib.sha1(ip.encode()).hexdigest()[:10]
        who = ident() if ident else None
        ids = []
        for r in liste[:20]:
            if isinstance(r, dict):
                try:
                    ids.append(enregistrer(c, r, ip_hash, who)[0])
                except Exception:
                    continue
        c.commit()
        return ok(recus=len(ids))

    # ------------------------------------------------------------------ administrateur
    def ligne_bug(r):
        return {k: r[k] for k in ("id", "empreinte", "source", "niveau", "titre", "ecran", "premiere", "derniere", "nb", "nb_appareils", "statut", "note", "version_min", "version_max")}

    @app.route("/api/admin/bugs")
    def bugs_admin_liste():
        e = admin()
        if e:
            return e
        c = pret()
        st, q, src = request.args.get("statut", ""), request.args.get("q", "").strip(), request.args.get("source", "")
        lim = min(int(request.args.get("limite", 200) or 200), 1000)
        req, args = "SELECT * FROM bugs WHERE 1=1", []
        if st == "ouverts":
            req += " AND statut IN ('nouveau','en_cours','rouvert')"
        elif st:
            req += " AND statut=?"; args.append(st)
        if src:
            req += " AND source=?"; args.append(src)
        if q:
            req += " AND (titre LIKE ? OR trace LIKE ? OR ecran LIKE ?)"; args += ["%" + q + "%"] * 3
        req += " ORDER BY CASE statut WHEN 'rouvert' THEN 0 WHEN 'nouveau' THEN 1 WHEN 'en_cours' THEN 2 ELSE 3 END, derniere DESC LIMIT ?"
        args.append(lim)
        rows = [ligne_bug(r) for r in c.execute(req, args)]
        ouverts = c.execute("SELECT COUNT(*) FROM bugs WHERE statut IN ('nouveau','en_cours','rouvert')").fetchone()[0]
        return ok(bugs=rows, ouverts=ouverts)

    @app.route("/api/admin/bugs/resume")
    def bugs_admin_resume():
        e = admin()
        if e:
            return e
        c = pret()
        j = time.time() - 86400
        top = [ligne_bug(r) for r in c.execute("SELECT * FROM bugs WHERE statut IN ('nouveau','en_cours','rouvert') ORDER BY nb DESC LIMIT 5")]
        return ok(ouverts=c.execute("SELECT COUNT(*) FROM bugs WHERE statut IN ('nouveau','en_cours','rouvert')").fetchone()[0],
                  nouveaux_24h=c.execute("SELECT COUNT(*) FROM bugs WHERE premiere>?", (j,)).fetchone()[0],
                  occurrences_24h=c.execute("SELECT COUNT(*) FROM bug_occurrences WHERE ts>?", (j,)).fetchone()[0], top=top)

    @app.route("/api/admin/bugs/<int:bid>", methods=["GET", "POST"])
    def bugs_admin_detail(bid):
        e = admin()
        if e:
            return e
        c = pret()
        r = c.execute("SELECT * FROM bugs WHERE id=?", (bid,)).fetchone()
        if not r:
            return ko("bug introuvable", 404)
        if request.method == "POST":
            d = request.get_json(silent=True) or {}
            st = d.get("statut", r["statut"])
            if st not in STATUTS:
                return ko("statut invalide")
            vc = nettoyer(d.get("version_corrige"), 20) or r["version_max"] or r["version_corrige"] or ""
            c.execute("UPDATE bugs SET statut=?, note=?, version_corrige=? WHERE id=?",
                      (st, nettoyer(d.get("note", r["note"]), 1000), vc if st == "corrige" else r["version_corrige"], bid))
            c.commit()
            r = c.execute("SELECT * FROM bugs WHERE id=?", (bid,)).fetchone()
        occ, rep = [], {"modele": {}, "android": {}, "version": {}, "ecran": {}, "reseau": {}}
        for o in c.execute("SELECT * FROM bug_occurrences WHERE bug_id=? ORDER BY id DESC", (bid,)):
            try:
                a = json.loads(o["appareil_json"] or "{}")
                x = json.loads(o["contexte_json"] or "{}")
            except Exception:
                a, x = {}, {}
            occ.append({"ts": o["ts"], "identifiant": o["identifiant"], "version": o["version"], "ecran": o["ecran"], "appareil": a, "contexte": x})
            for cle, val in (("modele", ("%s %s" % (a.get("marque", ""), a.get("modele", ""))).strip()), ("android", str(a.get("android", ""))),
                             ("version", o["version"]), ("ecran", o["ecran"]), ("reseau", str(a.get("reseau", "")))):
                if val:
                    rep[cle][val] = rep[cle].get(val, 0) + 1
        return ok(bug={**ligne_bug(r), "trace": r["trace"]}, occurrences=occ, repartition=rep)

    return app
