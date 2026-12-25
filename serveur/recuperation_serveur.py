# -*- coding: utf-8 -*-
"""
recuperation_serveur.py — récupération de compte, mise à jour du profil, pages web et Studio d'administration.

Branchement dans flask_app.py (déjà fait dans la version livrée, juste avant `if __name__ == "__main__":`) :

    from recuperation_serveur import installer as _installer_recup
    _installer_recup(app, SimpleNamespace(...))

Routes ajoutées
---------------
  Public (pages web)
    GET  /mot-de-passe-oublie        page « mot de passe oublié / e-mail oublié » (site Omnimath)
    GET  /connexion/<jeton>          page ouverte depuis le bouton « Se connecter » de l'e-mail
  Public (API)
    POST /api/mdp_oublie             {email}  ou  {identifiant, nom, ile}  -> TOUJOURS la même réponse (rien n'est révélé)
    POST /api/lien/echanger          {token}  -> session + ticket pour choisir un nouveau mot de passe (lien à usage unique)
    POST /api/lien/nouveau_mdp       {ticket, nouveau}   (depuis l'application)
    POST /api/lien/web_nouveau_mdp   {token, nouveau}    (depuis la page web si l'application ne s'ouvre pas)
  Compte connecté
    POST /api/compte/profil          {nom, niveau_utilisateur, classe_utilisateur, age, sexe}
  Administration (en-tête X-Admin-Token)
    GET  /studio                     console SQL (fichier admin_studio.html, à placer à côté de flask_app.py)
    GET  /api/admin/dump?app=mathquiz|korastudio
    POST /api/admin/sql              {app, query, ecriture}
"""
import html as _html
import json
import os
import re
import secrets
import sqlite3
import threading
import time

from werkzeug.security import generate_password_hash

LIEN_MINUTES = 10                 # durée de vie du lien reçu par e-mail
TICKET_MINUTES = 15               # temps laissé pour saisir le nouveau mot de passe après le clic
MAX_LIENS_10MIN = 3               # au plus 3 e-mails de récupération par compte et par période de 10 minutes
SECRETS_MASQUES = {"mdp_hash", "token_hash", "code_hash", "ticket_hash", "donnees"}

SCHEMA = """
CREATE TABLE IF NOT EXISTS liens_connexion(
  token_hash TEXT PRIMARY KEY, identifiant TEXT, cree_le REAL, expire_le REAL, utilise INTEGER DEFAULT 0);
CREATE INDEX IF NOT EXISTS idx_lc_id ON liens_connexion(identifiant, cree_le);
CREATE TABLE IF NOT EXISTS tickets_mdp(
  ticket_hash TEXT PRIMARY KEY, identifiant TEXT, expire_le REAL);
"""

NIVEAUX_VALIDES = {"CP", "CE1", "CE2", "CM1", "CM2", "6ème", "5ème", "4ème", "3ème", "2nde", "1ère", "Terminale",
                   "1ère année", "2ème année", "3ème année"}
CLASSES_VALIDES = {"Primaire", "Collège", "Lycée", "MPC"}


# ----------------------------------------------------------------------------------------------
# Pages web (HTML autonome, thème sombre comme l'application)
# ----------------------------------------------------------------------------------------------
CSS = """
*{box-sizing:border-box}body{margin:0;min-height:100vh;background:#131314;color:#fff;font-family:Roboto,Arial,sans-serif;
display:flex;justify-content:center}.w{width:100%;max-width:460px;padding:26px 22px 40px;text-align:center}
.logo{display:inline-block;background:#fff;color:#131314;border-radius:8px;padding:9px 16px;font-weight:700;font-size:17px;margin-bottom:34px}
.logo b{color:#d97757}.ico{width:128px;height:128px;margin:0 auto 26px;background:#fff;color:#131314;border-radius:26px;
display:flex;align-items:center;justify-content:center;font-size:74px;font-weight:700}
h1{font-size:28px;line-height:1.25;margin:0 0 14px}p{font-size:17px;line-height:1.5;margin:0 0 18px}
.pt{color:#9a9a8e;font-size:15px}label{display:block;text-align:left;font-size:13px;color:#9a9a8e;margin:14px 0 6px}
input,select{width:100%;padding:14px;border-radius:10px;border:1px solid #3a3a3c;background:#1c1c1e;color:#fff;font-size:16px}
.b{display:inline-block;margin-top:22px;padding:15px 34px;border:1px solid #4a4a4c;border-radius:12px;background:#131314;
color:#fff;font-weight:700;font-size:18px;text-decoration:none;cursor:pointer;width:100%}.b:active{background:#222}
.t{display:flex;gap:8px;margin:0 0 6px}.t div{flex:1;padding:11px 6px;border:1px solid #3a3a3c;border-radius:10px;cursor:pointer;
font-size:14px;color:#9a9a8e}.t .on{border-color:#d97757;color:#fff;background:#1f1a17}
#m{min-height:24px;margin-top:16px;font-size:15px}#m.ok{color:#5be08a}#m.ko{color:#ff7a8a}hr{border:0;border-top:1px solid #2a2a2c;margin:30px 0 8px}
"""

