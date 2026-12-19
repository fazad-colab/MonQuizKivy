# -*- coding: utf-8 -*-
"""
comptes_ui.py — création / récupération de compte (mixin pour FixedDynamicQuizApp)

Première ouverture de l'application :
    * « Créer mon compte »     : nom, île de résidence, e-mail de vérification, mot de passe
    * « J'ai déjà un compte »  : nom, identifiant, mot de passe, e-mail de vérification, île
    * « Continuer hors-ligne » : ancien fonctionnement (prénom seul, aucune fonction en ligne)

Tout est contrôlé par le serveur Flask (flask_app.py) : le mot de passe n'est jamais stocké en clair,
l'application ne garde qu'un jeton de session, et chaque appel suivant est authentifié par ce jeton.
"""
import re



RE_EMAIL = re.compile(r"^[A-Za-z0-9._%+\-]{1,64}@[A-Za-z0-9.\-]{1,190}\.[A-Za-z]{2,24}$")

# (valeur envoyée au serveur, libellé affiché) — doit rester identique à ILES dans flask_app.py
ILES = (
    ("Ngazidja", "Grande Comore (Ngazidja)"),
    ("Ndzuani", "Anjouan (Ndzuani)"),
    ("Mwali", "Mohéli (Mwali)"),
    ("Maore", "Mayotte (Maore)"),
    ("Autre", "Autre (hors des Comores)"),
)


class FonctionsComptes:

    # ------------------------------------------------------------------ état
    def init_comptes(self):
        self.jeton_compte = getattr(self, "jeton_compte", "")
        self.ile_utilisateur = getattr(self, "ile_utilisateur", "")
        self.email_utilisateur = getattr(self, "email_utilisateur", "")
        self.compte_hors_ligne = getattr(self, "compte_hors_ligne", False)
        self._jeton_attente = ""
        self._requete_compte = False

    def compte_requis(self):
        """True si l'écran de compte doit s'afficher : aucun nom enregistré, ou profil jamais relié à un compte."""
        if not getattr(self, "nom_utilisateur", ""):
            return True
        return not self.jeton_compte and not self.compte_hors_ligne

    # --------------------------------------------------------------- accueil
    def demander_nom_utilisateur(self):
        """Remplace l'ancienne saisie du prénom : choix créer / récupérer un compte."""
        self.afficher_accueil_compte()

    def afficher_accueil_compte(self, instance=None):
        self.page_accueil_compte()

    def _continuer_hors_ligne(self):
        self.compte_hors_ligne = True
        self.sauvegarder_donnees_locales()
        if getattr(self, "nom_utilisateur", ""):
            self.afficher_menu_principal_modes()
        else:
            self.demander_nom_utilisateur_hors_ligne()

    def _message(self, lbl, texte, erreur=True):
        lbl.color = (1, 0.45, 0.5, 1) if erreur else (0.4, 1, 0.6, 1)
        lbl.text = texte

    def _envoyer_compte(self, chemin, corps, lbl, succes, timeout=15):
        """Appel serveur protégé contre le double clic."""
        if self._requete_compte:
            return
        if not getattr(self, "en_ligne", False):
            self._message(lbl, "Pas de connexion Internet : active-la pour créer ou récupérer ton compte.")
            return
        self._requete_compte = True
        self._message(lbl, "Connexion au serveur…", erreur=False)

        def fini():
            self._requete_compte = False

        def ok(res):
            fini()
            succes(res)

        def err(msg):
            fini()
            self._message(lbl, str(msg))
        self.api(chemin, corps, ok=ok, err=err, timeout=timeout)

    # ----------------------------------------------------------- inscription
    def afficher_formulaire_inscription(self):
        self.page_inscription()

    # ------------------------------------------------------------- connexion
    def afficher_formulaire_connexion(self):
        self.page_connexion()

    # ------------------------------------------------------ vérification e-mail
    def afficher_verification_email(self, obligatoire=True, nouveau=True):
        self.page_verification(obligatoire, nouveau)

    # ----------------------------------------- compte accepté : profil local mis à jour
    def _adopter_jeton(self, compte, nouveau):
        """Le serveur a validé le compte : on garde le jeton et on récupère le profil (connexion sur un autre téléphone)."""
        self.jeton_compte = self._jeton_attente
        self._jeton_attente = ""
        self.compte_hors_ligne = False
        self.identifiant_joueur = compte.get("identifiant", self.identifiant_joueur)
        self.nom_utilisateur = compte.get("nom") or self.nom_utilisateur
        self.ile_utilisateur = compte.get("ile") or self.ile_utilisateur
        self.email_utilisateur = compte.get("email") or self.email_utilisateur
        if not nouveau:                                    # on ne perd jamais de progression : on garde le meilleur des deux
            self.points_de_rang = max(int(self.points_de_rang or 0), int(compte.get("points_de_rang") or 0))
            self.xp = max(int(self.xp or 0), int(compte.get("xp") or 0))
            self.niveau_profil = max(int(self.niveau_profil or 1), int(compte.get("niveau_profil") or 1))
            self.niveau_mascotte = max(int(self.niveau_mascotte or 1), int(compte.get("niveau_mascotte") or 1))
            self.xp_mascotte = max(int(self.xp_mascotte or 0), int(compte.get("xp_mascotte") or 0))
            self.classe_utilisateur = self.classe_utilisateur or compte.get("classe") or ""
            self.niveau_utilisateur = self.niveau_utilisateur or compte.get("niveau") or ""
            self.sexe_utilisateur = self.sexe_utilisateur or compte.get("sexe") or ""
            self.age_utilisateur = self.age_utilisateur or compte.get("age") or ""
            for chap, v in (compte.get("stats_chapitres") or {}).items():
                loc = self.stats_chapitres.get(chap)
                if isinstance(v, (list, tuple)) and len(v) == 2 and (not loc or v[1] > loc[1]):
                    self.stats_chapitres[chap] = [v[0], v[1]]
        self.sauvegarder_donnees_locales()
        self.rangs_resync()                                 # pas de popup de promotion pour un rang récupéré du serveur
        self.synchroniser_profil(force=True)
        if nouveau:
            self.afficher_popup_succes_identifiant(self.identifiant_joueur)
        else:
            self.toast(f"Bon retour {self.nom_utilisateur} !", 2.5)
            self.afficher_menu_principal_modes()

    # ------------------------------------------------------------- Mon compte
    def afficher_mon_compte(self, confirmer=False):
        self.page_mon_compte(confirmer)

    def _deconnecter(self):
        jeton = self.jeton_compte
        try:                                                   # dernier envoi de la progression des défis, PUIS déconnexion côté serveur
            self.suivi_deconnexion(jeton, lambda: self.api("/api/deconnexion", {}, timeout=6, jeton=jeton))
        except Exception:
            self.api("/api/deconnexion", {}, timeout=6)
        self.jeton_compte = ""
        self.compte_hors_ligne = False
        self.nom_utilisateur = self.identifiant_joueur = self.ile_utilisateur = self.email_utilisateur = ""
        self.classe_utilisateur = self.niveau_utilisateur = ""
        self.points_de_rang = self.xp = self.xp_mascotte = 0
        self.niveau_profil = self.niveau_mascotte = 1
        self.historique_scores = []
        for k in list(self.stats_chapitres):
            self.stats_chapitres[k] = [0, 0]
        try:
            self.cache_effacer()                                 # le cache appartient au compte
        except Exception:
            pass
        self.rangs_resync()
        self.sauvegarder_donnees_locales()
        self.afficher_accueil_compte()
