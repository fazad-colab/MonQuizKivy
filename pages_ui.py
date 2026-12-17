# -*- coding: utf-8 -*-
"""
pages_ui.py — tous les menus et sous-menus sont des PAGES plein écran (surcouche de Locky).

Principe : chaque ancien menu Kivy commence par `if self.page_xxx(): return`.
 * surcouche prête  -> la page est affichée, les anciens boutons Kivy ne sont pas construits
 * surcouche absente (PC, chargement) -> l'ancien menu Kivy sert de secours, rien ne change

Un appui sur une carte exécute son action. Si l'action ouvre une autre page, la page est simplement remplacée ;
si elle lance une session (questions…), la page se referme pour laisser place à l'écran de jeu.
"""
import json
from types import SimpleNamespace

CYAN, MAG, VERT, AMBRE, VIOLET, ROUGE, BLEU = "#00f0ff", "#ff2bd6", "#39ff88", "#ffb000", "#9d6bff", "#ff3b5c", "#3d8bff"

ACTIVITES = [
    ("Calcul Mental Éclair", "⚡", "Calcule vite, sans calculatrice : chaque seconde compte."),
    ("Arithmétique de Base", "➕", "Les opérations fondamentales, sans faute."),
    ("Fractions & Proportions", "🍰", "Fractions, pourcentages, proportionnalité."),
    ("Équations du 1er Degré", "⚖️", "Isoler l'inconnue et résoudre."),
    ("Puissances & Racines", "√", "Exposants, racines carrées et règles de calcul."),
    ("Identités Remarquables", "✳️", "Développer, factoriser, simplifier."),
    ("Systèmes Linéaires", "🔗", "Plusieurs équations, plusieurs inconnues."),
    ("Dérivation & Limites", "📈", "Pentes, variations et comportements limites."),
    ("Nombres Complexes", "🌀", "Le plan complexe et ses calculs."),
    ("Calcul Intégral", "∫", "Primitives, aires et intégrales."),
    ("Mécanique du Point", "🎯", "Forces, mouvements et énergie."),
    ("Thermodynamique Appliquée", "🔥", "Chaleur, travail et rendement."),
    ("Optique Géométrique", "🔭", "Lentilles, miroirs et rayons."),
    ("Électrostatique Avancée", "⚡", "Charges, champs et potentiels."),
    ("Théorèmes Vectoriels Complexes", "🧭", "Circulation, flux, divergence."),
    ("Physique Quantique 101", "⚛️", "Les bases du monde quantique."),
]
GROUPES_ACTIVITES = [("Fondations", 0, 4), ("Algèbre & analyse", 4, 10), ("Physique avancée", 10, 16)]
CYCLES = [
    ("Cycle Collège (6ème à 3ème)", "🏫", "Collège", "De la 6ème à la 3ème", CYAN),
    ("Cycle Lycée (2nde à Terminale)", "📚", "Lycée", "De la 2nde à la Terminale", MAG),
    (" Université (Comores MPC)", "🎓", "Université", "Comores · filière MPC", AMBRE),
]
CLASSES_IA = ["6ème", "5ème", "4ème", "3ème", "2nde", "1ére", "Terminale", "1ére année", "2éme année"]


