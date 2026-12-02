# -*- coding: utf-8 -*-
"""
labo3d_ui.py — menus du laboratoire 3D (pages) et lancement des scènes dans le visualiseur.
Les scènes elles-mêmes sont dans labo3d_page.py (JavaScript).
"""
import json

CYAN, MAG, VERT, AMBRE, VIOLET, ROUGE, BLEU = "#00f0ff", "#ff2bd6", "#39ff88", "#ffb000", "#9d6bff", "#ff3b5c", "#3d8bff"

# id de la scène, titre, description, icône
SCENES = {
    "courbe": ("Ma fonction en 3D", "Écris f(x) : courbe, zéros et extremums animés.", "📈"),
    "surface": ("Ma surface z = f(x, y)", "Écris f(x, y) : surface en relief et coupe qui balaie.", "🏔️"),
    "derivee": ("La dérivée en 3D", "De la sécante à la tangente, puis la courbe de f'.", "📐"),
    "riemann": ("Sommes de Riemann", "Des rectangles de plus en plus fins vers l'intégrale.", "🧱"),
    "revolution": ("Volume d'un solide de révolution", "Fais tourner une courbe : disques et volume.", "🌀"),
    "fondamental": ("Théorème fondamental de l'analyse", "L'aire F(x) et sa dérivée : F' = f.", "♾️"),
    "suite": ("Suite et limite", "Écris u(n) : termes, limite et bande ε.", "🔢"),
    "recurrence": ("Suite récurrente", "Escalier et toile d'araignée vers le point fixe.", "🕸️"),
    "gendarmes": ("Théorème des gendarmes", "Une suite coincée entre deux autres.", "👮"),
    "serie": ("Sommes partielles d'une série", "Écris aₙ : colonnes Sₙ et convergence.", "∑"),
    "taylor": ("Séries de Taylor", "sin, cos, exp, ln… approchés terme par terme.", "🎚️"),
    "fourier": ("Série de Fourier", "Un signal en créneaux construit avec des sinus.", "〰️"),
    "tvi": ("Valeurs intermédiaires", "Plan y = k et dichotomie pas à pas.", "🎯"),
    "taf": ("Accroissements finis (Rolle)", "Une parallèle qui devient tangente.", "↗️"),
    "pythagore": ("Théorème de Pythagore", "Carrés et colonnes : a² + b² = c².", "📏"),
}
CATEGORIES = [
    ("Fonctions", "📈", "Courbes et surfaces que tu écris toi-même.", CYAN, ["courbe", "surface"]),
    ("Dérivées", "📐", "Sécante, tangente et fonction dérivée.", MAG, ["derivee", "taf"]),
    ("Intégrales", "🧱", "Aires, volumes et primitives.", AMBRE, ["riemann", "revolution", "fondamental"]),
    ("Suites", "🔢", "Termes, limites et récurrences.", VERT, ["suite", "recurrence", "gendarmes"]),
    ("Séries", "∑", "Sommes partielles, Taylor et Fourier.", VIOLET, ["serie", "taylor", "fourier"]),
    ("Théorèmes", "🏛️", "Les grands théorèmes en animation.", ROUGE, ["tvi", "taf", "fondamental", "gendarmes", "pythagore"]),
]


class FonctionsLabo3D:

    def page_labo3d(self):
        items = []
        for nom, ic, desc, col, ids in CATEGORIES:
            items.append({"t": nom, "d": desc, "i": ic, "col": col, "tag": f"{len(ids)} scènes",
                          "cb": lambda n=nom: self.page_labo3d_categorie(n)})
        libre = [{"t": "Écrire ma fonction", "d": "Tape ta formule et regarde-la en 3D tout de suite.", "i": "✍️", "col": AMBRE, "tag": "LIBRE",
                  "cb": lambda: self.labo3d_lancer("courbe")},
                 {"t": "Écrire ma surface", "d": "Une fonction de deux variables, en relief.", "i": "🏔️", "col": VIOLET, "tag": "LIBRE",
                  "cb": lambda: self.labo3d_lancer("surface")}]
        return self.page_menu("Laboratoire 3D", "Visualise les mathématiques en [b]3D animée[/b], avec des explications pendant l'animation. "
                              "Tu peux écrire tes propres expressions, zoomer, ralentir, mettre en pause et tourner autour de la scène.",
                              [("Démarrer vite", libre), ("Par thème", items)], retour=lambda: self.afficher_menu_principal_modes())

    def page_labo3d_categorie(self, nom):
        for n, ic, desc, col, ids in CATEGORIES:
            if n == nom:
                items = [{"t": SCENES[i][0], "d": SCENES[i][1], "i": SCENES[i][2], "col": col, "tag": "3D",
                          "cb": lambda s=i: self.labo3d_lancer(s)} for i in ids]
                return self.page_menu(nom, desc, [("Choisis une animation", items)], retour=lambda: self.page_labo3d())
        return False

    def labo3d_lancer(self, sid):
        """Ouvre le visualiseur sur une scène ; en le fermant on revient à la liste."""
        ov = self.locky_overlay
        ov.regler_mode("m3d")
        ov.js("M3D.lancer(%s)" % json.dumps(sid))
        self._page_ouverte = True                 # la page de départ reste « en cours » : on y reviendra
