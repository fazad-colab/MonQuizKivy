# -*- coding: utf-8 -*-
"""
compte_pages.py — tout le parcours « compte » en PAGES plein écran : accueil, inscription, connexion,
vérification de l'e-mail, identifiant, mon compte, déconnexion, informations personnelles (nom, classe, âge, sexe,
île, e-mail, mot de passe), consultation des données et demande libre à l'assistant.

Les règles de validation et les appels serveur sont exactement ceux des anciens écrans ; seule la présentation change.
Les anciens écrans restent le secours quand la surcouche n'est pas prête.
"""
import json
from types import SimpleNamespace

from comptes_ui import ILES, RE_EMAIL

LIBELLES_ILES = [lib for _, lib in ILES]
VAL_ILE = {lib: val for val, lib in ILES}
LIB_ILE = {val: lib for val, lib in ILES}
NIVEAUX = ["CP", "CE1", "CE2", "CM1", "CM2", "6ème", "5ème", "4ème", "3ème", "2nde", "1ère", "Terminale", "1ère année", "2ème année", "3ème année"]
CLASSES = ["Primaire", "Collège", "Lycée", "MPC"]
CATEGORIES_LIBRES = ["Résumé du chapitre", "Question", "Infos sur la matière", "Infos du chapitre", "Autre"]


class MsgPage:
    """Remplace l'étiquette de message des anciens écrans : _message(lbl, texte) écrit dans la page."""

    def __init__(self, ov):
        self.ov = ov
        self._ok = False

    @property
    def color(self):
        return (1, 1, 1, 1)

    @color.setter
    def color(self, v):
        self._ok = v[0] < 0.6                      # vert (0.4, 1, 0.6) = succès, rouge (1, 0.45, 0.5) = erreur

    @property
    def text(self):
        return ""

    @text.setter
    def text(self, t):
        self.ov.js("PG.msg(%s,%s)" % (json.dumps(t, ensure_ascii=False), "true" if self._ok else "false"))


