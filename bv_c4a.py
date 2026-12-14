# -*- coding: utf-8 -*-
"""4ème (1/2) : PGCD/PPCM, rationnels, distance point-droite, secteurs, symétries, projection, triangles, cercle."""
from bv_core import *
from bv_c6 import reg, C4, C3
from bv_c6c import Nn, rel_s, SY_STAT
from bv_c5 import sy5b, me5

S4 = [C4]
TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (6, 8, 10), (9, 12, 15), (12, 16, 20), (15, 20, 25), (10, 24, 26), (9, 40, 41), (12, 35, 37)]


# ---------------------------------------------------------------- PGDC et PPCM
def pp_pgcd(r, p):
    g = ri(r, 2, 12)
    a, b = g * ri(r, 2, 8 * r.fd), g * ri(r, 2, 8 * r.fd)
    if a == b:
        b += g
    d = math.gcd(a, b)
    if p == 0:
        return N(r, "Calcule le PGCD de $%d$ et $%d$." % (a, b), d, "Algorithme d'Euclide ou décomposition : $PGCD(%d,%d)=%d$." % (a, b, d))
    if p == 1:
        return N(r, "Calcule le PPCM de $%d$ et $%d$." % (a, b), ppcm(a, b), "$PPCM = \\frac{a\\times b}{PGCD} = \\frac{%d\\times%d}{%d}$." % (a, b, d))
    if p == 2:
        return YN(r, "Les nombres $%d$ et $%d$ sont-ils premiers entre eux ?" % (a, b), d == 1, "Premiers entre eux $\\iff PGCD=1$ ; ici $PGCD=%d$." % d)
    if p == 3:
        return N(r, "$PGCD(%d,%d)=%d$. Calcule $PPCM(%d,%d)$." % (a, b, d, a, b), ppcm(a, b), "$PPCM=\\frac{ab}{PGCD}$.")
    if p == 4:
        return N(r, "$PGCD(%d,%d)=%d$ et $PPCM(%d,%d)=%d$. Calcule le produit $%d\\times%d$." % (a, b, d, a, b, ppcm(a, b), a, b), a * b, "$a\\times b = PGCD\\times PPCM$.")
    if p == 5:
        c = ri(r, 2, 9)
        return N(r, "Calcule le PGCD de $%d$ et $%d$." % (a * c, b * c), d * c, "$PGCD(ka,kb)=k\\times PGCD(a,b)$.")
    q, rr = divmod(max(a, b), min(a, b))
    return N(r, "Dans l'algorithme d'Euclide pour $%d$ et $%d$, quel est le premier reste non nul ? (si $%d$ divise $%d$, réponds $%d$)" % (max(a, b), min(a, b), min(a, b), max(a, b), min(a, b)), rr if rr else min(a, b), "On divise $%d$ par $%d$ : reste $%d$." % (max(a, b), min(a, b), rr))


