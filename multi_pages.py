# -*- coding: utf-8 -*-
"""
multi_pages.py — multijoueur, joueurs, salles et fenêtres réseau : TOUT en pages (WebView), plus aucun menu Kivy.

Mixin placé AVANT FonctionsEnLigne : ses méthodes remplacent les anciens écrans Kivy.
Les écrans de JEU (la question affichée) restent dans la zone de jeu ; seuls les menus et les bilans sont des pages.
"""
import json
from urllib.parse import quote

from kivy.clock import Clock
from kivy.core.clipboard import Clipboard

from latex_utils import latex_vers_texte
from moteur_quiz import PROGRESSION_OFFICIELLE, CLASSES
from pages_ui import CYAN, MAG, VERT, AMBRE, VIOLET, ROUGE, BLEU
from reseau_utils import MSG_PANNE, est_panne_serveur
import en_ligne as _en

GRIS = "#8888aa"


class FonctionsMultiPages:

    # ------------------------------------------------------------------ petits outils
    def _copier(self, texte, msg="Copié ✔"):
        try:
            Clipboard.copy(texte)
        except Exception as e:
            print("presse-papiers :", e)
        self.toast(msg)
        self.page_garder()

    def _form_msg(self, texte, ok=False):
        self.locky_overlay.js("PG.msg(%s,%s)" % (json.dumps(texte, ensure_ascii=False), "true" if ok else "false"))

    def _page_courante_titre(self):
        pile = self.__dict__.get("_nav_pile", [])
        return pile[-1]["titre"] if pile else ""

    # ------------------------------------------------------------------ compte requis (≠ pas d'Internet)
    def _page_compte_requis(self, pour):
        """Internet et le serveur fonctionnent, mais la fonction demande un compte : on l'explique et on propose de se connecter."""
        if self.en_ligne:
            etat = "Internet fonctionne et le serveur répond ✔"
        else:
            etat = "Internet semble coupé."
        self.page_dialogue("Connecte-toi à ton compte",
                           "%s\n\nMais pour %s, le serveur demande d'être connecté à un compte. Tu es actuellement en mode « sans compte »." % (etat, pour),
                           [("Se connecter / créer un compte", self.page_accueil_compte, VERT, "🔑"),
                            ("Plus tard", self.page_retour_ou_fermer, CYAN, "⏳")])

    def _err_compte(self, message, pour):
        """True (et affiche l'explication) si le serveur refuse parce qu'aucun compte n'est connecté."""
        t = str(message).lower()
        if "connexion requise" in t or ("session" in t and not getattr(self, "jeton_compte", "")):
            self._page_compte_requis(pour)
            return True
        return False

    # ------------------------------------------------------------------ fenêtres réseau (étaient des Popup Kivy)
    def _popup_hors_ligne(self):
        if self.en_ligne:
            return
        if getattr(self, "serveur_panne", False):             # Internet fonctionne : c'est le serveur qui est en panne
            self.toast(MSG_PANNE)
            return
        self.page_dialogue("Connexion Internet",
                           "Tu n'as pas de connexion Internet.\n\nTu peux jouer hors-ligne (entraînement, examen, multijoueur sur le même "
                           "téléphone). Pour le classement, les salles en ligne et le mode classe, active tes données mobiles ou le Wi-Fi.",
                           [("Activer Internet", self.ouvrir_reglages_internet, VERT, "📶"),
                            ("Continuer hors-ligne", self.page_retour_ou_fermer, CYAN, "✔")])

    def demander_consentement(self, forcer=False):
        def choisir(ok_):
            self.consentement = ok_
            self._sauver_prefs_reseau()
            if ok_:
                self.synchroniser_profil(force=True)
                self.toast("Merci ! Fonctions en ligne activées")
            else:
                self.toast("Mode hors-ligne uniquement")
            self.page_retour_ou_fermer()
        self.page_dialogue("Tes données",
                           "Pour le classement, la recherche de joueurs, les salles en ligne et le mode classe, l'application enregistre sur le "
                           "serveur : ton identifiant, ton prénom/pseudo, ta classe, ton niveau, ton âge et ton sexe (si renseignés), tes points, "
                           "ta progression par chapitre et ta dernière connexion.\n\nCes données servent au jeu et à améliorer l'application. "
                           "Seuls ton prénom, ta classe, ton grade et tes statistiques sont visibles par les autres joueurs. Tu peux effacer tes "
                           "données en ligne à tout moment dans Paramètres.",
                           [("J'accepte", lambda: choisir(True), VERT, "✔"), ("Je refuse (hors-ligne seulement)", lambda: choisir(False), CYAN, "✖")])

    def supprimer_mes_donnees_en_ligne(self):
        if not self.en_ligne:
            self._popup_hors_ligne()
            return

        def go():
            self.api("/api/joueur/supprimer", {"identifiant": self.identifiant_joueur},
                     ok=lambda r: (setattr(self, "consentement", False), self._sauver_prefs_reseau(), self.toast("Données en ligne supprimées")),
                     err=lambda m: self.toast("Échec : " + str(m)))
            self.page_retour_ou_fermer()
        self.page_confirmer("Supprimer mes données en ligne",
                            "Effacer définitivement ton profil du serveur (classement, statistiques en ligne) ?\nTes données restent sur ce téléphone.",
                            "Oui, supprimer", go, danger=True)

    # ------------------------------------------------------------------ module Joueurs
    def afficher_module_joueurs(self, instance=None, onglet="recherche", requete=""):
        self._joueurs_tok = getattr(self, "_joueurs_tok", 0) + 1
        tok = self._joueurs_tok
        ok = self.en_ligne and self.consentement is True and getattr(self, "identifiant_joueur", "")
        if not ok:
            cache = self.cache_get("classement_joueurs") if onglet == "classement" else (None, 0)
            if not self.en_ligne and cache[0] is not None:             # hors ligne : dernière copie du classement
                donnees, t = cache
                self._page_joueurs(onglet, requete, donnees.get("classement", []), "Top 20 (copie enregistrée)", self.bandeau_hors_ligne(t=t))
                return
            self._page_joueurs(onglet, requete, None, "", "Connecte-toi à Internet et accepte le partage de données pour voir les autres joueurs.")
            self.exiger_en_ligne()
            return
        if onglet == "recherche":
            if len(requete) >= 2:
                self._page_joueurs(onglet, requete, None, "", "Recherche…")
                self.api("/api/joueurs/recherche?q=" + quote(requete),
                         ok=lambda r: self._joueurs_maj(tok, onglet, requete, r.get("joueurs", []), "Résultats", "" if r.get("joueurs") else "Aucun joueur trouvé"),
                         err=lambda m: self._err_compte(m, "voir les autres joueurs") or self._joueurs_maj(tok, onglet, requete, None, "", "Erreur : " + str(m)))
            else:
                self._page_joueurs(onglet, requete, None, "", "Tape au moins 2 caractères" if requete else "")
        elif onglet == "en_ligne":
            self._page_joueurs(onglet, requete, None, "", "Chargement…")
            self.api("/api/joueurs/en_ligne",
                     ok=lambda r: self._joueurs_maj(tok, onglet, requete, r.get("joueurs", []), "%s joueur(s) en ligne" % r.get("nombre", 0), ""),
                     err=lambda m: self._err_compte(m, "voir les autres joueurs") or self._joueurs_maj(tok, onglet, requete, None, "", "Erreur : " + str(m)))
        else:
            self._page_joueurs(onglet, requete, None, "", "Chargement…")
            self.api_cache("/api/classement", "classement_joueurs",
                           ok=lambda r, hors, t: self._joueurs_maj(tok, onglet, requete, r.get("classement", []),
                                                                   "Top 20" + (" (copie enregistrée)" if hors else ""), ""),
                           err=lambda m: self._err_compte(m, "voir les autres joueurs") or self._joueurs_maj(tok, onglet, requete, None, "", "Erreur : " + str(m)))

    def _joueurs_maj(self, tok, onglet, requete, joueurs, titre, msg):
        if tok == getattr(self, "_joueurs_tok", 0) and self._page_courante_titre() == "Joueurs & statistiques" and self._page_courante_active:
            self._page_joueurs(onglet, requete, joueurs, titre, msg)

    def _page_joueurs(self, onglet, requete, joueurs, titre_res, msg=""):
        ident = getattr(self, "identifiant_joueur", "")
        onglets = [("Recherche", "recherche", "🔎", CYAN), ("En ligne", "en_ligne", "🟢", VERT), ("Classement", "classement", "🏆", AMBRE)]
        items_o = [{"t": nom, "d": "", "i": ic, "col": col, "tag": "●" if onglet == cle else "",
                    "cb": (lambda c=cle: self.afficher_module_joueurs(None, c))} for nom, cle, ic, col in onglets]
        outils = [{"t": "Mes statistiques (ce téléphone)", "d": "Grade, chapitres, graphiques, classement.", "i": "📊", "col": AMBRE,
                   "cb": lambda: self.afficher_sous_menu_evolution(None)}]
        if ident:
            outils.append({"t": "Copier mon identifiant", "d": ident, "i": "🆔", "col": CYAN, "cb": lambda: self._copier(ident, "Identifiant %s copié ✔" % ident)})
        secs = [("Affichage", items_o), ("Mes outils", outils)]
        if joueurs:
            items = []
            for j in joueurs:
                on = bool(j.get("en_ligne"))
                items.append({"t": ("🟢 " if on else "⚪ ") + str(j.get("nom", "?")),
                              "d": "%s — %s PR — %s · %s" % (j.get("grade", ""), j.get("points_rang", 0), j.get("classe", ""), j.get("identifiant")),
                              "i": "👤", "col": VERT if on else GRIS, "cb": (lambda i=j.get("identifiant"): self.afficher_profil_joueur(i))})
            secs.append((titre_res, items))
        form = form_cb = None
        if onglet == "recherche":
            form = {"champs": [{"id": "q", "l": "Identifiant (ex : id123456) ou prénom", "v": requete, "ph": "Rechercher un joueur", "max": 40}],
                    "boutons": [{"k": "go", "l": "RECHERCHER", "c": "ok"}]}
            form_cb = {"go": lambda d: self.afficher_module_joueurs(None, "recherche", (d.get("q") or "").strip())}
        self.page_menu("Joueurs & statistiques", msg, secs, form=form, form_cb=form_cb, retour=lambda: self.afficher_hub_multijoueur(), dock=form is None)

    def afficher_profil_joueur(self, ident):
        self._joueurs_tok = getattr(self, "_joueurs_tok", 0) + 1
        tok = self._joueurs_tok
        self.page_menu("Fiche joueur", "Chargement…", [])

        def affiche(p):
            if tok != self._joueurs_tok or self._page_courante_titre() != "Fiche joueur":
                return
            st = p.get("stats_chapitres", {})
            classes = sorted(((v[0] / v[1], k, v) for k, v in st.items() if v and v[1] >= 3), reverse=True)
            forts = ", ".join(k for _, k, _ in classes[:3]) or "—"
            faibles = ", ".join(k for _, k, _ in classes[-3:][::-1]) if len(classes) > 3 else "—"
            infos = [("Nom", p.get("nom", "?")), ("Statut", "● en ligne" if p.get("en_ligne") else "● hors-ligne"), ("Identifiant", p.get("identifiant")),
                     ("Grade", "%s (%s PR)" % (p.get("grade", ""), p.get("points_rang", 0))), ("Classe", p.get("classe", "—")),
                     ("Niveau profil", p.get("niveau_profil", 1)), ("Parties", p.get("parties", 0)), ("Questions", p.get("total", 0)),
                     ("Précision", "%s %%" % p.get("precision", 0)), ("Série", "%s jour(s)" % p.get("serie_jours", 0)),
                     ("Points forts", forts), ("À travailler", faibles), ("Dernière connexion", p.get("derniere_connexion", "—"))]
            self.page_menu("Fiche joueur", "", [("", [{"t": "Copier cet identifiant", "i": "📋", "col": CYAN,
                                                       "cb": lambda: self._copier(p.get("identifiant", ""), "Copié ✔")}])],
                           infos=[(a, str(b)) for a, b in infos])
        self.api("/api/joueur/" + str(ident), ok=affiche,
                 err=lambda m: self._err_compte(m, "voir la fiche d'un joueur") or (tok == self._joueurs_tok and self.page_menu("Fiche joueur", "Joueur introuvable", [])))

    # ------------------------------------------------------------------ réglage du serveur
    def afficher_reglage_serveur(self, instance=None, valeur=None):
        form = {"champs": [{"id": "url", "l": "Adresse du serveur", "v": valeur if valeur is not None else self.url_serveur, "ph": "https://...", "max": 120}],
                "boutons": [{"k": "tester", "l": "TESTER"}, {"k": "enreg", "l": "ENREGISTRER", "c": "ok"}, {"k": "defaut", "l": "ADRESSE PAR DÉFAUT", "c": "lien"}]}

        def lire(d):
            self.url_serveur = (d.get("url") or "").strip().rstrip("/") or _en.URL_PAR_DEFAUT

        def tester(d):
            lire(d)
            self.api("/api/ping", ok=lambda r: self._form_msg("Serveur joignable ✔", True),
                     err=lambda m: self._form_msg(str(m) if est_panne_serveur(m) else "Injoignable : " + str(m)))

        def enregistrer(d):
            lire(d)
            self._sauver_prefs_reseau()
            self._form_msg("Serveur enregistré ✔", True)
            self._ping_reseau(0)
        self.page_menu("Serveur", "Internet : adresse par défaut.\nClasse sans Internet : le professeur lance le serveur sur un PC/téléphone relié "
                       "au même Wi-Fi, ex : http://192.168.1.20:5000", form=form,
                       form_cb={"tester": tester, "enreg": enregistrer, "defaut": lambda d: self.afficher_reglage_serveur(None, _en.URL_PAR_DEFAUT)},
                       racine=True, retour=lambda: self.ouvrir_menu_parametres())

    # ------------------------------------------------------------------ créer / rejoindre une salle
    def afficher_config_salon(self, type_):
        if not self.exiger_en_ligne():
            return
        cfg = {"classe": self.classe_utilisateur if self.classe_utilisateur in CLASSES else "3ème", "chapitres": [], "nb_questions": 10,
               "temps_par_question": 30, "avance": "manuel", "bonus_vitesse": True, "points_bonne": 100, "calculatrice": True}
        self._cfg_salon = (type_, cfg)
        self._page_config_salon()

    def _page_config_salon(self):
        type_, cfg = self._cfg_salon
        prof = type_ == "classe"

        def cycle(lib, cle, valeurs, fmt):
            def f():
                i = valeurs.index(cfg[cle]) if cfg[cle] in valeurs else -1
                cfg[cle] = valeurs[(i + 1) % len(valeurs)]
                self._page_config_salon()
            return {"t": "%s : %s" % (lib, fmt(cfg[cle])), "d": "Touche pour changer", "i": "🔁", "col": CYAN, "cb": f}

        contenu = [{"t": "Classe : %s" % cfg["classe"], "d": "Touche pour choisir", "i": "🎓", "col": VIOLET, "cb": self._page_config_classe},
                   {"t": "Chapitres : %s" % (("%d choisi(s)" % len(cfg["chapitres"])) if cfg["chapitres"] else "tous"), "d": "Touche pour choisir", "i": "📖",
                    "col": VIOLET, "cb": self._page_config_chapitres}]
        options = [cycle("Nombre de questions", "nb_questions", [5, 10, 15, 20, 30], str),
                   cycle("Temps par question", "temps_par_question", [0, 15, 20, 30, 45, 60, 90], lambda v: "illimité" if v == 0 else "%d s" % v),
                   cycle("Passage à la suivante", "avance", ["manuel", "auto"], lambda v: ("par le professeur" if prof else "manuel") if v == "manuel" else "automatique"),
                   cycle("Bonus de rapidité", "bonus_vitesse", [True, False], lambda v: "oui" if v else "non"),
                   cycle("Points par bonne réponse", "points_bonne", [50, 100, 200], str),
                   cycle("Calculatrice", "calculatrice", [True, False], lambda v: "autorisée" if v else "interdite")]

        def creer():
            self.page_garder()
            corps = {"type": type_, "hote_id": self.identifiant_joueur, "hote_nom": self.nom_utilisateur,
                     "config": {**cfg, "difficulte": self.determiner_rang_et_details()[3], "hote_joue": not prof,
                                "titre": "Classe de %s" % self.nom_utilisateur if prof else ""}}
            self.api("/api/salon/creer", corps, timeout=10,
                     ok=lambda r: self._salon_demarrer(r["code_pin"], "hote", type_, {**r.get("config", cfg), "calculatrice": cfg["calculatrice"]}),
                     err=lambda m: self._err_compte(m, "créer une salle") or self.toast("Création impossible : " + str(m)))
        self.page_menu("Mode classe · professeur" if prof else "Créer une salle", 
                       "Personnalise la session puis lance la salle. Les élèves rejoignent avec le code." if prof
                       else "Choisis les réglages. Tes amis rejoignent avec le code (tu joues aussi).",
                       [("Contenu", contenu), ("Réglages", options), ("", [{"t": "Créer la salle", "i": "🚀", "col": VERT, "cb": creer}])],
                       racine=True, retour=lambda: self.afficher_hub_multijoueur())

    def _page_config_classe(self):
        type_, cfg = self._cfg_salon

        def choisir(c):
            cfg["classe"], cfg["chapitres"] = c, []
            self._page_config_salon()
        items = [{"t": c, "i": "🎓", "col": MAG if c == cfg["classe"] else CYAN, "tag": "✔" if c == cfg["classe"] else "", "cb": (lambda x=c: choisir(x))} for c in CLASSES]
        self.page_menu("Classe de la salle", "Les questions seront de cette classe.", [("Classes", items)], racine=True, retour=self._page_config_salon)

    def _page_config_chapitres(self):
        type_, cfg = self._cfg_salon

        def basculer(c):
            (cfg["chapitres"].remove(c) if c in cfg["chapitres"] else cfg["chapitres"].append(c))
            self._page_config_chapitres()
        items = [{"t": ch, "i": "📖", "col": VERT if ch in cfg["chapitres"] else CYAN, "tag": "✔" if ch in cfg["chapitres"] else "", "cb": (lambda x=ch: basculer(x))}
                 for ch in PROGRESSION_OFFICIELLE.get(cfg["classe"], [])]
        self.page_menu("Chapitres", "%s sélectionné(s). Aucun choix = tous les chapitres de %s." % (len(cfg["chapitres"]) or "Aucun", cfg["classe"]),
                       [("", [{"t": "Terminé", "i": "✔", "col": VERT, "cb": self._page_config_salon}]), ("Chapitres de %s" % cfg["classe"], items)],
                       racine=True, retour=self._page_config_salon)

    def afficher_rejoindre_salon(self, type_):
        if not self.exiger_en_ligne():
            return

        def go(d):
            code = (d.get("code") or "").strip()
            if len(code) != 6:
                self._form_msg("Le code contient 6 chiffres.")
                return
            self.api("/api/salon/rejoindre", {"code_pin": code, "identifiant": self.identifiant_joueur, "nom": self.nom_utilisateur},
                     ok=lambda r: self._salon_demarrer(code, "joueur", r.get("type", type_), r.get("config", {}), r.get("hote", "")),
                     err=lambda m: self._err_compte(m, "rejoindre une salle") or self._form_msg("Impossible : " + str(m)))
        self.page_menu("Rejoindre la classe" if type_ == "classe" else "Rejoindre une salle", "Entre le code à 6 chiffres donné par l'hôte.",
                       form={"champs": [{"id": "code", "l": "Code à 6 chiffres", "ph": "000000", "max": 6, "chiffres": True, "inp": "numeric"}],
                             "boutons": [{"k": "go", "l": "REJOINDRE", "c": "ok"}]}, form_cb={"go": go}, retour=lambda: self.afficher_hub_multijoueur())

    # ------------------------------------------------------------------ cycle d'une salle (pages d'attente et de scores)
    def _salon_demarrer(self, code, role, type_, cfg, hote_nom=""):
        self.locky_signal("salle_attente")
        self._ecran("Salle " + code, "", 0.2)                      # vide la zone de jeu (et arrête l'ancienne salle)
        self.salon = {"code": code, "role": role, "type": type_, "cfg": cfg, "vue": None, "index_affiche": -1, "hote_nom": hote_nom,
                      "stats_envoyees": False, "a_repondu": False, "widgets": {}}
        self._poll_salon = Clock.schedule_interval(self._salon_poll, 1.2)
        self._salon_poll(0)
        self.page_menu("Salle " + code, "Connexion à la salle…", [("", [{"t": "Quitter", "i": "✖", "col": ROUGE, "cb": self.quitter_salon}])],
                       racine=True, retour=None, dock=False, btns=[])      # jamais bloqué si la connexion échoue

    def _vue_attente(self, res):
        self.salon["vue"] = "attente"
        self.salon.pop("sig", None)
        self._page_attente(res)

    def _maj_attente(self, res):
        if self.salon.get("vue") == "attente":
            self._page_attente(res)

    def _page_attente(self, res):
        s = self.salon
        hote = s["role"] == "hote"
        noms = [p["nom"] or p["identifiant"] for p in res.get("participants", [])]
        sig = (len(noms), tuple(noms[:30]), res.get("nombre_eleves"))
        if s.get("sig") == sig and self._page_courante_active:
            return
        s["sig"] = sig
        infos = [("Participants", str(res.get("nombre_eleves", len(noms))))]
        if not hote:
            infos.append(("Hôte", s.get("hote_nom", "") or "—"))
        infos += [("•", n) for n in noms[:30]]
        actions = []
        if hote:
            actions.append({"t": "Lancer la session", "i": "▶", "col": VERT, "cb": lambda: (self.page_garder(), self._salon_action("lancer"))})
        actions.append({"t": "Copier le code", "i": "📋", "col": CYAN, "cb": lambda: self._copier(s["code"], "Code copié ✔")})
        actions.append({"t": "Quitter la salle", "i": "✖", "col": ROUGE, "cb": self.quitter_salon})
        self.page_menu("Salle " + s["code"], "Code de la salle" if hote else "En attente du lancement par l'hôte…", [("", actions)], gros=s["code"], infos=infos,
                       infos_haut=True, racine=True, retour=None, dock=False, btns=[])

    def _vue_fin(self, res):
        self.locky_signal("salle_fin")
        s = self.salon
        s["vue"] = "fin"
        self.chrono_label.text = ""
        classement = res.get("classement", [])
        mon = next((c for c in classement if c["identifiant"] == self.identifiant_joueur), None)
        _en.SoundManager.play("victoire" if mon and mon["rang"] <= 3 else "notif")
        self._ecran("Tableau des scores", "", 0.12, garder_poll=True)
        self._page_fin(res)
        if s["role"] == "hote" and not s["stats_envoyees"]:
            s["stats_envoyees"] = True
            self.api("/api/salon/%s/cloturer_stats" % s["code"], {"hote_id": self.identifiant_joueur})
        self.points_de_rang += 2 if mon else 0
        self.sauvegarder_donnees_locales()
        self.synchroniser_profil()

    def _page_fin(self, res):
        s = self.salon
        medailles = {1: "🥇", 2: "🥈", 3: "🥉"}
        infos = [("%s %s%s" % (medailles.get(c["rang"], "%s." % c["rang"]), c["nom"] or c["identifiant"], " (toi)" if c["identifiant"] == self.identifiant_joueur else ""),
                  "%s pts" % c["score"]) for c in res.get("classement", [])[:50]]
        actions = []
        if s["role"] == "hote":
            actions.append({"t": "Détails des réponses (professeur)", "i": "📋", "col": AMBRE, "cb": self.afficher_details_reponses})
        actions.append({"t": "Retour au multijoueur", "i": "⚔️", "col": ROUGE, "cb": self.quitter_salon})
        self.page_menu("Tableau des scores", "Classement final", [("", actions)], infos=infos or [("—", "Aucun score")], infos_haut=True,
                       racine=True, retour=None, dock=False, btns=[])

    def afficher_details_reponses(self):
        """Réservé à l'hôte : qui a répondu quoi, temps, taux de réussite par question."""
        s = self.salon
        if not s or s["role"] != "hote":
            return
        retour = (lambda: self._page_fin(s.get("derniere") or {})) if s.get("vue") == "fin" else self.page_fermer

        def affiche(res):
            blocs = []
            for q in res["questions"]:
                taux = q["taux_reussite"]
                lignes = [latex_vers_texte(q["enonce"]), "", "Bonne réponse : %s   (réussite : %s)" % (latex_vers_texte(q["bonne_reponse"]), "—" if taux is None else "%s %%" % taux), ""]
                for r in q["reponses"]:
                    lignes.append(("✔ " if r["correct"] else "✘ ") + "%s : %s  (%.1fs)" % (r["nom"], latex_vers_texte(r["choix_texte"]) or "—", r["temps_ms"] / 1000))
                blocs.append({"t": "Question %d" % (q["index"] + 1), "h": "\n".join(lignes)})
            self.page_menu("Réponses des élèves", "", blocs=blocs or [{"t": "Aucune réponse", "h": "Personne n'a encore répondu."}], racine=True, retour=retour, dock=False)
        self.page_garder()
        self.api("/api/salon/%s/resultats?id=%s" % (s["code"], self.identifiant_joueur), ok=affiche, err=lambda m: self.toast("Erreur : " + str(m)), timeout=8)

    # ------------------------------------------------------------------ multijoueur sur le même téléphone
    def afficher_sous_menu_config_noms(self, nb_joueurs):
        self.nb_joueurs_actuel = nb_joueurs
        couleurs = ["Vert", "Orange", "Bleu", "Rouge"]
        classes = [c for c in self.ordre_classes if self.progression_officielle.get(c)]
        defaut = self.classe_reelle() if hasattr(self, "classe_reelle") else ""
        champs = [{"id": "nom%d" % i, "l": "Joueur %d (%s)" % (i + 1, couleurs[i]), "ph": "Nom / Pseudo", "max": 20} for i in range(nb_joueurs)]
        champs += [{"id": "classe", "l": "Classe commune", "t": "select", "opts": classes, "v": defaut if defaut in classes else (classes[3] if len(classes) > 3 else "")},
                   {"id": "nb", "l": "Questions par joueur", "t": "select", "opts": ["5", "10", "15", "20"], "v": "5"},
                   {"id": "calc", "l": "Calculatrice", "t": "select", "opts": ["Autorisée", "Interdite"], "v": "Autorisée" if getattr(self, "calc_groupe_autorisee", True) else "Interdite"}]
        palettes = [(0.12, 0.53, 0.32, 1), (0.8, 0.45, 0.05, 1), (0.08, 0.45, 0.7, 1), (0.7, 0.15, 0.2, 1)]

        def lancer(d):
            if not d.get("classe"):
                self._form_msg("Choisis la classe commune.")
                return
            self.total_questions_par_joueur = int(d.get("nb") or 5)
            self.calc_groupe_autorisee = d.get("calc") != "Interdite"
            self.joueurs_data = [{"id": i, "nom": (d.get("nom%d" % i) or "").strip() or "Joueur %d" % (i + 1), "classe": d["classe"], "score": 0,
                                  "couleur": palettes[i], "a_repondu_tour": False, "reponse_tour": None} for i in range(nb_joueurs)]
            self.page_fermer()
            self.initialiser_partie_multijoueur()
        self.page_menu("Noms & classe · %d joueurs" % nb_joueurs, "Même téléphone : on se passe l'appareil à chaque tour.",
                       form={"champs": champs, "boutons": [{"k": "go", "l": "VALIDER & LANCER", "c": "ok"}]}, form_cb={"go": lancer},
                       retour=lambda: self.afficher_sous_menu_joueurs(None))

    def afficher_ecran_resume_multijoueur(self):
        self._multi_actif = False
        self.locky_signal("bilan_multi")
        self.interaction_layout.clear_widgets()
        medailles = ["🥇", "🥈", "🥉", "4."]
        classes = sorted(self.joueurs_data, key=lambda j: -j.get("score", 0))
        infos = [("%s %s" % (medailles[k], j["nom"]), "%s pts" % j.get("score", 0)) for k, j in enumerate(classes)]
        blocs = []
        for it in self.historique_global_multi:
            statut = "Correct" if it["statut"] else ("Disqualifié" if it.get("disqualifie") else "Incorrect")
            corps = [latex_vers_texte(it.get("enonce_latex") or it["enonce"]), "", "Réponse donnée : %s" % latex_vers_texte(it.get("choix_latex") or it["choix"]),
                     "Réponse attendue : %s" % latex_vers_texte(it.get("correcte_latex") or it["correcte"])]
            exp = it.get("explication_latex") or ""
            if exp:
                corps += ["", "Explication :", latex_vers_texte(exp)]
            blocs.append({"t": "%s · %s" % (it["joueur"], statut), "h": "\n".join(corps)})
        actions = [{"t": "Revanche", "d": "Même joueurs, nouvelles questions.", "i": "🔁", "col": BLEU,
                    "cb": lambda: (self.page_fermer(), self.initialiser_partie_multijoueur())},
                   {"t": "Accueil", "i": "🏠", "col": ROUGE, "cb": lambda: self.restaurer_ecran_et_accueil()}]
        self.page_menu("Résumé de la partie", "Scores et corrections détaillées.", [("", actions)], infos=infos, infos_haut=True,
                       blocs=blocs or None, racine=True, retour=lambda: self.restaurer_ecran_et_accueil(), dock=False, btns=[])
