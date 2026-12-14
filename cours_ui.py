# -*- coding: utf-8 -*-
"""cours_ui.py — « Mes cours » : cours rédigés (OMNIMATH) + fiches de classe, avec barre de recherche."""
import cours_data

CYAN, MAG, VERT, AMBRE, VIOLET, ROUGE, BLEU = "#00f0ff", "#ff2bd6", "#39ff88", "#ffb000", "#9d6bff", "#ff3b5c", "#3d8bff"


class FonctionsCours:

    def cours_liste(self):
        return cours_data.tous_les_cours(getattr(self, "fiches_latex", {}) or {})

    def page_cours(self, requete=""):
        tous = self.cours_liste()
        res = cours_data.chercher(tous, requete) if requete.strip() else tous
        mon = getattr(self, "classe_utilisateur", "") or getattr(self, "classe_actuelle", "")
        recherche = {"t": "Rechercher dans mes cours", "d": ("Recherche : « %s » — %d résultat(s)" % (requete.strip(), len(res))) if requete.strip()
                     else "Tape un mot-clé : Jordan, Bayes, boucle for, séries, matrice…", "i": "🔎", "col": CYAN, "tag": "BARRE DE RECHERCHE",
                     "cb": lambda: self.page_cours_recherche(requete)}
        sections = [("", [recherche])]

        def carte(c):
            return {"t": c["titre"], "d": "%s%s%s" % (c["module"] or c["classe"], (" · " + c["periode"]) if c["periode"] else "", (" · " + c["classe"]) if c["module"] else ""),
                    "i": "📘", "col": VIOLET if c["module"] else AMBRE, "cb": (lambda cc=c: self.ouvrir_cours(cc))}

        if requete.strip():
            sections.append(("Résultats", [carte(c) for c in res] or [{"t": "Aucun cours trouvé", "d": "Essaie un autre mot-clé.", "i": "🤷", "col": ROUGE, "etat": "lock", "msg": "Aucun résultat."}]))
        else:
            mes = [c for c in res if c["classe"] == mon]
            autres = [c for c in res if c["classe"] != mon]
            if mes:
                sections.append(("Ma classe (%s)" % mon, [carte(c) for c in mes]))
            groupes = {}
            for c in autres:
                groupes.setdefault(c["classe"], []).append(c)
            ordre = getattr(self, "ordre_classes", [])
            for cl, L in sorted(groupes.items(), key=lambda kv: ordre.index(kv[0]) if kv[0] in ordre else 99):
                sections.append((cl, [carte(c) for c in L]))
        return self.page_menu("Mes cours", "[b]%d[/b] cours disponibles — formules, démonstrations, exercices corrigés." % len(tous), sections)

    def page_cours_recherche(self, requete=""):
        def go(d):
            self.succes_incr("recherches")
            self.page_cours(d.get("q", ""))
        form = {"champs": [{"id": "q", "l": "Mot-clé", "ph": "ex : diagonalisation, Bayes, factorielle…", "v": requete}],
                "boutons": [{"k": "go", "l": "🔎 Rechercher"}, {"k": "tout", "l": "Tout afficher"}]}
        return self.page_menu("Rechercher un cours", "Titre, module, classe ou contenu : la recherche ignore les accents et les majuscules.", form=form,
                              form_cb={"go": go, "tout": lambda d: self.page_cours("")}, dock=True)

    def ouvrir_cours(self, c):
        """Affiche un cours (rendu mathématique) ; « ‹ Mes cours » ramène à la liste."""
        try:
            from kivy.uix.boxlayout import BoxLayout
            from kivy.uix.button import Button
            from kivy.metrics import dp
            from android_math_webview import AndroidMathWebView
        except Exception:
            return self.page_cours()
        self.succes_incr("cours_lus")
        self._fermer_page()
        self.arreter_chrono()
        self.nettoyer_boutons_bas()
        self.interaction_layout.clear_widgets()
        self.info_label.text = " %s" % c["titre"]
        self.chrono_label.text = ""
        self._disposition_question()
        zone = BoxLayout(orientation="vertical", size_hint=(1, 1), spacing=dp(6))
        web = AndroidMathWebView(size_hint=(1, 1))
        web.set_document(c["titre"], c["cartes"])
        zone.add_widget(web)
        barre = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(50), spacing=dp(6))
        retour = Button(text="‹ Mes cours", background_color=(0.2, 0.45, 0.75, 1), font_size="17sp", bold=True)
        retour.bind(on_press=lambda *_: self._retour_mes_cours())
        accueil = Button(text="🏠 Accueil", background_color=(0.75, 0.2, 0.2, 1), font_size="17sp", bold=True)
        accueil.bind(on_press=lambda *_: self.afficher_menu_principal_modes())
        barre.add_widget(retour)
        barre.add_widget(accueil)
        zone.add_widget(barre)
        self.interaction_layout.add_widget(zone)

    def _retour_mes_cours(self):
        try:
            self.scroll_texte.clear_widgets()
            self.scroll_texte.add_widget(self.question_label)
        except Exception:
            pass
        self.page_cours()