class FonctionsComptePages:

    def _msg(self):
        return MsgPage(self.locky_overlay)

    def _fermer_page(self):
        """Quitte la page pour montrer un écran Kivy (popup, jeu…)."""
        self._page_courante_active = False
        self.locky_overlay.regler_mode("avatar")

    # ------------------------------------------------------------------ accueil du compte
    def page_accueil_compte(self):
        migration = bool(getattr(self, "nom_utilisateur", ""))
        sous = ("Ton profil n'est pas encore relié à un compte sécurisé. Crée-en un pour [b]sauvegarder ta progression[/b] et jouer en ligne, "
                "ou retrouve ton compte existant.") if migration else \
               ("Bienvenue sur [b]Math Quiz Comores[/b] ! Crée ton compte pour sauvegarder ta progression et jouer en ligne, "
                "ou retrouve ton compte existant.")
        items = [
            {"t": "Créer mon compte", "d": "Nom, île, e-mail et mot de passe : deux minutes.", "i": "✨", "col": "#39ff88", "tag": "NOUVEAU",
             "cb": lambda: self.afficher_formulaire_inscription()},
            {"t": "J'ai déjà un compte", "d": "Retrouve ton profil et ta progression.", "i": "🔑", "col": "#00f0ff",
             "cb": lambda: self.afficher_formulaire_connexion()},
            {"t": "Continuer hors ligne", "d": "Sans compte : pas de classement ni de salles en ligne.", "i": "📴", "col": "#ffb000",
             "cb": lambda: self._continuer_hors_ligne()},
        ]
        return self.page_menu("Math Quiz Comores", sous, [("Commencer", items)], btns=[])

    # ------------------------------------------------------------------ inscription
    def page_inscription(self):
        def valider(d):
            nom = " ".join(d["nom"].split())
            ile = VAL_ILE.get(d["ile"], "")
            mail = d["email"].strip().lower()
            msg = self._msg()
            if len(nom) < 2:
                return self._message(msg, "Entre ton nom (2 caractères minimum).")
            if not ile:
                return self._message(msg, "Choisis ton île de résidence.")
            if not RE_EMAIL.match(mail):
                return self._message(msg, "Adresse e-mail invalide.")
            if len(d["mdp"]) < 6:
                return self._message(msg, "Le mot de passe doit contenir au moins 6 caractères.")
            if d["mdp"] != d["mdp2"]:
                return self._message(msg, "Les deux mots de passe sont différents.")

            def succes(res):
                self.consentement = True
                self._sauver_prefs_reseau()
                self._jeton_attente = res["jeton"]
                self._email_envoye = res.get("email_envoye")
                self.identifiant_joueur = res["identifiant"]
                self.nom_utilisateur, self.ile_utilisateur, self.email_utilisateur = nom, ile, mail
                if res.get("verification_requise") or res.get("email_envoye"):
                    self.afficher_verification_email(obligatoire=bool(res.get("verification_requise")), nouveau=True)
                else:
                    self._fermer_page()
                    self._adopter_jeton({"identifiant": res["identifiant"], "nom": nom, "ile": ile, "email": mail}, nouveau=True)
            self._envoyer_compte("/api/inscription", {"nom": nom, "ile": ile, "email": mail, "mot_de_passe": d["mdp"]}, msg, succes)

        form = {"champs": [
            {"id": "nom", "l": "Ton nom", "ph": "Ex : Zi", "ac": "name"},
            {"id": "ile", "l": "Île de résidence", "t": "select", "opts": LIBELLES_ILES},
            {"id": "email", "l": "E-mail de vérification", "t": "email", "ph": "ton@email.com", "ac": "email"},
            {"id": "mdp", "l": "Mot de passe (6 caractères minimum)", "t": "password", "ac": "new-password"},
            {"id": "mdp2", "l": "Confirme le mot de passe", "t": "password", "ac": "new-password"}],
            "note": "En créant un compte, tu acceptes que ton profil (nom, île, e-mail, progression) soit enregistré sur le serveur Math Quiz Comores.",
            "boutons": [{"k": "go", "l": "CRÉER MON COMPTE", "c": "ok"}]}
        return self.page_menu("Créer mon compte", "Tous les champs sont obligatoires.", form=form, form_cb={"go": valider},
                              retour=lambda: self.afficher_accueil_compte(), btns=[])

    # ------------------------------------------------------------------ connexion
    def page_connexion(self):
        def valider(d):
            nom = " ".join(d["nom"].split())
            ident = d["ident"].strip().lower()
            mail = d["email"].strip().lower()
            ile = VAL_ILE.get(d["ile"], "")
            msg = self._msg()
            if len(nom) < 2 or not ident or not d["mdp"]:
                return self._message(msg, "Remplis le nom, l'identifiant et le mot de passe.")
            if not RE_EMAIL.match(mail):
                return self._message(msg, "Adresse e-mail invalide.")
            if not ile:
                return self._message(msg, "Choisis ton île de résidence.")

            def succes(res):
                self._jeton_attente = res["jeton"]
                self._email_envoye = res.get("email_envoye")
                if res.get("connecte"):
                    self._fermer_page()
                    self._adopter_jeton(res["compte"], nouveau=False)
                else:
                    self.afficher_verification_email(obligatoire=True, nouveau=False)
            self._envoyer_compte("/api/connexion", {"nom": nom, "identifiant": ident, "mot_de_passe": d["mdp"], "email": mail, "ile": ile}, msg, succes)

        form = {"champs": [
            {"id": "nom", "l": "Ton nom", "ac": "name"},
            {"id": "ident", "l": "Ton identifiant", "ph": "ex : id123456", "ac": "username"},
            {"id": "mdp", "l": "Ton mot de passe", "t": "password", "ac": "current-password"},
            {"id": "email", "l": "E-mail de vérification", "t": "email", "ac": "email"},
            {"id": "ile", "l": "Île de résidence", "t": "select", "opts": LIBELLES_ILES}],
            "boutons": [{"k": "go", "l": "ME CONNECTER", "c": "ok"}]}
        return self.page_menu("Retrouver mon compte", "Saisis [b]exactement[/b] les informations de ton inscription.", form=form,
                              form_cb={"go": valider}, retour=lambda: self.afficher_accueil_compte(), btns=[])

    # ------------------------------------------------------------------ vérification de l'e-mail
    def page_verification(self, obligatoire, nouveau):
        def valider(d):
            code = "".join(ch for ch in d["code"] if ch.isdigit())
            msg = self._msg()
            if len(code) != 6:
                return self._message(msg, "Le code contient exactement 6 chiffres.")
            if self._requete_compte:
                return
            self._requete_compte = True
            self._message(msg, "Vérification…", erreur=False)

            def ok(res):
                self._requete_compte = False
                self._fermer_page()
                self._adopter_jeton(res["compte"], nouveau=nouveau)

            def err(m):
                self._requete_compte = False
                self._message(msg, str(m))
            self.api("/api/verifier_email", {"code": code}, ok=ok, err=err, timeout=12, jeton=self._jeton_attente)

        def renvoyer(d):
            msg = self._msg()
            self.api("/api/renvoyer_code", {}, jeton=self._jeton_attente, timeout=12,
                     ok=lambda r: self._message(msg, "Nouveau code envoyé." if r.get("email_envoye") else "L'envoi d'e-mails est indisponible pour l'instant.",
                                                erreur=not r.get("email_envoye")),
                     err=lambda m: self._message(msg, str(m)))

        def plus_tard(d):
            self._fermer_page()
            self._adopter_jeton({"identifiant": self.identifiant_joueur, "nom": self.nom_utilisateur, "ile": self.ile_utilisateur,
                                 "email": self.email_utilisateur}, nouveau=nouveau)
        boutons = [{"k": "go", "l": "VALIDER LE CODE", "c": "ok"}, {"k": "renvoi", "l": "RENVOYER LE CODE"}]
        cbs = {"go": valider, "renvoi": renvoyer}
        if not obligatoire:
            boutons.append({"k": "tard", "l": "PLUS TARD"})
            cbs["tard"] = plus_tard
        form = {"champs": [{"id": "code", "l": "Code à 6 chiffres", "ph": "000000", "inp": "numeric", "max": 6, "ac": "one-time-code", "chiffres": True}], "boutons": boutons}
        ouvert = self.page_menu("Vérification de l'e-mail", "Un code à [b]6 chiffres[/b] vient d'être envoyé à ton adresse e-mail. Pense à regarder dans les courriers indésirables.",
                                form=form, form_cb=cbs, retour=lambda: self.afficher_accueil_compte(), btns=[])
        if ouvert and getattr(self, "_email_envoye", None) is False:        # le serveur n'a pas réussi à envoyer l'e-mail : on le dit tout de suite
            self.locky_overlay.js("PG.msg(%s,false)" % json.dumps("L'e-mail n'a pas pu être envoyé pour le moment. Touche « RENVOYER LE CODE » dans un instant ; si cela continue, contacte le développeur.", ensure_ascii=False))
        self._email_envoye = None
        return ouvert

    # ------------------------------------------------------------------ identifiant du nouveau compte
    def page_identifiant(self, identifiant):
        items = [
            {"t": "Copier mon identifiant", "d": "Garde-le : il sert à te reconnecter.", "i": "📋", "col": "#00f0ff",
             "cb": lambda: (self.copier_identifiant(), self._page_remettre(), self.locky_overlay.js("PG.toast('Identifiant copié ✔')"))},
            {"t": "Continuer", "d": "Ouvrir le menu principal.", "i": "🚀", "col": "#39ff88", "cb": lambda: self.afficher_menu_principal_modes()},
        ]
        return self.page_menu("Compte prêt", f"Félicitations [b]{self.nom_utilisateur}[/b] ! Ton identifiant unique et permanent est :", [("Suite", items)],
                              gros=str(identifiant), btns=[])

    def _page_remettre(self):
        """Une action rapide (copie…) ne doit pas fermer la page courante."""
        self._page_ouverte = True

    # ------------------------------------------------------------------ mon compte
    def page_mon_compte(self, confirmer=False):
        if self.jeton_compte:
            infos = [["Nom", self.nom_utilisateur], ["Identifiant", self.identifiant_joueur], ["Île", LIB_ILE.get(self.ile_utilisateur, self.ile_utilisateur) or "—"],
                     ["E-mail", self.email_utilisateur or "—"]]
            if confirmer:
                items = [
                    {"t": "Confirmer la déconnexion", "d": "Ce téléphone sera vidé de ta progression (elle reste sur ton compte, sauf ce qui n'a pas encore été synchronisé).",
                     "i": "🔓", "col": "#ff3b5c", "cb": lambda: self._deconnecter()},
                    {"t": "Annuler", "d": "Rester connecté.", "i": "↩️", "col": "#00f0ff", "cb": lambda: self.afficher_mon_compte()},
                ]
            else:
                items = [
                    {"t": "Informations personnelles", "d": "Nom, classe, âge, sexe, île, e-mail, mot de passe.", "i": "✏️", "col": "#ffb000", "cb": lambda: self.afficher_infos_perso()},
                    {"t": "Consulter mes données", "d": "Tout ce qui est enregistré sur ton profil.", "i": "📄", "col": "#00f0ff", "cb": lambda: self.afficher_donnees_utilisateur(None)},
                    {"t": "Copier mon identifiant", "d": self.identifiant_joueur, "i": "🆔", "col": "#9d6bff",
                     "cb": lambda: (self.copier_identifiant(), self._page_remettre(), self.locky_overlay.js("PG.toast('Identifiant copié ✔')"))},
                    {"t": "Se déconnecter", "d": "Quitter ce compte sur ce téléphone.", "i": "🚪", "col": "#ff3b5c", "cb": lambda: self.afficher_mon_compte(True)},
                ]
            return self.page_menu("Mon compte", "Connecté et synchronisé avec le serveur.", [("Actions", items)], infos=infos,
                                  retour=lambda: self.afficher_menu_principal_modes())
        items = [{"t": "Créer / retrouver mon compte", "d": "Débloque le classement, les salles et la sauvegarde.", "i": "🔑", "col": "#39ff88",
                  "cb": lambda: self.afficher_accueil_compte()}]
        return self.page_menu("Mon compte", "Aucun compte relié : les fonctions en ligne (classement, salles, sauvegarde) sont désactivées.",
                              [("Compte", items)], retour=lambda: self.afficher_menu_principal_modes())

    # ------------------------------------------------------------------ informations personnelles
    def page_infos_perso(self):
        items = [
            {"t": "Nom, classe, âge, sexe", "d": "Ton profil de joueur.", "i": "🪪", "col": "#ffb000", "cb": lambda: self.afficher_formulaire_modification_infos(None)},
            {"t": "Île de résidence", "d": LIB_ILE.get(self.ile_utilisateur, "—"), "i": "🏝️", "col": "#00f0ff", "cb": lambda: self._si_compte(self.afficher_modifier_ile)},
            {"t": "Adresse e-mail", "d": self.email_utilisateur or "—", "i": "✉️", "col": "#ff2bd6", "cb": lambda: self._si_compte(self.afficher_modifier_email)},
            {"t": "Mot de passe", "d": "Le changer en toute sécurité.", "i": "🔒", "col": "#39ff88", "cb": lambda: self._si_compte(self.afficher_modifier_mdp)},
        ]
        return self.page_menu("Informations personnelles", "Choisis ce que tu veux modifier.", [("Mon profil", items)],
                              retour=lambda: self.afficher_mon_compte())

    def _si_compte(self, f):
        if not getattr(self, "jeton_compte", ""):
            self._page_remettre()
            self.locky_overlay.js("PG.toast('Connecte-toi à un compte pour modifier cette information')")
            return
        f()

    def page_modifier_infos(self):
        def valider(d):
            msg = self._msg()
            if d["niveau"] not in NIVEAUX:
                return self._message(msg, "Choisis une classe dans la liste.")
            if d["classe"] not in CLASSES:
                return self._message(msg, "Choisis un niveau dans la liste.")
            self.nom_utilisateur = " ".join(d["nom"].split()) or self.nom_utilisateur
            self.niveau_utilisateur, self.classe_utilisateur = d["niveau"], d["classe"]
            self.age_utilisateur, self.sexe_utilisateur = d["age"], d["sexe"]
            self.sauvegarder_donnees_locales()
            self._message(msg, "Modifications enregistrées ✔", erreur=False)
        form = {"champs": [
            {"id": "nom", "l": "Nom d'utilisateur", "v": getattr(self, "nom_utilisateur", ""), "ac": "name"},
            {"id": "niveau", "l": "Classe", "t": "select", "opts": NIVEAUX, "v": getattr(self, "niveau_utilisateur", "")},
            {"id": "classe", "l": "Niveau", "t": "select", "opts": CLASSES, "v": getattr(self, "classe_utilisateur", "")},
            {"id": "age", "l": "Âge", "t": "number", "inp": "numeric", "max": 3, "v": str(getattr(self, "age_utilisateur", "") or "")},
            {"id": "sexe", "l": "Sexe", "t": "select", "opts": ["Masculin", "Féminin"], "v": getattr(self, "sexe_utilisateur", "")}],
            "boutons": [{"k": "go", "l": "ENREGISTRER", "c": "ok"}]}
        return self.page_menu("Mon profil de joueur", "Modifie tes informations puis enregistre.", form=form, form_cb={"go": valider},
                              retour=lambda: self.afficher_infos_perso())

    def page_modifier_mdp(self):
        def valider(d):
            msg = self._msg()
            if not d["ancien"]:
                return self._message(msg, "Saisis ton mot de passe actuel.")
            if len(d["nouveau"]) < 6:
                return self._message(msg, "Le nouveau mot de passe doit contenir au moins 6 caractères.")
            if d["nouveau"] != d["nouveau2"]:
                return self._message(msg, "Les deux nouveaux mots de passe sont différents.")
            if d["nouveau"] == d["ancien"]:
                return self._message(msg, "Le nouveau mot de passe doit être différent de l'ancien.")
            self._envoyer_compte("/api/compte/mot_de_passe", {"ancien": d["ancien"], "nouveau": d["nouveau"]}, msg,
                                 lambda res: (self._message(msg, "Mot de passe modifié ✔", erreur=False), self.afficher_infos_perso()))
        form = {"champs": [
            {"id": "ancien", "l": "Mot de passe actuel", "t": "password", "ac": "current-password"},
            {"id": "nouveau", "l": "Nouveau mot de passe (6 caractères minimum)", "t": "password", "ac": "new-password"},
            {"id": "nouveau2", "l": "Confirme le nouveau mot de passe", "t": "password", "ac": "new-password"}],
            "boutons": [{"k": "go", "l": "ENREGISTRER LE MOT DE PASSE", "c": "ok"}]}
        return self.page_menu("Changer le mot de passe", "Saisis ton mot de passe actuel puis le nouveau.", form=form, form_cb={"go": valider},
                              retour=lambda: self.afficher_infos_perso())

    def page_modifier_email(self):
        def valider(d):
            msg = self._msg()
            mail = d["email"].strip().lower()
            if not RE_EMAIL.match(mail):
                return self._message(msg, "Adresse e-mail invalide.")
            if not d["mdp"]:
                return self._message(msg, "Saisis ton mot de passe actuel.")

            def succes(res):
                self.email_utilisateur = mail
                self.sauvegarder_donnees_locales()
                self._jeton_attente = self.jeton_compte
                self.afficher_verification_email(obligatoire=False, nouveau=False)
            self._envoyer_compte("/api/compte/email", {"email": mail, "mot_de_passe": d["mdp"]}, msg, succes)
        form = {"champs": [
            {"id": "email", "l": "Nouvelle adresse e-mail", "t": "email", "ac": "email"},
            {"id": "mdp", "l": "Mot de passe actuel", "t": "password", "ac": "current-password"}],
            "note": "Un code de vérification sera envoyé à la nouvelle adresse.",
            "boutons": [{"k": "go", "l": "CHANGER L'E-MAIL", "c": "ok"}]}
        return self.page_menu("Changer l'e-mail", f"E-mail actuel : [b]{self.email_utilisateur or '—'}[/b]", form=form, form_cb={"go": valider},
                              retour=lambda: self.afficher_infos_perso())

    def page_modifier_ile(self):
        def valider(d):
            msg = self._msg()
            ile = VAL_ILE.get(d["ile"], "")
            if not ile:
                return self._message(msg, "Choisis une île.")

            def succes(res):
                self.ile_utilisateur = ile
                self.sauvegarder_donnees_locales()
                self.afficher_infos_perso()
            self._envoyer_compte("/api/compte/ile", {"ile": ile}, msg, succes)
        form = {"champs": [{"id": "ile", "l": "Île de résidence", "t": "select", "opts": LIBELLES_ILES, "v": LIB_ILE.get(self.ile_utilisateur, "")}],
                "boutons": [{"k": "go", "l": "ENREGISTRER L'ÎLE", "c": "ok"}]}
        return self.page_menu("Changer l'île", f"Île actuelle : [b]{LIB_ILE.get(self.ile_utilisateur, '—')}[/b]", form=form, form_cb={"go": valider},
                              retour=lambda: self.afficher_infos_perso())

    # ------------------------------------------------------------------ consulter mes données
    def page_donnees(self):
        def v(x):
            return str(x) if x not in (None, "") else "—"
        rang = self.determiner_rang_et_details()[0].strip()
        tot = sum(s[1] for s in self.stats_chapitres.values())
        ok = sum(s[0] for s in self.stats_chapitres.values())
        infos = [["Nom", v(self.nom_utilisateur)], ["Identifiant", v(self.identifiant_joueur)], ["E-mail", v(self.email_utilisateur)],
                 ["Île", v(LIB_ILE.get(self.ile_utilisateur, self.ile_utilisateur))], ["Classe", v(self.niveau_utilisateur)],
                 ["Niveau", v(self.classe_utilisateur)], ["Âge", v(self.age_utilisateur)], ["Sexe", v(self.sexe_utilisateur)],
                 ["Rang", rang], ["Points de rang", int(self.points_de_rang)], ["XP", self.xp], ["Niveau de profil", self.niveau_profil],
                 ["Réponses données", tot], ["Bonnes réponses", ok], ["Jours connectés", self.jours_connectes],
                 ["Compte", "relié au serveur" if self.jeton_compte else "hors ligne"]]
        return self.page_menu("Mes données", "Voici ce que l'application garde sur ton profil.", infos=infos,
                              retour=lambda: self.afficher_mon_compte())

    # ------------------------------------------------------------------ demande libre à l'assistant
    def page_requete_libre(self):
        def valider(d):
            msg = self._msg()
            if not d["texte"].strip():
                return self._message(msg, "Écris ta demande avant d'envoyer.")
            self.saisie_requete_libre = SimpleNamespace(text=d["texte"])
            self.categorie_selectionnee = d["cat"] or "Autre"
            self.historique_dialogue = []
            self._fermer_page()                         # la réponse s'affiche sur l'écran de l'assistant
            self.nettoyer_boutons_bas()
            self.envoyer_requete_utilisateur_api(None)
        form = {"champs": [
            {"id": "texte", "l": "Ton sujet, ton chapitre ou ta question", "t": "area", "ph": "Ex : intégrales, thermodynamique, ou une question précise…"},
            {"id": "cat", "l": "Catégorie", "t": "select", "opts": CATEGORIES_LIBRES, "v": "Question"}],
            "boutons": [{"k": "go", "l": "ENVOYER MA DEMANDE", "c": "ok"}]}
        return self.page_menu("Requêtes & suggestions libres", "Dis à l'assistant ce que tu veux travailler ou comprendre.", form=form,
                              form_cb={"go": valider}, retour=lambda: self.etape_selection_mode(getattr(self, "classe_choisie", "")),
                              drawer=self._drawer_ia())