PAGE_OUBLI = """<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Récupérer mon compte · Omnimath</title><style>__CSS__</style></head><body><div class="w">
<div class="logo">Math Quiz · <b>Arène des Maths</b></div><div class="ico">∑</div>
<h1>Récupérer mon compte</h1>
<p>Entre les informations demandées : si elles correspondent à un compte, tu reçois un e-mail avec un bouton <b>Se connecter</b>.</p>
<div class="t"><div id="t1" class="on" onclick="mode(1)">Mot de passe oublié</div><div id="t2" onclick="mode(2)">E-mail oublié</div></div>
<div id="f1"><label>Ton adresse e-mail</label><input id="email" type="email" autocomplete="email" placeholder="exemple@gmail.com"></div>
<div id="f2" style="display:none"><label>Ton identifiant</label><input id="ident" placeholder="ex : id123456" autocapitalize="none">
<label>Ton nom (comme à l'inscription)</label><input id="nom" autocomplete="name">
<label>Ton île de résidence</label><select id="ile"><option value="">— Choisir —</option><option value="Ngazidja">Grande Comore (Ngazidja)</option>
<option value="Ndzuani">Anjouan (Ndzuani)</option><option value="Mwali">Mohéli (Mwali)</option><option value="Maore">Mayotte (Maore)</option>
<option value="Autre">Autre (hors des Comores)</option></select></div>
<div class="b" onclick="envoyer()">Envoyer le lien de connexion</div><div id="m"></div>
<hr><p class="pt">Besoin d'aide ? Contactez l'assistance Omnimath.</p></div>
<script>
var API=(window.OMNIMATH_API||"__API__"),M=1;
function $(i){return document.getElementById(i)}
function mode(n){M=n;$("f1").style.display=n==1?"":"none";$("f2").style.display=n==2?"":"none";$("t1").className=n==1?"on":"";$("t2").className=n==2?"on":"";$("m").textContent=""}
function envoyer(){var c=M==1?{email:$("email").value.trim()}:{identifiant:$("ident").value.trim(),nom:$("nom").value.trim(),ile:$("ile").value};
 var m=$("m");m.className="";m.textContent="Envoi…";
 fetch(API+"/api/mdp_oublie",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(c)})
 .then(function(r){return r.json()}).then(function(d){m.className=d.status=="success"?"ok":"ko";m.textContent=d.message||"Réessaie dans un instant."})
 .catch(function(){m.className="ko";m.textContent="Impossible de joindre le serveur. Vérifie ta connexion."})}
</script></body></html>"""

PAGE_LIEN = """<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer"><title>Se connecter · Math Quiz Arène des Maths</title><style>__CSS__</style></head><body><div class="w">
<div class="logo">Math Quiz · <b>Arène des Maths</b></div><div class="ico">∑</div>
<h1>Connectez-vous à Math Quiz Arène des Maths</h1>__CORPS__
<hr><p class="pt">Si vous n'avez pas demandé cet e-mail, vous pouvez l'ignorer en toute sécurité.<br>Besoin d'aide ? Contactez l'assistance Omnimath.</p></div>__SCRIPT__</body></html>"""

