# -*- coding: utf-8 -*-
"""
classes_ui.py — classe réelle du joueur (mixin pour FixedDynamicQuizApp)

  * classe_reelle()            : classe du profil (CP … 3ème année) ou None si elle n'est pas enregistrée
  * page_classe_requise()      : écran « module verrouillé » (Niveaux d'activités / Sujets casse-tête sans classe)
  * activites_classe()         : activités de la classe, avec rang requis et état (débloquée ou non)
  * synchroniser_identite()    : envoie nom, classe, niveau, âge, sexe au serveur (file d'attente si hors ligne)

Dans l'application, `niveau_utilisateur` contient la CLASSE RÉELLE (ex. « 6ème ») et `classe_utilisateur` la catégorie
(Primaire, Collège, Lycée, MPC). Les deux sont obligatoires dans le profil.
"""
from defis_classes import (activites_de, casse_tetes_de, normaliser_classe)

CYAN, MAG, VERT, AMBRE, ROUGE = "#00f0ff", "#ff2bd6", "#39ff88", "#ffb000", "#ff3b5c"


class FonctionsClasses:

    def classe_reelle(self):
        return normaliser_classe(getattr(self, "niveau_utilisateur", ""))

    def _index_rang(self):
        try:
            return int(self.determiner_rang_et_details()[3])
        except Exception:
            return 0

    def activites_classe(self):
        """[(activité, débloquée)] pour la classe du joueur."""
        idx = self._index_rang()
        return [(a, idx >= a["rang"]) for a in activites_de(self.classe_reelle())]

    def casse_tetes_classe(self):
        return casse_tetes_de(self.classe_reelle())

    def compteur_activites(self):
        """(débloquées, total) pour l'accueil ; (0, 0) si la classe n'est pas enregistrée."""
        liste = self.activites_classe()
        return sum(1 for _, ok in liste if ok), len(liste)

    # ------------------------------------------------------------------ module bloqué : profil incomplet
    def page_classe_requise(self, titre, module):
        sous = ("[b]%s est verrouillé.[/b]\nCe module propose des contenus propres à [b]ta classe réelle[/b]. "
                "Enregistre-la dans ton profil (classe + niveau) pour le débloquer." % module)
        items = [
            {"t": "Module verrouillé", "d": "Aucune classe enregistrée dans ton profil.", "i": "🔒", "col": ROUGE, "etat": "lock",
             "msg": "Renseigne ta classe dans ton profil pour débloquer ce module."},
            {"t": "Compléter mon profil", "d": "Nom, classe, niveau, âge, sexe.", "i": "🪪", "col": AMBRE,
             "cb": lambda: self.afficher_formulaire_modification_infos(None)},
        ]
        return self.page_menu(titre, sous, [("Profil à compléter", items)], retour=lambda: self.afficher_menu_principal_modes())

    def message_classe_requise_kivy(self, module):
        """Secours (ancien écran Kivy) : même règle, sans la surcouche de pages."""
        self.nettoyer_boutons_bas()
        self.scroll_texte.size_hint_y = 0.32
        self.scroll_interaction.size_hint_y = 0.68
        self.interaction_layout.clear_widgets()
        self.info_label.text = module
        self.question_label.text = (f"{module} est verrouillé.\n\nEnregistre ta classe réelle dans ton profil "
                                    "(classe + niveau) pour débloquer des contenus adaptés à ta classe.")
        from en_ligne import bouton, etiquette  # noqa: F401  (import tardif : évite un cycle au chargement)
        self.interaction_layout.add_widget(bouton("Compléter mon profil", (0.2, 0.7, 0.4, 1),
                                                  lambda: self.afficher_formulaire_modification_infos(None), h=54, font="18sp"))
        self.interaction_layout.add_widget(bouton("« Revenir à l'Accueil", (0.75, 0.2, 0.2, 1), self.afficher_menu_principal_modes, h=50))
        self._fixer_hauteur()

    # ------------------------------------------------------------------ profil -> serveur
    def synchroniser_identite(self, force=False):
        """Répercute sur le serveur toute modification du profil (nom, classe, niveau, âge, sexe).
        Hors ligne ou serveur injoignable : la mise à jour est gardée (profil_a_envoyer) et partira dès la reconnexion."""
        self.profil_a_envoyer = True
        try:
            self.sauvegarder_donnees_locales()
        except Exception:
            pass
        if not getattr(self, "jeton_compte", "") or not getattr(self, "en_ligne", False):
            return False
        corps = {"nom": self.nom_utilisateur, "niveau_utilisateur": self.niveau_utilisateur,
                 "classe_utilisateur": self.classe_utilisateur, "age": str(getattr(self, "age_utilisateur", "") or ""),
                 "sexe": getattr(self, "sexe_utilisateur", "") or ""}

        def ok(_r):
            self.profil_a_envoyer = False
            try:
                self.sauvegarder_donnees_locales()
            except Exception:
                pass

        self.api("/api/compte/profil", corps, ok=ok, err=lambda m: None, timeout=8)     # échec : on réessaiera à la reconnexion
        return True
