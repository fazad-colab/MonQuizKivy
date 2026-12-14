# -*- coding: utf-8 -*-
"""
programme_officiel.py — programme classé par trimestre (collège) ou par semestre (licence).

Sources : progression annuelle 2025-2026 de l'IGEN (6ème à 3ème, photos) et programme de 1ère/2ème année envoyé par le développeur.
    PROGRAMME[classe] = [(periode, [chapitres...]), ...]
    PROGRESSION_OFFICIELLE[classe] = [chapitres...]   (liste à plat, ordre officiel : compatible avec l'ancien code)
Pour la licence, les noms affichés (avec accents) correspondent à des clés internes de banque de questions (UNIV_CLES).
"""
T1, T2, T3 = "Premier trimestre", "Deuxième trimestre", "Troisième trimestre"

PROGRAMME = {
    "6ème": [
        (T1, ["Arithmétiques", "Droites et Segments", "Nombres décimaux", "Les angles", "Fraction", "Triangles"]),
        (T2, ["Organisation des calculs", "Cercle et parallélogramme", "Entier relatifs et nombres décimaux relatifs", "Symétrie centrale et axiale",
              "Initiation aux calculs littéraux"]),
        (T3, ["Proportionnalité", "Cube – Pavé droit – Cylindre", "Pourcentage et échelle"]),
    ],
    "5ème": [
        (T1, ["Nombres décimaux relatifs", "Puissance", "Arithmétique", "Distance entre deux points", "Angles", "Fraction"]),
        (T2, ["Calcul littérale", "Notion d’équation", "Symétrie centrale et orthogonale", "Médiatrice d’un segment", "Repérage sur un quadrillage"]),
        (T3, ["Proportionnalité", "Pourcentage et échelle", "Polygone", "Prisme droit", "Pyramide"]),
    ],
    "4ème": [
        (T1, ["PGDC et PPCM", "Nombres rationnels", "Distance d’un point à une droite", "Secteurs angulaires", "Symétrie centrale et orthogonale", "Projection",
              "Les triangles"]),
        (T2, ["Cercle", "Outil vectoriel", "Puissance", "Calcul sur les expressions algébriques", "Equation, Intervalle et Inéquation"]),
        (T3, ["Proportionnalité", "Statistique", "Repérage", "Sphère et boule", "Polygone régulier", "Pyramide et cône de révolution"]),
    ],
    "3ème": [
        (T1, ["Renforcement de capacité", "Racine carrée et Valeur absolue", "Triangle rectangle", "Monôme et polynôme", "Thales", "Equation et Inéquation",
              "Vecteur et Homothétie"]),
        (T2, ["Repère", "Equation d’une droite", "Application affine", "Système dans IR²", "Statistique", "Angles et Rotation", "Symétrie centrale et Axiale"]),
        (T3, ["Pyramide et cône", "Sujet types"]),
    ],
    "2nde": [("Programme de l'année", ["Vecteurs et repérage", "Valeur absolue et intervalles"])],
    "1ére": [("Programme de l'année", ["Dérivation fonctionnelle", "Polynômes du second degré"])],
    "Terminale": [("Programme de l'année", ["Nombres complexes", "Calcul intégral"])],
    "1ére année": [
        ("Semestre 1", ["Algèbre 1", "Algèbre linéaire 1", "Mécanique du point matériel", "Analyse 1", "Électrostatique", "Thermodynamique chimique",
                        "Informatique de base 1"]),
        ("Semestre 2", ["Analyse 2", "Algorithmique", "Atomistique", "Algèbre 2", "Électricité", "Algèbre linéaire 2", "Optique géométrique",
                        "Informatique de base 2"]),
    ],
    "2éme année": [
        ("Semestre 3", ["Topologie 1", "Informatique 3", "Analyse 3", "Analyse 4", "Algèbre linéaire 2", "Probabilités 1", "Analyse numérique 1",
                        "Mécanique du solide"]),
        ("Semestre 4", ["Analyse 5", "Algèbre 3", "Analyse numérique 2", "Statistique", "Géométrie", "Informatique 4", "Électromagnétisme"]),
    ],
}

# nom affiché -> clé interne des banques de questions (modules de licence)
UNIV_CLES = {
    "Algèbre 1": "Algebre 1", "Algèbre linéaire 1": "Algebre lineaire 1", "Mécanique du point matériel": "Mecanique du point materielle",
    "Analyse 1": "Analyse 1", "Électrostatique": "Electrostatique", "Thermodynamique chimique": "Thermodynamique chimique",
    "Informatique de base 1": "Informatique de base 1", "Analyse 2": "Analyse 2", "Algorithmique": "Algorithmique", "Atomistique": "Atomistique",
    "Algèbre 2": "Algebre 2", "Électricité": "Electricite", "Algèbre linéaire 2": "Algebre lineaire 2", "Optique géométrique": "Optique Geometrique",
    "Informatique de base 2": "Informatique de base 2", "Topologie 1": "Topologie 1", "Informatique 3": "Informatique 3", "Analyse 3": "Analyse 3",
    "Analyse 4": "Analyse 4", "Probabilités 1": "Probabilites 1", "Analyse numérique 1": "Analyse numerique 1", "Mécanique du solide": "Mecanique du solide",
    "Analyse 5": "Analyse 5", "Algèbre 3": "Algebre 3", "Analyse numérique 2": "Analyse numerique 2", "Statistique": "Statistique",
    "Géométrie": "Geometrie", "Informatique 4": "Informatique 4", "Électromagnétisme": "Electromagnetisme",
}
CLASSES_UNIV = ("1ére année", "2éme année")

PROGRESSION_OFFICIELLE = {cl: [c for _, chs in per for c in chs] for cl, per in PROGRAMME.items()}


def periodes(classe):
    return PROGRAMME.get(classe, [])


def periode_de(classe, chapitre):
    for nom, chs in PROGRAMME.get(classe, []):
        if chapitre in chs:
            return nom
    return ""


def cle_banque(classe, chapitre):
    """Clé de la banque de variantes (None si inconnue)."""
    if classe in CLASSES_UNIV:
        return UNIV_CLES.get(chapitre)
    return "%s|%s" % (classe, chapitre)


def etiquette_saison(classe):
    return "semestre" if classe in CLASSES_UNIV else ("année" if classe in ("2nde", "1ére", "Terminale") else "trimestre")