CORPS_VALIDE = """<p>Compte : <b>__NOM__</b></p>
<a class="b" id="ouvrir" href="omnimath://connexion?t=__TOKEN__">Ouvrir dans l'application</a>
<p class="pt" style="margin-top:22px">L'application ne s'ouvre pas ? Choisis ton nouveau mot de passe ici, puis connecte-toi dans l'application avec ton e-mail.</p>
<label>Nouveau mot de passe (6 caractères minimum)</label><input id="p1" type="password" autocomplete="new-password">
<label>Confirme le nouveau mot de passe</label><input id="p2" type="password" autocomplete="new-password">
<div class="b" onclick="valider()">Enregistrer le mot de passe</div><div id="m"></div>"""

SCRIPT_VALIDE = """<script>
var T="__TOKEN__",API=(window.OMNIMATH_API||"__API__");
function $(i){return document.getElementById(i)}
if(/Android|iPhone|iPad/i.test(navigator.userAgent)){setTimeout(function(){location.href="omnimath://connexion?t="+T},500)}
function valider(){var a=$("p1").value,b=$("p2").value,m=$("m");m.className="ko";
 if(a.length<6){m.textContent="6 caractères minimum.";return}if(a!==b){m.textContent="Les deux mots de passe sont différents.";return}
 m.className="";m.textContent="Enregistrement…";
 fetch(API+"/api/lien/web_nouveau_mdp",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({token:T,nouveau:a})})
 .then(function(r){return r.json()}).then(function(d){m.className=d.status=="success"?"ok":"ko";m.textContent=d.message||"Erreur.";
  if(d.status=="success"){$("p1").value=$("p2").value=""}})
 .catch(function(){m.className="ko";m.textContent="Impossible de joindre le serveur."})}
</script>"""

CORPS_INVALIDE = """<p>Ce lien a expiré ou a déjà été utilisé.</p>
<a class="b" href="/mot-de-passe-oublie">Demander un nouveau lien</a>"""


def _page_lien(corps, script=""):
    return PAGE_LIEN.replace("__CSS__", CSS).replace("__CORPS__", corps).replace("__SCRIPT__", script)


def _email_connexion(nom, ident, lien):
    """Texte + HTML de l'e-mail : même présentation que l'exemple (fond sombre, gros bouton « Se connecter »)."""
    n, i = _html.escape(nom), _html.escape(ident)
    texte = (f"Connectez-vous à Math Quiz Arène des Maths\n\nCompte : {nom} ({ident})\n\n"
             f"Cliquez sur le lien ci-dessous pour terminer la connexion. Ce lien expire dans {LIEN_MINUTES} minutes.\n{lien}\n\n"
             "Si vous n'avez pas demandé cet e-mail, vous pouvez l'ignorer en toute sécurité.\n"
             "Besoin d'aide ? Contactez l'assistance Omnimath.")
    page = (
        '<div style="background:#131314;padding:28px 0;font-family:Roboto,Arial,sans-serif;color:#ffffff;text-align:center">'
        '<div style="max-width:420px;margin:0 auto;padding:0 18px">'
        '<div style="display:inline-block;background:#ffffff;color:#131314;border-radius:8px;padding:9px 16px;font-weight:700;font-size:17px">'
        'Math Quiz · <span style="color:#d97757">Arène des Maths</span></div>'
        '<div style="width:128px;height:128px;margin:34px auto 26px;background:#ffffff;color:#131314;border-radius:26px;'
        'font-size:74px;font-weight:700;line-height:128px">&sum;</div>'
        '<h1 style="font-size:28px;line-height:1.25;margin:0 0 14px;color:#ffffff">Connectez-vous à Math Quiz Arène des Maths</h1>'
        f'<p style="font-size:15px;color:#cfcfc6;margin:0 0 10px">Compte : <b style="color:#fff">{n}</b> ({i})</p>'
        f'<p style="font-size:17px;line-height:1.5;margin:0 0 24px;color:#ffffff">Cliquez sur le bouton ci-dessous pour terminer la connexion. '
        f'Ce lien expire dans {LIEN_MINUTES} minutes.</p>'
        f'<a href="{_html.escape(lien)}" style="display:inline-block;padding:15px 34px;border:1px solid #4a4a4c;border-radius:12px;'
        'background:#131314;color:#ffffff;font-weight:700;font-size:18px;text-decoration:none">Se connecter</a>'
        '<p style="font-size:15px;line-height:1.9;color:#9a9a8e;margin:40px 0 0">Si vous n\'avez pas demandé cet e-mail, '
        'vous pouvez l\'ignorer en toute sécurité.<br>Besoin d\'aide ? Contactez l\'assistance Omnimath.</p>'
        '</div></div>')
    return texte, page


