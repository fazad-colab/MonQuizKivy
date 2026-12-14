# -*- coding: utf-8 -*-
"""programme_ui.py — programme d'une classe classé par trimestre / semestre ; le choix du TYPE de question vient APRÈS le chapitre."""
from types import SimpleNamespace

import programme_officiel as PO
from moteur_quiz import MoteurMathematique

CYAN, MAG, VERT, AMBRE, VIOLET, ROUGE, BLEU = "#00f0ff", "#ff2bd6", "#39ff88", "#ffb000", "#9d6bff", "#ff3b5c", "#3d8bff"
COUL_PERIODE = [CYAN, MAG, AMBRE]


class FonctionsProgramme:

    def page_classe_detail(self, classe):
        """Choix de la classe : démarrer toute la classe, ou ouvrir un chapitre du programme (classé par trimestre / semestre)."""
        lib = PO.etiquette_saison(classe)
        total = sum(len(c) for _, c in PO.periodes(classe))
        stats = self.stats_chapitres
        sections = [("", [{"t": "▶ Commencer (tous les chapitres)", "d": "Les chapitres où tu te trompes le plus reviennent plus souvent.", "i": "🚀", "col": VERT,
                           "tag": "GO", "cb": lambda: self.initialiser_session_classe(SimpleNamespace(text=classe))}])]
        for k, (periode, chapitres) in enumerate(PO.periodes(classe)):
            items = []
            for ch in chapitres:
                b, t = (stats.get(ch) or [0, 0])[:2]
                nv = MoteurMathematique.nb_variantes(classe, ch)
                items.append({"t": ch, "d": "%d variantes · %s" % (nv, ("réussite %d%%" % round(100 * b / t)) if t else "pas encore travaillé"),
                              "i": "📘", "col": COUL_PERIODE[k % 3], "bar": int(100 * b / t) if t else 0, "tag": ("%d%%" % round(100 * b / t)) if t else "NEUF",
                              "cb": (lambda c=ch: self.page_chapitre(classe, c))})
            sections.append((periode, items))
        return self.page_menu(classe, "Programme officiel — [b]%d chapitres[/b], classés par %s." % (total, lib), sections)

    def page_chapitre(self, classe, chapitre):
        """Après le choix du chapitre : variantes aléatoires (recommandé) ou un type de question précis."""
        types = MoteurMathematique.types_de_questions(classe, chapitre)
        nv = MoteurMathematique.nb_variantes(classe, chapitre)
        periode = PO.periode_de(classe, chapitre)
        items = [{"t": "🎲 Variantes aléatoires", "d": "Toutes les %d variantes, sans jamais répéter la même question." % nv, "i": "🎲", "col": VERT, "tag": "RECOMMANDÉ",
                  "cb": lambda: self.demarrer_session_chapitre(classe, chapitre, None)}]
        sec = [(chapitre, items)]
        if len(types) > 1:
            sec.append(("Choisir un type de question", [{"t": t, "d": "%d variantes de ce type" % n, "i": "🎯", "col": CYAN,
                                                         "cb": (lambda tt=t: self.demarrer_session_chapitre(classe, chapitre, tt))} for t, n in types]))
        return self.page_menu(chapitre, "%s · %s · %d variantes." % (classe, periode, nv), sec)

    def demarrer_session_chapitre(self, classe, chapitre, type_variante=None):
        self._chapitre_force_next = (classe, chapitre, type_variante)
        self.mode_jeu = "Entraînement"
        self.initialiser_session_classe(SimpleNamespace(text=classe))
