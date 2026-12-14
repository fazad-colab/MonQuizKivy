# -*- coding: utf-8 -*-
"""
recuperation_ui.py — récupération de compte (mixin pour FixedDynamicQuizApp)

Parcours complet
----------------
 1. Écran « Retrouver mon compte » : e-mail + mot de passe. En bas : « Mot de passe oublié ? E-mail oublié ? Clique ici »
    -> ouvre le site Omnimath (page /mot-de-passe-oublie du serveur).
 2. Sur le site : l'utilisateur saisit son e-mail (ou identifiant + nom + île s'il a oublié l'e-mail). Rien n'est affiché sur le compte ;
    si les informations correspondent, un e-mail « Connectez-vous à Math Quiz Arène des Maths » est envoyé avec un bouton « Se connecter ».
 3. Le bouton ouvre l'application par le lien omnimath://connexion?t=JETON. L'application échange ce lien (usage unique, 10 minutes)
    contre une session : l'utilisateur est directement connecté, puis une fenêtre lui demande son NOUVEAU mot de passe.

Pour que le bouton ouvre l'application, le manifeste Android doit déclarer le schéma « omnimath » (voir LISEZ_MOI_INTEGRATION.md,
section buildozer.spec).
"""
import re
import webbrowser

from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.utils import platform

from en_ligne import CYAN, PANEL2, ROUGE, VERT, bouton, champ, etiquette

RE_TOKEN = re.compile(r"^[A-Za-z0-9_\-]{20,100}$")
SCHEMA = "omnimath://"


class FonctionsRecuperation:

    def recup_init(self):
        self._recup_token_attente = ""
        self._recup_ticket = ""
        self._recup_en_cours = False
        Clock.schedule_once(lambda dt: self.recup_demarrer(), 2.5)

    # ------------------------------------------------------------------ « Mot de passe oublié ? » -> site Omnimath
    def url_mdp_oublie(self):
        return str(getattr(self, "url_serveur", "") or "https://fazadnassur.pythonanywhere.com").rstrip("/") + "/mot-de-passe-oublie"

    def ouvrir_mdp_oublie(self, *args):
        if not getattr(self, "en_ligne", False):
            self.toast("Active Internet pour ouvrir le site Omnimath.", 3)
            return
        try:
            webbrowser.open(self.url_mdp_oublie())
        except Exception:
            self.toast("Impossible d'ouvrir le navigateur : va sur " + self.url_mdp_oublie(), 5)

    # ------------------------------------------------------------------ lien reçu par e-mail
    def recup_demarrer(self):
        """Écoute les liens omnimath://connexion?t=… (application lancée par le lien, ou déjà ouverte)."""
        if platform != "android":
            return
        try:
            from android import activity                               # fourni par python-for-android
            activity.bind(on_new_intent=self._recup_intent)
        except Exception:
            pass
        try:
            from jnius import autoclass
            activite = autoclass("org.kivy.android.PythonActivity").mActivity
            self._recup_intent(activite.getIntent())
        except Exception:
            pass

    def _recup_intent(self, intent):
        try:
            data = intent.getDataString() if intent is not None else None
        except Exception:
            data = None
        if not data or not str(data).startswith(SCHEMA):
            return
        m = re.search(r"[?&]t=([A-Za-z0-9_\-]+)", str(data))
        if m:
            Clock.schedule_once(lambda dt: self.recup_traiter_lien(m.group(1)), 0.3)

    def recup_traiter_lien(self, token):
        if not RE_TOKEN.match(str(token or "")) or self._recup_en_cours:
            return
        if not getattr(self, "en_ligne", False):                      # pas d'Internet : on garde le lien et on réessaie dès le retour du réseau
            self._recup_token_attente = token
            self.toast("Lien reçu : connecte-toi à Internet pour terminer la connexion.", 4)
            return
        self._recup_token_attente = ""
        self._recup_en_cours = True
        self.toast("Connexion à ton compte…", 2)

        def fini():
            self._recup_en_cours = False

        def ok(res):
            fini()
            compte = res.get("compte") or {}
            if self.jeton_compte and compte.get("identifiant") and compte["identifiant"] != self.identifiant_joueur:
                self._vider_profil_local()                           # un autre compte était connecté sur ce téléphone
            self._jeton_attente = res["jeton"]
            self._recup_ticket = res.get("ticket", "")
            self._adopter_jeton(compte, nouveau=False)               # connecté directement, progression récupérée
            Clock.schedule_once(lambda dt: self.recup_fenetre_mdp(), 0.7)

        def err(msg):
            fini()
            self.toast(str(msg), 5)
        self.api("/api/lien/echanger", {"token": token}, ok=ok, err=err, timeout=12)

    def recup_reessayer(self):
        """Appelé quand la connexion Internet revient."""
        if self._recup_token_attente:
            self.recup_traiter_lien(self._recup_token_attente)

    def _vider_profil_local(self):
        self.nom_utilisateur = self.ile_utilisateur = self.email_utilisateur = ""
        self.classe_utilisateur = self.niveau_utilisateur = ""
        self.points_de_rang = self.xp = self.xp_mascotte = 0
        self.niveau_profil = self.niveau_mascotte = 1
        self.historique_scores = []
        for k in list(self.stats_chapitres):
            self.stats_chapitres[k] = [0, 0]
        try:
            self.cache_effacer()
        except Exception:
            pass

    # ------------------------------------------------------------------ fenêtre « nouveau mot de passe »
    def recup_fenetre_mdp(self):
        if not self._recup_ticket:
            return
        c = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        c.add_widget(etiquette("Tu es connecté ✔\nChoisis maintenant ton nouveau mot de passe.", taille="15sp"))
        f1 = self._champ_mdp("Nouveau mot de passe (6 caractères minimum)")
        f2 = self._champ_mdp("Confirme le nouveau mot de passe")
        msg = etiquette("", taille="13sp")
        p = self._popup("Nouveau mot de passe", c, (0.92, 0.72), fermable=False)
        c.add_widget(f1)
        c.add_widget(f2)
        c.add_widget(self._bouton_voir_mdp(f1, f2))
        c.add_widget(msg)

        def enregistrer():
            if len(f1.text) < 6:
                return self._message(msg, "6 caractères minimum.")
            if f1.text != f2.text:
                return self._message(msg, "Les deux mots de passe sont différents.")
            self._message(msg, "Enregistrement…", erreur=False)

            def ok(_r):
                self._recup_ticket = ""
                p.dismiss()
                self.toast("Mot de passe modifié ✔", 3)

            self.api("/api/lien/nouveau_mdp", {"ticket": self._recup_ticket, "nouveau": f1.text}, ok=ok,
                     err=lambda m: self._message(msg, str(m)), timeout=12)

        def plus_tard():
            self._recup_ticket = ""
            p.dismiss()
        c.add_widget(bouton("Enregistrer le mot de passe", VERT, enregistrer, h=50, neon=VERT))
        c.add_widget(bouton("Plus tard", PANEL2, plus_tard, h=42, font="14sp"))
        p.open()