# ----------------------------------------------------------------------------------------------
def installer(app, o):
    """o : espace de noms fourni par flask_app (db, ok, ko, admin, limite, h, ip, creer_session, envoyer_email, donnees_compte,
    bloque, echec, reussite, RE_EMAIL, RE_ID, ILES, DATA_DIR, DB_PATH, URL_PUBLIQUE, joueur_courant)."""
    from flask import Response, g, request

    def pret():
        c = o.db()
        if not getattr(g, "_recup_ok", False):
            c.executescript(SCHEMA)
            g._recup_ok = True
        return c

    def page(contenu, code=200):
        r = Response(contenu, status=code, mimetype="text/html")
        r.headers["Cache-Control"] = "no-store"
        return r

    # ------------------------------------------------------------------ pages
    @app.route("/mot-de-passe-oublie")
    def page_oubli():
        return page(PAGE_OUBLI.replace("__CSS__", CSS).replace("__API__", ""))

    @app.route("/connexion/<token>")
    def page_connexion_lien(token):
        c = pret()
        r = c.execute("SELECT * FROM liens_connexion WHERE token_hash=?", (o.h(token),)).fetchone()
        if not r or r["utilise"] or r["expire_le"] < time.time():
            return page(_page_lien(CORPS_INVALIDE), 410)
        j = c.execute("SELECT nom FROM joueurs WHERE identifiant=?", (r["identifiant"],)).fetchone()
        if not j:
            return page(_page_lien(CORPS_INVALIDE), 410)
        tok = re.sub(r"[^A-Za-z0-9_\-]", "", token)
        corps = CORPS_VALIDE.replace("__NOM__", _html.escape(j["nom"] or "")).replace("__TOKEN__", tok)
        script = SCRIPT_VALIDE.replace("__TOKEN__", tok).replace("__API__", "")
        return page(_page_lien(corps, script))

    # ------------------------------------------------------------------ demande de lien
    REPONSE = ("Si les informations correspondent à un compte, un e-mail avec un bouton « Se connecter » vient d'être envoyé. "
               "Pense à regarder dans les courriers indésirables. Le lien expire dans %d minutes." % LIEN_MINUTES)

    def _envoyer_en_fond(dest, nom, ident, lien):
        texte, corps_html = _email_connexion(nom, ident, lien)

        def tache():
            try:
                o.envoyer_email(dest, "Connectez-vous à Math Quiz Arène des Maths", texte, corps_html, "Math Quiz · Omnimath")
            except Exception as e:      # noqa: BLE001 — jamais d'erreur visible : la réponse est identique dans tous les cas
                print("Échec e-mail de récupération :", e)
        threading.Thread(target=tache, daemon=True).start()          # même durée de réponse, compte trouvé ou non

    @app.route("/api/mdp_oublie", methods=["POST"])
    def mdp_oublie():
        if o.limite("mdpo:" + o.ip(), 5):
            return o.ko("Trop de demandes, réessaie dans une minute.", 429)
        d = request.get_json(silent=True) or {}
        c = pret()
        r = None
        email = str(d.get("email", "")).strip().lower()[:254]
        if email:
            if o.RE_EMAIL.match(email):
                r = c.execute("SELECT * FROM joueurs WHERE email=?", (email,)).fetchone()
        else:                                           # e-mail oublié : identifiant + nom + île doivent TOUS correspondre
            ident = str(d.get("identifiant", "")).strip().lower()
            nom = " ".join(str(d.get("nom", "")).split()).lower()
            ile = str(d.get("ile", "")).strip()
            if o.RE_ID.match(ident) and len(nom) >= 2 and ile in o.ILES:
                cle = "mdpo-id:" + ident
                if not o.bloque(cle):
                    r = c.execute("SELECT * FROM joueurs WHERE identifiant=?", (ident,)).fetchone()
                    if not (r and " ".join((r["nom"] or "").split()).lower() == nom and (r["ile"] or "") == ile and r["email"]):
                        r = None
                        o.echec(cle)
        if r and r["email"]:
            now = time.time()
            recents = c.execute("SELECT COUNT(*) FROM liens_connexion WHERE identifiant=? AND cree_le>?",
                                (r["identifiant"], now - 600)).fetchone()[0]
            if recents < MAX_LIENS_10MIN:
                token = secrets.token_urlsafe(32)
                c.execute("INSERT INTO liens_connexion(token_hash,identifiant,cree_le,expire_le,utilise) VALUES(?,?,?,?,0)",
                          (o.h(token), r["identifiant"], now, now + LIEN_MINUTES * 60))
                c.execute("DELETE FROM liens_connexion WHERE expire_le<?", (now - 86400,))
                c.commit()
                _envoyer_en_fond(r["email"], r["nom"] or "", r["identifiant"], o.URL_PUBLIQUE.rstrip("/") + "/connexion/" + token)
        return o.ok(message=REPONSE)                        # identique dans tous les cas : aucun compte n'est jamais affiché

    # ------------------------------------------------------------------ utilisation du lien
    def _consommer(token):
        """Marque le lien comme utilisé (usage unique) et renvoie la ligne du joueur, sinon None."""
        c = pret()
        now = time.time()
        cur = c.execute("UPDATE liens_connexion SET utilise=1 WHERE token_hash=? AND utilise=0 AND expire_le>?", (o.h(token), now))
        c.commit()
        if cur.rowcount != 1:
            return None
        l = c.execute("SELECT identifiant FROM liens_connexion WHERE token_hash=?", (o.h(token),)).fetchone()
        return c.execute("SELECT * FROM joueurs WHERE identifiant=?", (l["identifiant"],)).fetchone() if l else None

    @app.route("/api/lien/echanger", methods=["POST"])
    def lien_echanger():
        if o.limite("lien:" + o.ip(), 10):
            return o.ko("Trop d'essais, réessaie dans une minute.", 429)
        token = str((request.get_json(silent=True) or {}).get("token", "")).strip()[:100]
        r = _consommer(token) if re.fullmatch(r"[A-Za-z0-9_\-]{20,100}", token) else None
        if not r:
            return o.ko("Ce lien a expiré ou a déjà été utilisé. Demande un nouveau lien.", 410)
        c = pret()
        c.execute("UPDATE joueurs SET email_verifie=1 WHERE identifiant=?", (r["identifiant"],))      # l'e-mail vient de prouver qu'il est le sien
        ticket = secrets.token_urlsafe(24)
        c.execute("INSERT OR REPLACE INTO tickets_mdp(ticket_hash,identifiant,expire_le) VALUES(?,?,?)",
                  (o.h(ticket), r["identifiant"], time.time() + TICKET_MINUTES * 60))
        c.commit()
        r = c.execute("SELECT * FROM joueurs WHERE identifiant=?", (r["identifiant"],)).fetchone()
        return o.ok(connecte=True, jeton=o.creer_session(r["identifiant"]), ticket=ticket, compte=o.donnees_compte(r))

    def _changer_mdp(ident, nouveau, garder_jeton=None):
        c = pret()
        c.execute("UPDATE joueurs SET mdp_hash=? WHERE identifiant=?", (generate_password_hash(nouveau), ident))
        if garder_jeton:
            c.execute("DELETE FROM sessions WHERE identifiant=? AND token_hash<>?", (ident, o.h(garder_jeton)))     # autres appareils déconnectés
        else:
            c.execute("DELETE FROM sessions WHERE identifiant=?", (ident,))
        c.execute("DELETE FROM tickets_mdp WHERE identifiant=?", (ident,))
        c.commit()

    @app.route("/api/lien/nouveau_mdp", methods=["POST"])
    def lien_nouveau_mdp():
        d = request.get_json(silent=True) or {}
        nouveau = str(d.get("nouveau", ""))
        if not (6 <= len(nouveau) <= 128):
            return o.ko("Le nouveau mot de passe doit contenir au moins 6 caractères.")
        ticket = str(d.get("ticket", ""))[:100]
        c = pret()
        t = c.execute("SELECT * FROM tickets_mdp WHERE ticket_hash=? AND expire_le>?", (o.h(ticket), time.time())).fetchone()
        auth = request.headers.get("Authorization", "")
        jeton = auth[7:].strip() if auth.startswith("Bearer ") else ""
        if not t or not jeton or o.ident_jeton() != t["identifiant"]:
            return o.ko("Le délai est dépassé : redemande un lien de connexion.", 410)
        _changer_mdp(t["identifiant"], nouveau, garder_jeton=jeton)
        return o.ok(message="Mot de passe modifié.")

    @app.route("/api/lien/web_nouveau_mdp", methods=["POST"])
    def lien_web_nouveau_mdp():
        if o.limite("lienw:" + o.ip(), 10):
            return o.ko("Trop d'essais, réessaie dans une minute.", 429)
        d = request.get_json(silent=True) or {}
        nouveau = str(d.get("nouveau", ""))
        if not (6 <= len(nouveau) <= 128):
            return o.ko("Le nouveau mot de passe doit contenir au moins 6 caractères.")
        token = str(d.get("token", "")).strip()[:100]
        r = _consommer(token) if re.fullmatch(r"[A-Za-z0-9_\-]{20,100}", token) else None
        if not r:
            return o.ko("Ce lien a expiré ou a déjà été utilisé. Demande un nouveau lien.", 410)
        pret().execute("UPDATE joueurs SET email_verifie=1 WHERE identifiant=?", (r["identifiant"],))
        _changer_mdp(r["identifiant"], nouveau)
        return o.ok(message="Mot de passe modifié ✔ Ouvre l'application et connecte-toi avec ton e-mail et ce mot de passe.")

    # ------------------------------------------------------------------ profil du joueur : tout changement est répercuté sur le serveur
    @app.route("/api/compte/profil", methods=["POST"])
    def compte_profil():
        d = request.get_json(silent=True) or {}
        nom = " ".join(str(d.get("nom", "")).split())[:40]
        niveau = str(d.get("niveau_utilisateur", "")).strip()[:20]
        classe = str(d.get("classe_utilisateur", "")).strip()[:20]
        age = re.sub(r"\D", "", str(d.get("age", "")))[:3]
        sexe = str(d.get("sexe", "")).strip()[:10]
        if len(nom) < 2:
            return o.ko("Entre ton nom (2 caractères minimum).")
        if niveau and niveau not in NIVEAUX_VALIDES:
            return o.ko("Classe invalide.")
        if classe and classe not in CLASSES_VALIDES:
            return o.ko("Niveau invalide.")
        if sexe not in ("", "Masculin", "Féminin"):
            return o.ko("Valeur invalide.")
        c = pret()
        c.execute("UPDATE joueurs SET nom=?, niveau=?, classe=?, age=?, sexe=? WHERE identifiant=?", (nom, niveau, classe, age, sexe, g.ident))
        c.commit()
        r = c.execute("SELECT * FROM joueurs WHERE identifiant=?", (g.ident,)).fetchone()
        return o.ok(message="Profil mis à jour.", compte=o.donnees_compte(r))

    # ------------------------------------------------------------------ Studio d'administration
    DOSSIER = os.path.dirname(os.path.abspath(__file__))

    @app.route("/studio")
    @app.route("/studio/")
    def studio():
        chemin = os.path.join(DOSSIER, "admin_studio.html")
        if not os.path.exists(chemin):
            return page("<h3>admin_studio.html est introuvable.</h3><p>Place le fichier <code>admin_studio.html</code> dans le même dossier que "
                        "<code>flask_app.py</code> (%s) puis recharge cette page.</p>" % _html.escape(DOSSIER), 404)
        with open(chemin, encoding="utf-8") as f:
            return page(f.read())

    def _base(nom):
        """(chemin, existe) de la base demandée par le Studio."""
        if nom == "korastudio":
            ch = os.path.join(o.DATA_DIR, "korastudio.db")
        else:
            ch = o.DB_PATH
        return ch, os.path.exists(ch)

    def _valeur(col, v):
        if col in SECRETS_MASQUES and v not in (None, ""):
            return "••••••"
        if isinstance(v, (bytes, bytearray)):
            return "[binaire %d octets]" % len(v)
        return v

    def _lignes(cur, limite=None):
        cols = [x[0] for x in cur.description or []]
        out = []
        for ligne in (cur.fetchmany(limite) if limite else cur.fetchall()):
            out.append({c: _valeur(c, v) for c, v in zip(cols, ligne)})
        return out

    @app.route("/api/admin/dump")
    def admin_dump():
        e = o.admin()
        if e:
            return e
        nom = request.args.get("app", "mathquiz")
        chemin, existe = _base(nom)
        if not existe:
            vides = {"projets": [], "utilisateurs": []} if nom == "korastudio" else {}
            return o.ok(tables=vides, schema={}, counts={k: 0 for k in vides}, stats={},
                        message="Base introuvable : " + os.path.basename(chemin))
        pret()
        cn = sqlite3.connect("file:%s?mode=ro" % chemin, uri=True, timeout=10)
        try:
            tables, schema, counts = {}, {}, {}
            noms = [r[0] for r in cn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
            for t in noms:
                q = '"%s"' % t.replace('"', '')
                counts[t] = cn.execute("SELECT COUNT(*) FROM %s" % q).fetchone()[0]
                schema[t] = [{"cid": r[0], "name": r[1], "type": r[2]} for r in cn.execute("PRAGMA table_info(%s)" % q)]
                tables[t] = _lignes(cn.execute("SELECT * FROM %s ORDER BY rowid DESC LIMIT 500" % q))
            stats = {}
            if "joueurs" in noms:
                n, rep, pm = cn.execute("SELECT COUNT(*), COALESCE(SUM(total),0), COALESCE(MAX(points_rang),0) FROM joueurs").fetchone()
                en = cn.execute("SELECT COUNT(*) FROM joueurs WHERE derniere_connexion>?", (time.time() - 90,)).fetchone()[0]
                stats = {"joueurs": n, "en_ligne": en, "reponses": int(rep), "points_max": int(pm)}
        finally:
            cn.close()
        return o.ok(tables=tables, schema=schema, counts=counts, stats=stats)

    @app.route("/api/admin/sql", methods=["POST"])
    def admin_sql():
        e = o.admin()
        if e:
            return e
        d = request.get_json(silent=True) or {}
        requete = str(d.get("query", "")).strip().rstrip(";").strip()
        ecriture = bool(d.get("ecriture"))
        chemin, existe = _base(str(d.get("app", "mathquiz")))
        if not requete:
            return o.ko("Requête vide.")
        if not existe:
            return o.ko("Base introuvable : " + os.path.basename(chemin))
        debut = re.match(r"\s*([A-Za-z]+)", requete)
        mot = debut.group(1).upper() if debut else ""
        if re.search(r"\bATTACH\b", requete, re.I):
            return o.ko("ATTACH est interdit.")
        lecture = mot in ("SELECT", "WITH", "PRAGMA", "EXPLAIN")
        if not lecture and not ecriture:
            return o.ko("Requête d'écriture : coche « Autoriser l'écriture » pour l'exécuter.")
        if mot == "PRAGMA" and "=" in requete and not ecriture:
            return o.ko("Cette instruction PRAGMA modifie la base : coche « Autoriser l'écriture ».")
        cn = sqlite3.connect(("file:%s?mode=rw" if (ecriture or not lecture) else "file:%s?mode=ro") % chemin, uri=True, timeout=10)
        try:
            cur = cn.execute(requete)                       # une seule instruction : sqlite3 refuse les requêtes multiples
            rows = _lignes(cur, 1000) if cur.description else []
            cn.commit()
            return o.ok(rows=rows, rowcount=max(cur.rowcount, 0) if not cur.description else len(rows))
        except sqlite3.Error as ex:
            return o.ko("Erreur SQL : %s" % ex)
        finally:
            cn.close()