class FonctionsPages:

    def pages_defauts(self):
        self._page_cb = []
        self._page_retour = None
        self._page_ouverte = False
        self._page_courante_active = False        # une page est « en cours » (même masquée par Paramètres, Évolution…)
        self._drawer_cb = []
        self._form_cb = {}

    # ------------------------------------------------------------------ moteur
    def pages_pretes(self):
        ov = getattr(self, "locky_overlay", None)
        return ov is not None and ov.pret

    def page_menu(self, titre, sous="", sections=None, retour=None, hero=None, cols=1, accueil=False, blocs=None,
                  btns=None, drawer=None, form=None, form_cb=None, infos=None, gros=None, bannieres=None, dock=None, racine=False, infos_haut=False, dialogue=False, _rejeu=False):
        """sections : liste de (titre_de_section, [items]) ; item : dict(t, d, i, col, etat, tag, msg, bar, rang, cb).
        Renvoie toujours True : si la WebView n'est pas encore prête (démarrage), la page est gardée et affichée dès qu'elle l'est."""
        if not self.pages_pretes():
            self.__dict__.setdefault("_pages_en_attente", []).append(dict(titre=titre, sous=sous, sections=sections, retour=retour, hero=hero, cols=cols, accueil=accueil,
                                       blocs=blocs, btns=btns, drawer=drawer, form=form, form_cb=form_cb, infos=infos, gros=gros,
                                       bannieres=bannieres, dock=dock, racine=racine, infos_haut=infos_haut, dialogue=dialogue, _rejeu=_rejeu))
            return True
        if dialogue:
            if not self._page_courante_active:
                self._dlg_jeu = True                       # ouverte par-dessus une session de jeu : on y retournera sans rouvrir d'ancienne page
        elif not _rejeu:
            self._dlg_jeu = False
        # ---- navigation : « retour » ramène TOUJOURS au menu précédent (pile des pages), jamais directement à l'accueil
        snap = dict(titre=titre, sous=sous, sections=sections, retour=retour, hero=hero, cols=cols, accueil=accueil, blocs=blocs, btns=btns,
                    drawer=drawer, form=form, form_cb=form_cb, infos=infos, gros=gros, bannieres=bannieres, dock=dock, racine=racine, infos_haut=infos_haut)
        pile = self.__dict__.setdefault("_nav_pile", [])
        if not _rejeu:
            idx = next((i for i, s_ in enumerate(pile) if s_["titre"] == titre), None)
            if accueil or racine:
                pile[:] = [snap]
            elif idx is not None:
                pile[:] = pile[:idx] + [snap]
            else:
                pile.append(snap)
                del pile[:-14]
        if len(pile) >= 2 and not (accueil or racine):
            retour = self._nav_retour
        flat, secs = [], []
        for titre_sec, items in (sections or []):
            sortie = []
            for it in items:
                d = {k: v for k, v in it.items() if k != "cb"}
                d["n"] = len(flat)
                flat.append(it.get("cb"))
                sortie.append(d)
            secs.append({"t": titre_sec, "items": sortie})
        self._page_cb = flat
        self._page_retour = retour
        self._drawer_cb = [d.get("cb") for d in (drawer or [])]
        self._form_cb = form_cb or {}
        self._page_ouverte = True
        self._page_courante_active = True
        if btns is None:
            btns = [{"k": "param", "i": "⚙"}, {"k": "locky", "i": "🦊"}] if accueil else [{"k": "accueil", "i": "🏠"}]
        p = {"titre": titre, "sous": sous, "retour": bool(retour), "cols": cols, "hero": hero, "secs": secs, "btns": btns, "blocs": blocs,
             "drawer": [{k: v for k, v in d.items() if k != "cb"} for d in (drawer or [])], "form": form, "infos": infos, "gros": gros, "ban": bannieres,
             "dock": (form is None) if dock is None else bool(dock), "dockb": self.dock_boutons(), "ih": bool(infos_haut)}
        ov = self.locky_overlay
        ov.js("PG.ouvrir(%s)" % json.dumps(p, ensure_ascii=False))
        ov.regler_mode("pg")
        return True

    def pages_rejouer(self):
        """La WebView vient d'être prête : on affiche la dernière page demandée pendant le chargement."""
        for d in self.__dict__.pop("_pages_en_attente", []):
            self.page_menu(**d)

    # ------------------------------------------------------------------ boîtes de dialogue = pages (plus aucune fenêtre Kivy)
    def page_dialogue(self, titre, texte="", boutons=(), form=None, form_cb=None, retour=None, infos=None, **kw):
        """Remplace un Popup Kivy. boutons : [(libellé, callback)] ou [(libellé, callback, couleur)] ; la page se ferme après l'action."""
        items = []
        for b in boutons:
            lib, cb = b[0], b[1]
            col = b[2] if len(b) > 2 else CYAN
            items.append({"t": lib, "i": b[3] if len(b) > 3 else "›", "col": col, "cb": cb})
        return self.page_menu(titre, texte, [("", items)] if items else [], form=form, form_cb=form_cb, retour=retour, infos=infos,
                              dock=False, btns=[], dialogue=True, **kw)

    def page_confirmer(self, titre, texte, libelle_oui, cb_oui, libelle_non="Annuler", cb_non=None, danger=False):
        """Demande de confirmation en page (oui / non)."""
        return self.page_dialogue(titre, texte, [(libelle_oui, cb_oui, ROUGE if danger else VERT, "✔" if not danger else "⚠"),
                                                (libelle_non, cb_non or self.page_retour_ou_fermer, CYAN, "✖")])

    def page_fermer(self):
        """Une page n'est plus affichée (une session de jeu Kivy prend la place)."""
        self._page_ouverte = False
        self._page_courante_active = False
        self.__dict__.pop("_pages_en_attente", None)
        ov = getattr(self, "locky_overlay", None)
        if ov is not None and ov.mode == "pg":
            ov.regler_mode("avatar")

    def page_garder(self):
        """À appeler dans une action de carte : la page reste affichée (sinon elle se ferme après l'action)."""
        self._page_ouverte = True

    def page_retour_ou_fermer(self):
        if getattr(self, "_dlg_jeu", False):
            self._dlg_jeu = False
            self.page_fermer()
            return
        pile = self.__dict__.get("_nav_pile", [])
        if self._page_courante_active and len(pile) >= 2:
            self._nav_retour()
        elif self._page_courante_active:
            self.afficher_menu_principal_modes()
        else:
            self.page_fermer()

    def _nav_retour(self):
        """Bouton ‹ d'une page : on revient au menu précédent (et non à l'accueil)."""
        pile = self.__dict__.get("_nav_pile", [])
        if len(pile) >= 2:
            pile.pop()
            self.page_menu(_rejeu=True, **pile[-1])
        else:
            self.afficher_menu_principal_modes()

    def dock_boutons(self):
        """Bannière d'actions rapides du bas : accueil, trophées, réalisations, avis (avec pastille de messages non lus), quitter."""
        n = 0
        try:
            n = int(self.boite_non_lus())
        except Exception:
            pass
        return [{"k": "accueil", "i": "🏠", "l": "Accueil"}, {"k": "trophees", "i": "🏆", "l": "Trophées"},
                {"k": "realisations", "i": "🎖️", "l": "Réalisations"}, {"k": "avis", "i": "✉️", "l": "Avis", "n": n}, {"k": "quitter", "i": "⏻", "l": "Quitter"}]

    def quitter_application(self):
        try:
            self.sauvegarder_donnees_locales()
        except Exception:
            pass
        try:
            from kivy.app import App
            App.get_running_app().stop()
        except Exception:
            import os
            os._exit(0)

    def _page_executer(self, f):
        """Lance une action puis referme la page SEULEMENT si l'action n'en a pas ouvert une autre."""
        ov = self.locky_overlay
        self._page_ouverte = False
        if self.btn_parametres in self.info_layout.children:          # comme les anciens menus : pas d'icône ⚙ pendant une session
            self.info_layout.remove_widget(self.btn_parametres)
        if f:
            f()
        if not self._page_ouverte and ov.mode == "pg":
            self._page_courante_active = False
            ov.regler_mode("avatar")

    def pages_evenement(self, e):
        k = e.get("k")
        if k == "item":
            i = int(e.get("i", -1))
            if 0 <= i < len(self._page_cb):
                self._page_executer(self._page_cb[i])
        elif k == "retour":
            self._page_executer(self._page_retour)
        elif k == "ban":
            try:
                i = int(e.get("i", -1))
            except (TypeError, ValueError):
                return
            self._page_executer(lambda: self.primaire_ouvrir_banniere(i))
        elif k == "drawer":
            i = int(e.get("i", -1))
            if 0 <= i < len(self._drawer_cb):
                self._page_executer(self._drawer_cb[i])
        elif k == "form":
            cb = self._form_cb.get(e.get("v"))
            if cb:
                cb(e.get("d") or {})                      # la page reste ouverte : le formulaire affiche lui-même les erreurs
        elif k == "dock":
            v = e.get("v")
            acts = {"accueil": lambda: self.afficher_menu_principal_modes(), "trophees": lambda: self.page_trophees(),
                    "realisations": lambda: self.page_realisations(), "avis": lambda: self.page_avis(), "quitter_ok": lambda: self.quitter_application()}
            if v in acts:
                self._page_executer(acts[v])
        elif k == "btn":
            v = e.get("v")
            if v == "accueil":
                self._page_executer(lambda: self.afficher_menu_principal_modes())
            elif v == "param":
                self._page_executer(lambda: self.ouvrir_menu_parametres())
            elif v == "locky":
                self._page_executer(lambda: self.locky_ouvrir_menu())

    def pages_reprendre(self):
        """Fermeture de Paramètres / Évolution / profil de Locky : on revient à la page d'où l'on venait."""
        ov = self.locky_overlay
        if self._page_courante_active and ov.mode in ("param", "evo", "menu", "calc", "m3d", "atl", "prm", "gra", "etu", "scn"):
            pile = self.__dict__.get("_nav_pile", [])
            if pile and pile[-1]["titre"] == "Math Quiz":
                self.page_accueil()                               # l'accueil est recalculé (un réglage a pu changer des cartes)
            elif pile:
                self.page_menu(_rejeu=True, **pile[-1])          # la page a été vidée en la quittant : on la redessine
            else:
                ov.regler_mode("pg")
            return True
        return False

    # ------------------------------------------------------------------ accueil
    def _hero_joueur(self):
        _, rp_in, seuil, idx = self.determiner_rang_et_details()
        liste = self._rangs_liste()
        r = liste[idx]
        suiv = liste[idx + 1]["n"] if idx + 1 < len(liste) else None
        stat = f"LV {self.niveau_profil} · {int(self.points_de_rang)} RP · {self.xp} XP"
        stat += f"\n{seuil - rp_in} RP avant {suiv}" if suiv else "\nRang maximal"
        return {"nom": self.nom_utilisateur, "rang": r["n"], "col": r["col"], "b": r["b"], "v": r["v"] and ["", "I", "II", "III", "IV", "V"][r["v"]] or "★",
                "pct": round(100 * rp_in / max(1, seuil)), "stat": stat.replace("\n", " · ")}

    def _nb_activites_debloquees(self):
        return self.compteur_activites()[0]

    def _outils_cartes(self):
        R = self.reglage                                # Paramètres généraux : chaque outil peut être masqué
        c = []
        if R("carte_scanner"):
            c.append({"t": "Scanner un énoncé", "d": "Photographie un exercice : je lis le texte sans internet, puis j'étudie la fonction, je dérive, je résous…", "i": "📷",
                      "col": "#ff2bd6", "tag": "NOUVEAU", "etat": "new", "cb": lambda: self.page_scanner()})
        if R("carte_etude"):
            c.append({"t": "Étude de fonctions", "d": "Tape ou colle un énoncé : j'étudie la fonction pas à pas, avec tableau de variations et courbe animée.", "i": "📐",
                      "col": "#ffb000", "tag": "NOUVEAU", "etat": "new", "cb": lambda: self.page_etude()})
        if R("carte_graphes"):
            c.append({"t": "Graphes", "d": "Trace plusieurs courbes, zoome du bout des doigts, trouve racines, extremums et intersections.", "i": "📈",
                      "col": "#00f0ff", "tag": "NOUVEAU", "etat": "new", "cb": lambda: self.page_graphes()})
        if R("carte_atelier"):
            c.append({"t": "Atelier de calcul", "d": "Tes propres calculs ligne par ligne, avec un clavier mathématique : chaque étape est vérifiée.", "i": "✍️",
                      "col": VERT, "cb": lambda: self.page_atelier()})
        if R("carte_labo3d"):
            c.append({"t": "Laboratoire 3D", "d": "Fonctions, dérivées, intégrales, suites, séries et théorèmes en 3D animée.", "i": "🧊", "col": MAG,
                      "tag": "NOUVEAU", "etat": "new", "cb": lambda: self.page_labo3d()})
        return c

    def page_outils(self):
        """Un seul menu pour Scanner, Étude, Graphes, Atelier et Labo 3D."""
        return self.page_menu("Outils & laboratoires", "Tout pour étudier et explorer : choisis un outil.", [("Outils", self._outils_cartes())],
                              retour=lambda: self.afficher_menu_principal_modes())

    def page_accueil(self):
        n = self._nb_activites_debloquees()
        R = self.reglage                                # Paramètres généraux : cartes activées / désactivées
        espace = [
            {"t": "Salle des rangs & statistiques", "d": "Ton grade, tes badges, tes graphiques et ton rival.", "i": "🏆", "col": AMBRE,
             "cb": lambda: self.afficher_sous_menu_evolution(None)}]
        outils = self._outils_cartes()
        if outils:
            espace.append({"t": "Outils & laboratoires", "d": "Scanner, étude de fonctions, graphes, atelier de calcul et laboratoire 3D, réunis au même endroit.", "i": "🧰",
                           "col": "#ff2bd6", "tag": "NOUVEAU", "etat": "new", "cb": lambda: self.page_outils()})
        if R("carte_calculatrice"):
            lib, ic, desc = self.outil_calcul_info()
            titre = {"CALCULATRICE": "Calculatrice", "BÂTONNETS": "Mes bâtonnets", "OPÉRATIONS POSÉES": "Poser une opération"}.get(lib, "Calculatrice")
            carte = {"t": titre, "d": desc, "i": ic, "col": VIOLET if lib == "CALCULATRICE" else VERT, "cb": lambda: self.outil_calcul_carte()}
            if lib != "CALCULATRICE":
                carte.update({"tag": "NOUVEAU", "etat": "new"})
            espace.append(carte)
        espace.append({"t": "Mes cours", "d": "Cours, formules et exercices corrigés — avec barre de recherche.", "i": "📚", "col": VIOLET, "tag": "NOUVEAU", "etat": "new",
                       "cb": lambda: self.page_cours()})
        espace.append({"t": "Trophées et réalisations", "d": "100 trophées, points d'activité et récompenses à réclamer.", "i": "🏆", "col": AMBRE,
                       "cb": lambda: self.page_realisations()})
        if R("carte_avis"):
            espace.append({"t": "Avis", "d": "Annonces, mises à jour et retour d'information au développeur.", "i": "💬", "col": CYAN,
                           "tag": ("%d" % self.boite_non_lus()) if self.boite_non_lus() else "", "cb": lambda: self.page_avis()})
        sections = []
        if R("carte_suivi"):
            sections.append(("Mon suivi", [self.atelier_item_accueil()]))
        sections += [
            ("S'entraîner", [
                {"t": "Entraînement", "d": "Séries de questions à ton rythme, avec chrono et combo.", "i": "🏋️", "col": CYAN,
                 "cb": lambda: self.selectionner_mode("Entraînement")},
                {"t": "Examen blanc", "d": "10 questions chronométrées, bilan noté sur 20.", "i": "📝", "col": MAG,
                 "cb": lambda: self.selectionner_mode("Examen")},
                {"t": "Assistant IA", "d": "Des questions plus avancées selon ta classe (en ligne).", "i": "🤖", "col": VIOLET, "tag": "EN LIGNE",
                 "cb": lambda: self.afficher_menu_ia_parametres(None)},
            ]),
            ("Défis", [
                {"t": "Niveaux d'activités", "d": "Des activités de TA classe à débloquer selon ton rang.", "i": "🎯", "col": AMBRE, "tag": (f"{n}/{self.compteur_activites()[1]}" if self.classe_reelle() else "🔒"),
                 "cb": lambda: self.afficher_sous_menu_niveaux_activites(None)},
                {"t": "Sujets casse-tête", "d": "Des sujets propres à ta classe (bientôt en 3D animée).", "i": "🧩", "col": VERT, "tag": ("" if self.classe_reelle() else "🔒"),
                 "cb": lambda: self.afficher_sous_menu_sujets_casse_tete(None)},
            ]),
            ("Jouer à plusieurs", [
                {"t": "Multijoueur & mode classe", "d": "Même téléphone, salle en ligne ou classe avec le professeur.", "i": "⚔️", "col": ROUGE,
                 "cb": lambda: self.afficher_hub_multijoueur()},
                {"t": "Joueurs & stats en ligne", "d": "Recherche, joueurs en ligne, classement.", "i": "🌍", "col": BLEU, "tag": "EN LIGNE",
                 "cb": lambda: self.afficher_module_joueurs()},
            ]),
            ("Mon espace", espace),
        ]
        bannieres = None
        if self.primaire_visible():                   # profil primaire, OU réglage « Maths du primaire en permanence » (activé par défaut)
            bannieres = self.primaire_bannieres()
            sections.insert(0, ("Maths du primaire", [self.primaire_item_accueil()]))
        return self.page_menu("Math Quiz", f"Bienvenue, [b]{self.nom_utilisateur}[/b] : choisis une activité pour commencer.",
                              sections, hero=self._hero_joueur(), accueil=True, bannieres=bannieres)

    # ------------------------------------------------------------------ entraînement / examen : cycle puis classe
    def page_niveaux(self):
        niveaux = {
            "Cycle Collège (6ème à 3ème)": ["6ème", "5ème", "4ème", "3ème"],
            "Cycle Lycée (2nde à Terminale)": ["2nde", "1ére", "Terminale"],
            " Université (Comores MPC)": ["1ére année", "2éme année"],
        }
        items = []
        for cle, ic, nom, desc, col in CYCLES:
            classes = niveaux[cle]
            items.append({"t": nom, "d": f"{desc} · {len(classes)} classes", "i": ic, "col": col,
                          "cb": lambda c=cle, l=classes: self.afficher_menu_classes(c, l)})
        mode = "Examen blanc" if self.mode_jeu == "Examen" else "Entraînement"
        return self.page_menu("Choix du cycle", f"Mode : [b]{mode}[/b]. Sélectionne ta catégorie d'étude.", [("Cycles", items)],
                              retour=lambda: self.afficher_menu_principal_modes())

    def page_classes(self, niveau, liste_classes):
        items = []
        for cl in liste_classes:
            chap = self.progression_officielle.get(cl) or []
            if chap:
                items.append({"t": cl, "d": f"{len(chap)} chapitres au programme", "i": "📖", "col": CYAN, "tag": "PROGRAMME",
                              "cb": (lambda c=cl: self.initialiser_session_classe(SimpleNamespace(text=c))) if self.mode_jeu == "Examen" else (lambda c=cl: self.page_classe_detail(c))})
            else:
                items.append({"t": cl, "d": "Programme bientôt disponible", "i": "📖", "col": CYAN, "etat": "lock",
                              "msg": "Cette classe n'a pas encore de chapitres : choisis-en une autre."})
        mode = "Examen blanc" if self.mode_jeu == "Examen" else "Entraînement"
        return self.page_menu("Choix de la classe", f"Mode : [b]{mode}[/b]. Sélectionne ta classe pour charger le programme associé.",
                              [(niveau.strip(), items)], retour=lambda: self.afficher_menu_niveaux())

    # ------------------------------------------------------------------ niveaux d'activités
    def page_activites(self):
        classe = self.classe_reelle()
        if not classe:
            return self.page_classe_requise("Niveaux d'activités", "Niveaux d'activités")
        idx_actuel = self.determiner_rang_et_details()[3]
        liste = self._rangs_liste()
        rang_actuel = liste[idx_actuel]["n"]
        romain = ["", "I", "II", "III", "IV", "V"]
        items = []
        n = 0
        for a, ouvert in self.activites_classe():
            r = liste[a["rang"]]
            badge = {"b": r["b"], "col": r["col"], "v": romain[r["v"]] or "★"}
            if ouvert:
                n += 1
                items.append({"t": a["nom"], "d": a["desc"], "i": a["ic"], "col": r["col"], "tag": "JOUER", "rang": badge,
                              "cb": lambda k=a["cle"]: self.lancer_activite_niveau(k)})
            else:
                items.append({"t": a["nom"], "d": f"Débloquée au rang {r['n']}", "i": a["ic"], "col": r["col"], "etat": "lock", "rang": badge,
                              "msg": f"Atteins le rang {r['n']} pour débloquer « {a['nom']} » (tu es {rang_actuel})."})
        total = len(items)
        return self.page_menu(f"Niveaux d'activités · {classe}", f"[b]{n}/{total}[/b] activités de [b]{classe}[/b] débloquées. Monte en rang pour accéder aux suivantes.",
                              [(f"Programme de {classe}", items)], retour=lambda: self.afficher_menu_principal_modes())

    def page_casse_tete(self):
        classe = self.classe_reelle()
        if not classe:
            return self.page_classe_requise("Sujets casse-tête", "Sujets casse-tête")
        couleurs = [MAG, CYAN, VERT]
        items = [{"t": c["nom"], "d": c["desc"], "i": c["ic"], "col": couleurs[k % 3], "cb": lambda x=c["cle"]: self.lancer_sujet_casse_tete(x)}
                 for k, c in enumerate(self.casse_tetes_classe())]
        bientot = [{"t": "Casse-tête en 3D animée", "d": "Bientôt : manipule des figures en 3D, animées, pour résoudre les défis.", "i": "🧊", "col": VIOLET,
                    "tag": "BIENTÔT", "etat": "lock", "msg": "Les casse-tête en 3D animée arrivent bientôt. Reste connecté aux mises à jour !"}]
        return self.page_menu(f"Sujets casse-tête · {classe}", f"Prépare tes neurones, [b]{self.nom_utilisateur}[/b]. Voici les défis logiques de ta classe.",
                              [(f"Défis de {classe}", items), ("À venir", bientot)], retour=lambda: self.afficher_menu_principal_modes())

    # ------------------------------------------------------------------ multijoueur
    def page_hub(self):
        sections = [
            ("Sur le même téléphone", [
                {"t": "Même téléphone", "d": "2 à 4 joueurs qui se passent l'appareil.", "i": "📱", "col": CYAN,
                 "cb": lambda: self.afficher_sous_menu_joueurs(None)}]),
            ("Salles en ligne", [
                {"t": "Créer une salle", "d": "Chacun sur son téléphone, sans limite de joueurs.", "i": "➕", "col": MAG, "tag": "EN LIGNE",
                 "cb": lambda: self.afficher_config_salon("duel")},
                {"t": "Rejoindre avec un code", "d": "Entre le code PIN donné par l'hôte.", "i": "🔑", "col": MAG, "tag": "EN LIGNE",
                 "cb": lambda: self.afficher_rejoindre_salon("duel")}]),
            ("Mode classe", [
                {"t": "Professeur (hôte)", "d": "Lance une séance pour toute ta classe.", "i": "🧑‍🏫", "col": VERT, "tag": "EN LIGNE",
                 "cb": lambda: self.afficher_config_salon("classe")},
                {"t": "Élève (code du prof)", "d": "Rejoins la séance de ton professeur.", "i": "🎒", "col": VERT, "tag": "EN LIGNE",
                 "cb": lambda: self.afficher_rejoindre_salon("classe")}]),
            ("Communauté", [
                {"t": "Joueurs", "d": "Recherche, joueurs en ligne et classement.", "i": "🌍", "col": AMBRE, "tag": "EN LIGNE",
                 "cb": lambda: self.afficher_module_joueurs()}]),
        ]
        return self.page_menu("Multijoueur & classe", "Choisis comment jouer : sur le même téléphone, en ligne ou en classe avec le professeur.",
                              sections, retour=lambda: self.afficher_menu_principal_modes())

    def page_nombre_joueurs(self):
        items = [
            {"t": "2 joueurs", "d": "Le duel : face à face.", "i": "✌️", "col": VERT, "cb": lambda: self.afficher_sous_menu_config_noms(2)},
            {"t": "3 joueurs", "d": "Un trio qui se dispute la première place.", "i": "🔥", "col": AMBRE, "cb": lambda: self.afficher_sous_menu_config_noms(3)},
            {"t": "4 joueurs", "d": "Le grand format : tout le monde joue.", "i": "🏟️", "col": ROUGE, "cb": lambda: self.afficher_sous_menu_config_noms(4)},
        ]
        return self.page_menu("Multijoueur local", "Affrontez-vous sur le même appareil. [b]Combien de participants ?[/b]",
                              [("Participants", items)], retour=lambda: self.afficher_hub_multijoueur())

    # ------------------------------------------------------------------ assistant IA
    def page_ia_classes(self):
        items = [{"t": c, "d": "Questions adaptées à cette classe", "i": "🎓", "col": VIOLET, "cb": lambda x=c: self.enregistrer_et_continuer(x)}
                 for c in CLASSES_IA]
        return self.page_menu("Assistant IA", f"Salut [b]{getattr(self, 'nom_utilisateur', 'Élève')}[/b], sélectionne d'abord ta classe.",
                              [("Raccourci", [{"t": "Requête & idée personnelle", "d": "Écris librement ce que tu veux travailler.", "i": "💡", "col": VIOLET, "tag": "LIBRE",
                                              "cb": lambda: self.afficher_formulaire_requete_libre(None)}]), ("Étape 1 · Ta classe", items)],
                              retour=lambda: self.afficher_menu_principal_modes(), drawer=self._drawer_ia())

    def page_ia_modes(self, classe):
        items = [
            {"t": "Mode entraînement", "d": "Des questions générées pour t'exercer.", "i": "🏋️", "col": CYAN, "cb": lambda: self.lancer_mode_entrainement()},
            {"t": "Mode examen", "d": "Examen simple ou sujet type contrôle officiel.", "i": "📝", "col": MAG, "cb": lambda: self.etape_sous_menu_examen()},
        ]
        return self.page_menu("Assistant IA", f"Classe : [b]{classe}[/b]. Choisis le mode de travail.", [("Étape 2 · Le mode", items)],
                              retour=lambda: self.afficher_menu_ia_parametres(None), drawer=self._drawer_ia())

    def page_ia_examen(self):
        items = [
            {"t": "Examen simple", "d": "Une série de questions chronométrées.", "i": "📄", "col": CYAN, "cb": lambda: self.etape_choix_nombre_questions()},
            {"t": "Sujet type contrôle officiel", "d": "Un sujet complet signé Math Quiz Comores.", "i": "🏛️", "col": AMBRE, "cb": lambda: self.lancer_generation_sujet_entier()},
        ]
        return self.page_menu("Mode examen", "Choisis le format de l'examen.", [("Type d'épreuve", items)],
                              retour=lambda: self.etape_selection_mode(self.classe_choisie), drawer=self._drawer_ia())

    def page_ia_nombre(self):
        items = [{"t": f"{n} questions", "d": "Examen simple", "i": "🔢", "col": CYAN, "cb": lambda x=n: self.lancer_examen_simple(x)} for n in (10, 20)]
        return self.page_menu("Nombre de questions", "Combien de questions pour cet examen ?", [("Longueur", items)],
                              retour=lambda: self.etape_sous_menu_examen(), drawer=self._drawer_ia())

    def _drawer_ia(self):
        """Menu latéral de l'assistant (bouton ☰) : requête libre, calculatrice, accueil."""
        return [{"i": "💡", "t": "Requête & idée personnelle", "cb": lambda: self.afficher_formulaire_requete_libre(None)},
                {"i": "🧮", "t": "Calculatrice", "cb": lambda: self.locky_ouvrir_calculatrice()},
                {"i": "🏠", "t": "Accueil", "cb": lambda: self.afficher_menu_principal_modes()}]

    # ------------------------------------------------------------------ aide
    def page_aide(self, texte):
        """Le guide d'aide : chaque titre [b]…[/b] devient un bloc déroulant."""
        blocs, titre, lignes = [], "Guide d'utilisation", []
        for brut in texte.split("\n"):
            ligne = brut.strip()
            if ligne.startswith("[b]") and ligne.endswith("[/b]") and ligne.count("[b]") == 1:
                if lignes:
                    blocs.append({"t": titre.replace(":", "").strip(), "h": "\n".join(lignes)})
                titre, lignes = ligne[3:-4], []
            elif ligne.startswith("● [b]") and ligne.endswith("[/b]"):
                if lignes:
                    blocs.append({"t": titre.replace(":", "").strip(), "h": "\n".join(lignes)})
                titre, lignes = ligne[5:-4], []
            elif ligne:
                lignes.append(ligne)
        if lignes:
            blocs.append({"t": titre.replace(":", "").strip(), "h": "\n".join(lignes)})
        return self.page_menu("Comment fonctionne l'appli", "", blocs=blocs, retour=lambda: self.afficher_menu_principal_modes())