def pp_pb(r, p):
    g = ri(r, 3, 12)
    a, b = g * ri(r, 3, 9 * r.fd), g * ri(r, 3, 9 * r.fd)
    if a == b:
        b += g
    d = math.gcd(a, b)
    if p == 0:
        return N(r, "On veut répartir $%d$ stylos et $%d$ cahiers en lots identiques, sans reste. Quel est le plus grand nombre de lots ?" % (a, b), d, "C'est le PGCD de $%d$ et $%d$." % (a, b))
    if p == 1:
        return N(r, "Deux bus partent ensemble. L'un repasse toutes les $%d$ min, l'autre toutes les $%d$ min. Après combien de minutes repartent-ils ensemble pour la première fois ?" % (a, b), ppcm(a, b), "C'est le PPCM.", "min")
    if p == 2:
        return N(r, "On pave un rectangle de $%d$ cm sur $%d$ cm avec des carrés identiques les plus grands possibles. Quel est le côté d'un carré ?" % (a, b), d, "Côté $=PGCD(%d,%d)$." % (a, b), "cm")
    if p == 3:
        return N(r, "Dans le problème du carrelage ci-dessus ($%d$ cm sur $%d$ cm), combien de carrés faut-il ?" % (a, b), (a // d) * (b // d), "$\\frac{%d}{%d}\\times\\frac{%d}{%d}$." % (a, d, b, d))
    if p == 4:
        return N(r, "Deux feux clignotent toutes les $%d$ s et $%d$ s. Ils s'allument ensemble à $0$ s. Quand s'allument-ils de nouveau ensemble ?" % (a, b), ppcm(a, b), "PPCM.", "s")
    n1, n2 = a // d, b // d
    return N(r, "On partage $%d$ billes rouges et $%d$ billes bleues en $%d$ sacs identiques (le maximum). Combien de billes rouges par sac ?" % (a, b, d), n1, "Nombre de sacs $=PGCD=%d$ ; rouges par sac $=%d\\div%d$." % (d, a, d))


def pp_frac(r, p):
    g = ri(r, 2, 12)
    n, d = ri(r, 2, 9), ri(r, 2, 9)
    while math.gcd(n, d) != 1 or n == d:
        n, d = ri(r, 2, 9), ri(r, 2, 9)
    f = Fraction(n, d)
    if p == 0:
        return N(r, "Rends irréductible $\\frac{%d}{%d}$." % (n * g, d * g), f, "$PGCD(%d,%d)=%d$ : on divise par $%d$." % (n * g, d * g, g, g))
    if p == 1:
        return N(r, "Quel est le PGCD du numérateur et du dénominateur de $\\frac{%d}{%d}$ ?" % (n * g, d * g), g, "$PGCD(%d,%d)=%d$." % (n * g, d * g, g))
    return N(r, "Calcule $\\frac{%d}{%d} + \\frac{%d}{%d}$ (réponse simplifiée)." % (n, d, g, d * g), f + Fraction(g, d * g), "On met sur le dénominateur commun $%d$." % (d * g))


reg(S4, "PGDC et PPCM", [
    ("Calculs de PGCD / PPCM", paliers(pp_pgcd), grille(list(range(7)), 4)),
    ("Problèmes", paliers(pp_pb), grille(list(range(6)), 4)),
    ("Fractions irréductibles", paliers(pp_frac), grille(list(range(3)), 4)),
])


# ---------------------------------------------------------------- Nombres rationnels
def ra_op(r, p):
    def fr_():
        return Fraction(r.choice([-1, 1]) * ri(r, 1, 7), ri(r, 2, 8))
    A, B = fr_(), fr_()
    if A == 0 or B == 0 or A == B:
        A, B = Fraction(1, 2), Fraction(-2, 3)
    s = lambda f: ("\\left(%s\\right)" % fmt(f)) if f < 0 else fmt(f)
    if p == 0:
        return Nn(r, "Calcule $%s + %s$." % (s(A), s(B)), A + B, "Dénominateur commun puis addition.")
    if p == 1:
        return Nn(r, "Calcule $%s - %s$." % (s(A), s(B)), A - B, "On ajoute l'opposé.")
    if p == 2:
        return Nn(r, "Calcule $%s \\times %s$." % (s(A), s(B)), A * B, "Numérateurs entre eux, dénominateurs entre eux, signe selon la règle.")
    if p == 3:
        return Nn(r, "Calcule $%s \\div %s$." % (s(A), s(B)), A / B, "On multiplie par l'inverse de $%s$." % s(B))
    if p == 4:
        return Nn(r, "Quel est l'opposé de $%s$ ?" % s(A), -A, "On change le signe.")
    if p == 5:
        return Nn(r, "Quel est l'inverse de $%s$ ?" % s(A), 1 / A, "L'inverse de $\\frac ab$ est $\\frac ba$ (même signe).")
    if p == 6:
        return T(r, "Compare $%s$ et $%s$." % (s(A), s(B)), M(">" if A > B else "<"), [M(x) for x in "<>=" if x != (">" if A > B else "<")], "On réduit au même dénominateur ou on compare les valeurs décimales.")
    return Nn(r, "Calcule $%s \\times 2 - %s$." % (s(A), s(B)), 2 * A - B, "Multiplication d'abord.")


def ra_cl(r, p):
    n, d = ri(r, 1, 9), r.choice([2, 4, 5, 8, 10, 20, 25])
    if p == 0:
        return N(r, "Écris $\\frac{%d}{%d}$ sous forme décimale." % (n, d), n / d, "$%d \\div %d$." % (n, d))
    if p == 1:
        return YN(r, "Le nombre $\\frac{1}{%d}$ est-il un nombre décimal ?" % r.choice([3, 6, 7, 9, 2, 4, 5, 8]), None, "") if False else \
            (lambda q: YN(r, "Le nombre $\\frac{1}{%d}$ est-il un nombre décimal ?" % q, q in (2, 4, 5, 8, 10, 20, 25), "Un rationnel est décimal si son dénominateur irréductible n'a que $2$ et $5$ comme facteurs premiers."))(r.choice([3, 6, 7, 9, 2, 4, 5, 8, 12, 25]))
    if p == 2:
        a, b = ri(r, 1, 9), ri(r, 11, 30)
        return T(r, "Quel est le plus grand : $\\frac{%d}{%d}$ ou $%s$ ?" % (a, b, fmt(round(a / b + 0.1, 1))), M(fmt(round(a / b + 0.1, 1))), [M("\\frac{%d}{%d}" % (a, b))], "On compare en écriture décimale.") if round(a / b + 0.1, 1) != a / b else N(r, "Calcule $\\frac12+\\frac12$.", 1, "")
    if p == 3:
        return N(r, "Ranger de $\\frac{1}{2}$, $\\frac{1}{3}$, $\\frac{1}{4}$ : quel est le plus petit dénominateur donnant la plus grande fraction ?", 2, "Plus le dénominateur est petit, plus la fraction est grande.")
    return Nn(r, "Calcule $-\\frac{%d}{%d} + 1$." % (n, d * 2 + n), Fraction(d * 2, d * 2 + n), "$1 = \\frac{%d}{%d}$." % (d * 2 + n, d * 2 + n))


def ra_pb(r, p):
    a, b = ri(r, 2, 9), ri(r, 2, 9)
    d = ri(r, 3, 9)
    n = d * ri(r, 3, 12 * r.fd)
    if p == 0:
        return N(r, "Un puits est rempli aux $\\frac{%d}{%d}$ d'une capacité de $%d$ L. Combien de litres contient-il ?" % (a % d or 1, d, n), n // d * (a % d or 1), "$\\frac{%d}{%d}\\times%d$." % (a % d or 1, d, n), "L")
    if p == 1:
        return N(r, "Après avoir dépensé $\\frac{1}{%d}$ de son argent, Awa a encore $%d$ F. Quelle somme avait-elle au départ ?" % (d, n // d * (d - 1)), n, "Il lui reste $\\frac{%d}{%d}$ de la somme totale." % (d - 1, d), "F")
    if p == 2:
        return N(r, "Moussa lit $\\frac{%d}{%d}$ d'un livre de $%d$ pages le lundi. Combien de pages lui reste-t-il ?" % (1, d, n), n - n // d, "Il reste $\\frac{%d}{%d}$ du livre." % (d - 1, d), "pages")
    return N(r, "Quelle fraction représentent $%d$ élèves sur $%d$ ? (réponse simplifiée)" % (a, a * b), Fraction(1, b), "$\\frac{%d}{%d}=\\frac1{%d}$." % (a, a * b, b))


reg(S4, "Nombres rationnels", [
    ("Opérations sur les rationnels", paliers(ra_op), grille(list(range(8)), 4)),
    ("Écritures et classement", paliers(ra_cl), grille(list(range(5)), 4)),
    ("Problèmes", paliers(ra_pb), grille(list(range(4)), 4)),
])


# ---------------------------------------------------------------- Distance d'un point à une droite
def dp(r, p):
    a, b, c = r.choice(TRIPLES)
    k = ri(r, 1, 3)
    a, b, c = a * k, b * k, c * k
    if p == 0:
        return N(r, "Le point A est à $%d$ cm de la droite $(d)$ : la distance de A à $(d)$ est mesurée par…" % a, a, "C'est la longueur de la perpendiculaire $AH$ avec H sur $(d)$.", "cm") if False else \
            N(r, "H est le pied de la perpendiculaire à $(d)$ issue de A, avec $AH = %d$ cm. Quelle est la distance de A à $(d)$ ?" % a, a, "Distance $=AH$ (le plus court chemin).", "cm")
    if p == 1:
        return N(r, "A est un point, $(d)$ une droite, H le pied de la perpendiculaire issue de A. Si B est un point de $(d)$ avec $HB = %d$ cm et $AH = %d$ cm, calcule $AB$." % (b, a), c, "Pythagore dans AHB (angle droit en H) : $\\sqrt{%d^2+%d^2}$." % (a, b), "cm")
    if p == 2:
        return N(r, "Dans le triangle ABC rectangle en B, quelle est la distance de A à la droite $(BC)$ si $AB = %d$ cm ?" % a, a, "$(AB)\\perp(BC)$ donc la distance est $AB$.", "cm")
    if p == 3:
        base, h = 2 * ri(r, 3, 9 * r.fd), ri(r, 2, 9 * r.fd)
        return N(r, "L'aire du triangle ABC vaut $%d$ cm² et $BC = %d$ cm. Quelle est la distance de A à $(BC)$ ?" % (base * h // 2, base), h, "Aire $=\\frac{BC\\times h}{2}$ donc $h=\\frac{2\\times aire}{BC}$.", "cm")
    if p == 4:
        return N(r, "Quelle est la distance du centre O d'un cercle de rayon $%d$ cm à une tangente à ce cercle ?" % a, a, "La tangente est perpendiculaire au rayon au point de contact.", "cm")
    if p == 5:
        d = ri(r, 1, 14)
        rho = ri(r, 2, 12)
        pos = "sécante" if d < rho else "tangente" if d == rho else "extérieure"
        return T(r, "Un cercle de centre O a pour rayon $%d$ cm. La distance de O à la droite $(d)$ est $%d$ cm. La droite $(d)$ est…" % (rho, d), pos, [x for x in ("sécante", "tangente", "extérieure") if x != pos], "Distance $<r$ : sécante ; $=r$ : tangente ; $>r$ : extérieure.")
    x = ri(r, 2, 15)
    return N(r, "Dans un repère orthonormé, quelle est la distance du point $A(%d\\,;\\,%d)$ à l'axe des abscisses ?" % (x, a), a, "C'est la valeur absolue de l'ordonnée.") if p == 6 else \
        N(r, "Dans un repère orthonormé, quelle est la distance du point $A(%d\\,;\\,%d)$ à l'axe des ordonnées ?" % (x, a), x, "C'est la valeur absolue de l'abscisse.")


reg(S4, "Distance d’un point à une droite", [("Distance d'un point à une droite", paliers(dp), grille(list(range(8)), 7))])


# ---------------------------------------------------------------- Secteurs angulaires
def sa(r, p):
    pc = r.choice([5, 10, 15, 20, 25, 30, 40, 50, 60, 75, 80])
    n = r.choice([20, 40, 60, 80, 100, 120, 180, 200, 360]) * r.fd
    R = ri(r, 3, 12 * r.fd)
    al = r.choice([30, 45, 60, 72, 90, 120, 135, 150, 180, 240])
    if p == 0:
        return N(r, "Dans un diagramme circulaire, une catégorie représente $%d\\,\\%%$ de l'effectif. Quel est l'angle de son secteur ?" % pc, 360 * pc / 100, "Angle $=360^\\circ\\times\\frac{%d}{100}$." % pc, "°")
    if p == 1:
        return N(r, "Une catégorie regroupe $%d$ élèves sur $%d$. Quel est l'angle (en degrés) de son secteur ?" % (n // 4, n), 90, "$\\frac{1}{4}$ de $360^\\circ$.", "°") if False else \
            N(r, "Une catégorie regroupe $%d$ élèves sur $%d$. Quel est l'angle du secteur correspondant ?" % (n // 4, n), 90, "$\\frac{%d}{%d}=\\frac14$ ; $\\frac14\\times360^\\circ$." % (n // 4, n), "°")
    if p == 2:
        return N(r, "Un secteur angulaire de $%d^\\circ$ correspond à quel pourcentage du disque ?" % al, round(al / 3.6, 2), "$\\frac{%d}{360}\\times100$." % al, "%")
    if p == 3:
        return N(r, "Un secteur angulaire de $%d^\\circ$ dans un disque de $%d$ cm de rayon : quelle est la longueur de l'arc ? (réponse en fonction de $\\pi$, coefficient de $\\pi$)" % (al, R), round(2 * R * al / 360, 4), "$\\ell=2\\pi R\\times\\frac{\\alpha}{360}$.", "") if False else \
            N(r, "Un secteur angulaire de $%d^\\circ$ dans un disque de rayon $%d$ cm. Calcule la longueur de l'arc ($\\pi\\approx3{,}14$)." % (al, R), round(2 * 3.14 * R * al / 360, 2), "$\\ell=2\\pi R\\times\\frac{\\alpha}{360}$.", "cm")
    if p == 4:
        return N(r, "Un secteur angulaire de $%d^\\circ$ dans un disque de rayon $%d$ cm. Calcule son aire ($\\pi\\approx3{,}14$)." % (al, R), round(3.14 * R * R * al / 360, 2), "$A=\\pi R^2\\times\\frac{\\alpha}{360}$.", "cm²")
    if p == 5:
        return N(r, "Un demi-disque correspond à un secteur d'angle…", 180, "Un demi-disque est la moitié de $360^\\circ$.", "°")
    return N(r, "Un diagramme circulaire a 4 secteurs égaux. Quel est l'angle de chacun ?", 90, "$360\\div4$.", "°")


reg(S4, "Secteurs angulaires", [("Diagrammes circulaires et secteurs", paliers(sa), grille(list(range(7)), 8))])


# ---------------------------------------------------------------- Symétrie centrale et orthogonale (4ème)
def sy4(r, p):
    x, y, a, b = ri(r, -9, 9), ri(r, -9, 9), ri(r, -6, 6), ri(r, -6, 6)
    if p == 0:
        return Nn(r, "Quel est le symétrique de $A(%d\\,;\\,%d)$ par rapport au point $I(%d\\,;\\,%d)$ ? Donne l'abscisse." % (x, y, a, b), 2 * a - x, "$x'=2x_I-x$.")
    if p == 1:
        return Nn(r, "Quel est le symétrique de $A(%d\\,;\\,%d)$ par rapport au point $I(%d\\,;\\,%d)$ ? Donne l'ordonnée." % (x, y, a, b), 2 * b - y, "$y'=2y_I-y$.")
    if p == 2:
        return Nn(r, "Symétrique de $A(%d\\,;\\,%d)$ par rapport à la droite $x=%d$ : abscisse ?" % (x, y, a), 2 * a - x, "Axe vertical : $x'=2a-x$, $y'=y$.")
    if p == 3:
        return Nn(r, "Symétrique de $A(%d\\,;\\,%d)$ par rapport à la droite $y=%d$ : ordonnée ?" % (x, y, b), 2 * b - y, "Axe horizontal : $y'=2b-y$.")
    if p == 4:
        return YN(r, "Un parallélogramme possède-t-il un centre de symétrie ?", True, "Le point d'intersection de ses diagonales.")
    if p == 5:
        return N(r, "Un angle de $%d^\\circ$ a pour symétrique par rapport à une droite un angle de combien de degrés ?" % (abs(x) * 5 + 20), abs(x) * 5 + 20, "Une symétrie conserve les angles.", "°")
    if p == 6:
        return N(r, "Le symétrique d'un cercle de rayon $%d$ cm par une symétrie est un cercle de rayon…" % (abs(x) + 2), abs(x) + 2, "Conservation des longueurs.", "cm")
    return YN(r, "Une symétrie centrale transforme-t-elle une droite en une droite parallèle ?", True, "Oui : l'image d'une droite par une symétrie centrale lui est parallèle.")


reg(S4, "Symétrie centrale et orthogonale", [
    ("Symétries dans un repère", paliers(sy4), grille(list(range(8)), 5)),
    ("Symétries (rappels 5ème)", paliers(sy5b), grille(list(range(6)), 2)),
    ("Connaissances", lambda r, q: T(r, *q), SY_STAT),
])


# ---------------------------------------------------------------- Projection
def pj(r, p):
    k = r.choice([Fraction(1, 2), Fraction(1, 3), Fraction(2, 3), Fraction(1, 4), Fraction(3, 4), Fraction(2, 5)])
    L = k.denominator * ri(r, 2, 6 * r.fd)
    x, y = ri(r, -9, 9), ri(r, -9, 9)
    if p == 0:
        return N(r, "Trois points alignés A, B, C se projettent en A', B', C' (projection parallèle sur une droite). Si $AB=%s\\,AC$ et $A'C'=%d$ cm, calcule $A'B'$." % (fmt(k), L), k * L, "La projection conserve les rapports de longueurs.", "cm")
    if p == 1:
        return N(r, "B est le milieu de $[AC]$ et $A'C'=%d$ cm. Que vaut $A'B'$ ?" % (2 * L), L, "La projection conserve le milieu.", "cm")
    if p == 2:
        return Nn(r, "Le projeté orthogonal de $M(%d\\,;\\,%d)$ sur l'axe des abscisses a pour abscisse :" % (x, y), x, "On garde l'abscisse, l'ordonnée devient $0$.")
    if p == 3:
        return Nn(r, "Le projeté orthogonal de $M(%d\\,;\\,%d)$ sur l'axe des ordonnées a pour ordonnée :" % (x, y), y, "On garde l'ordonnée, l'abscisse devient $0$.")
    if p == 4:
        return N(r, "La projection orthogonale du point M sur une droite $(d)$ est H. Que vaut $\\widehat{MHA}$ si A est un point de $(d)$, $A\\ne H$ ?", 90, "$(MH)\\perp(d)$.", "°")
    if p == 5:
        return YN(r, "La projection conserve-t-elle toujours les longueurs ?", False, "Non : seulement les rapports sur une même droite, pas les longueurs en général.")
    return N(r, "Un segment $[AB]$ de $%d$ cm est parallèle à la droite de projection. Quelle est la longueur de son projeté $[A'B']$ (projection orthogonale sur la droite parallèle $[AB]$) ?" % (L + 2), L + 2, "Un segment parallèle à la droite de projection garde sa longueur.", "cm")


reg(S4, "Projection", [("Projection", paliers(pj), grille(list(range(7)), 8))])


# ---------------------------------------------------------------- Les triangles (4ème)
def tr4(r, p):
    a, b, c = r.choice(TRIPLES)
    k = ri(r, 1, 3 * r.fd)
    a, b, c = a * k, b * k, c * k
    if p == 0:
        return N(r, "ABC est rectangle en A avec $AB=%d$ cm et $AC=%d$ cm. Calcule $BC$." % (a, b), c, "Pythagore : $BC^2=%d^2+%d^2=%d$." % (a, b, c * c), "cm")
    if p == 1:
        return N(r, "ABC est rectangle en A avec $BC=%d$ cm et $AB=%d$ cm. Calcule $AC$." % (c, a), b, "Pythagore : $AC^2=%d^2-%d^2=%d$." % (c, a, b * b), "cm")
    if p == 2:
        return YN(r, "Un triangle de côtés $%d$ cm, $%d$ cm, $%d$ cm est-il rectangle ?" % (a, b, c + r.choice([0, 0, 1])), None, "") if False else \
            (lambda cc: YN(r, "Un triangle de côtés $%d$ cm, $%d$ cm, $%d$ cm est-il rectangle ?" % (a, b, cc), cc == c, "On compare $%d^2+%d^2=%d$ et $%d^2=%d$." % (a, b, a * a + b * b, cc, cc * cc)))(c + r.choice([0, 0, 1]))
    if p == 3:
        return N(r, "Dans ABC, I et J sont les milieux de $[AB]$ et $[AC]$, et $BC=%d$ cm. Calcule $IJ$." % (2 * a), a, "Droite des milieux : $IJ=\\frac{BC}{2}$.", "cm")
    if p == 4:
        return N(r, "Dans ABC, I et J sont les milieux de $[AB]$ et $[AC]$ et $IJ=%d$ cm. Calcule $BC$." % a, 2 * a, "$BC=2IJ$.", "cm")
    if p == 5:
        return N(r, "Dans un triangle, G est le centre de gravité et $AI=%d$ cm (I milieu de $[BC]$). Calcule $AG$." % (3 * a), 2 * a, "$AG=\\frac23AI$.", "cm")
    if p == 6:
        return N(r, "Dans un triangle rectangle, la médiane issue de l'angle droit mesure $%d$ cm. Quelle est la longueur de l'hypoténuse ?" % a, 2 * a, "La médiane relative à l'hypoténuse vaut la moitié de l'hypoténuse.", "cm")
    if p == 7:
        return N(r, "Quelle est l'aire d'un triangle rectangle de côtés de l'angle droit $%d$ cm et $%d$ cm ?" % (a, b), a * b // 2 if (a * b) % 2 == 0 else a * b / 2, "$\\frac{a\\times b}{2}$.", "cm²")
    return N(r, "Les hauteurs d'un triangle se coupent en un point appelé orthocentre. Combien de hauteurs faut-il tracer au minimum pour le trouver ?", 2, "Deux hauteurs suffisent : leur intersection est l'orthocentre.")


reg(S4, "Les triangles", [("Triangles (Pythagore, milieux, droites remarquables)", paliers(tr4), grille(list(range(9)), 6))])


# ---------------------------------------------------------------- Cercle (4ème)
def ce4(r, p):
    R = ri(r, 2, 14 * r.fd)
    a, b, c = r.choice(TRIPLES)
    if p == 0:
        return N(r, "Quel est le périmètre d'un cercle de rayon $%d$ cm ? ($\\pi\\approx3{,}14$)" % R, round(2 * 3.14 * R, 2), "$P=2\\pi R$.", "cm")
    if p == 1:
        return N(r, "Quelle est l'aire d'un disque de rayon $%d$ cm ? ($\\pi\\approx3{,}14$)" % R, round(3.14 * R * R, 2), "$A=\\pi R^2$.", "cm²")
    if p == 2:
        return T(r, "L'aire d'un disque de rayon $%d$ cm vaut, en fonction de $\\pi$ :" % R, M("%d\\pi" % (R * R)), [M("%d\\pi" % (2 * R)), M("%d\\pi" % (R * R * R)), M("%d\\pi" % (R * R * 2))], "$A=\\pi R^2=%d\\pi$." % (R * R))
    if p == 3:
        return N(r, "Un triangle ABC est inscrit dans le cercle de diamètre $[BC]$ (A sur le cercle, $A\\ne B,C$). Combien mesure $\\widehat{BAC}$ ?", 90, "Un triangle inscrit dans un demi-cercle est rectangle.", "°")
    if p == 4:
        return N(r, "Le diamètre $[BC]$ d'un cercle mesure $%d$ cm et A est sur le cercle avec $AB=%d$ cm. Calcule $AC$." % (c, a), b, "Triangle rectangle en A : Pythagore.", "cm")
    if p == 5:
        return N(r, "Une tangente en M à un cercle de centre O coupe… quel angle forme-t-elle avec le rayon $[OM]$ ?", 90, "La tangente est perpendiculaire au rayon.", "°")
    if p == 6:
        d1, r1, r2 = ri(r, 2, 15), ri(r, 2, 9), ri(r, 2, 9)
        pos = "extérieurs" if d1 > r1 + r2 else "tangents extérieurement" if d1 == r1 + r2 else "sécants" if d1 > abs(r1 - r2) else "tangents intérieurement" if d1 == abs(r1 - r2) else "inclus l'un dans l'autre"
        return T(r, "Deux cercles de rayons $%d$ cm et $%d$ cm ont leurs centres distants de $%d$ cm. Ils sont…" % (r1, r2, d1), pos, [x for x in ("extérieurs", "tangents extérieurement", "sécants", "tangents intérieurement", "inclus l'un dans l'autre") if x != pos][:3], "On compare $d$ à $r_1+r_2$ et à $|r_1-r_2|$.")
    if p == 7:
        return N(r, "La corde $[AB]$ de longueur $%d$ cm est à distance $%d$ cm du centre d'un cercle. Quel est le rayon ?" % (2 * a, b), c, "Le pied de la perpendiculaire est le milieu : Pythagore $\\sqrt{%d^2+%d^2}$." % (a, b), "cm")
    return N(r, "Un cercle de rayon $%d$ cm : quelle est la longueur de son diamètre ?" % R, 2 * R, "$d=2R$.", "cm")


reg(S4, "Cercle", [("Cercle", paliers(ce4), grille(list(range(9)), 6))])
