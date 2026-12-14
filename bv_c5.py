# -*- coding: utf-8 -*-
"""5ème : 16 chapitres."""
from bv_core import *
from bv_c6 import reg, C5, C4, C3, S6, ARITH5, a_div
from bv_c6c import (rel_op, rel_temp, rel_ordre, sy_axes, SYM_AXES, sy_pt, SY_STAT, po_pct, po_ech, pr_prix, pr_tab, Nn, rel_s)
from bv_c6b import DEG, ang_type

S5 = [C5]


# ---------------------------------------------------------------- Nombres décimaux relatifs
def dr_op(r, p):
    f = lambda: round(r.choice([-1, 1]) * r.uniform(0.5, 9 * r.fd), 1)
    a, b = f(), f()
    sa, sb = "(%s)" % fmt(a) if a < 0 else fmt(a), "(%s)" % fmt(b) if b < 0 else fmt(b)
    if p == 0:
        return Nn(r, "Calcule $%s + %s$." % (sa, sb), round(a + b, 2), "On applique la règle des signes : $%s$." % fmt(round(a + b, 2)))
    if p == 1:
        return Nn(r, "Calcule $%s - %s$." % (sa, sb), round(a - b, 2), "Soustraire = ajouter l'opposé : $%s$." % fmt(round(a - b, 2)))
    if p == 2:
        return Nn(r, "Calcule $%s \\times %s$." % (sa, sb), round(a * b, 2), "Produit des valeurs absolues, signe selon la règle : $%s$." % fmt(round(a * b, 2)))
    if p == 3:
        return Nn(r, "Quel est l'opposé de $%s$ ?" % fmt(a), -a, "On change le signe.")
    if p == 4:
        return Nn(r, "Quelle est la distance à zéro de $%s$ ?" % fmt(a), abs(a), "Valeur absolue.")
    if p == 5:
        return Nn(r, "Calcule $%s \\times 10$." % sa, round(a * 10, 1), "On décale la virgule d'un rang.")
    c = ri(r, -9, 9) or 2
    return Nn(r, "Calcule $%s + %s + (%d)$." % (sa, sb, c), round(a + b + c, 2), "On additionne de gauche à droite.")


def dr_reg(r, p):
    a, b, c = ri(r, 2, 9), ri(r, -9, -2), ri(r, 2, 9)
    if p == 0:
        return Nn(r, "Calcule $%d - %d - (%d)$." % (a, c, b), a - c - b, "Soustraire $(%d)$ revient à ajouter $%d$." % (b, -b))
    if p == 1:
        return Nn(r, "Calcule $(%d) \\times (%d) \\times (%d)$." % (b, a, b), b * a * b, "Deux facteurs négatifs : produit positif.")
    if p == 2:
        return Nn(r, "Calcule $(%d)^2$." % b, b * b, "Un carré est toujours positif.")
    if p == 3:
        return Nn(r, "Calcule $-%d^2$." % abs(b), -b * b, "Le signe $-$ n'est pas dans la puissance : $-(%d^2)$." % abs(b))
    return Nn(r, "Calcule $%d + (%d) \\times %d$." % (a, b, c), a + b * c, "Multiplication d'abord.")


reg(S5, "Nombres décimaux relatifs", [
    ("Opérations sur décimaux relatifs", paliers(dr_op), grille(list(range(7)), 4)),
    ("Entiers relatifs (rappels)", paliers(rel_op), grille(list(range(8)), 2)),
    ("Calculs enchaînés", paliers(dr_reg), grille(list(range(5)), 3)),
    ("Problèmes", paliers(rel_temp), grille([0, 1, 2, 3], 2)),
    ("Ordre et distance", paliers(rel_ordre), grille([0, 1, 2, 3], 2)),
])


# ---------------------------------------------------------------- Puissance
def pu_val(r, p):
    a, n = ri(r, 2, 9), ri(r, 2, 4)
    if p == 0:
        return N(r, "Calcule $%d^%d$." % (a, n), a ** n, "$%d^%d = %s$." % (a, n, " \\times ".join([str(a)] * n)))
    if p == 1:
        return N(r, "Calcule $%d^0$." % a, 1, "Tout nombre non nul à la puissance $0$ vaut $1$.")
    if p == 2:
        return N(r, "Calcule $%d^1$." % a, a, "$a^1 = a$.")
    if p == 3:
        return N(r, "Calcule $10^%d$." % n, 10 ** n, "$10^n$ s'écrit $1$ suivi de $n$ zéros.")
    if p == 4:
        return Nn(r, "Calcule $(-%d)^%d$." % (a, n), (-a) ** n, "Exposant %s : résultat %s." % ("pair" if n % 2 == 0 else "impair", "positif" if n % 2 == 0 else "négatif"))
    if p == 5:
        return N(r, "Calcule $2^%d$." % (n + 3), 2 ** (n + 3), "On multiplie $2$ par lui-même $%d$ fois." % (n + 3))
    return N(r, "Calcule $%d^2 + %d^2$." % (a, n), a * a + n * n, "$%d + %d = %d$." % (a * a, n * n, a * a + n * n))


def pu_regle(r, p):
    a, m, n = ri(r, 2, 9), ri(r, 2, 7), ri(r, 2, 7)
    if p == 0:
        return T(r, "Écris $%d^{%d} \\times %d^{%d}$ sous la forme d'une seule puissance." % (a, m, a, n), M("%d^{%d}" % (a, m + n)), [M("%d^{%d}" % (a, m * n)), M("%d^{%d}" % (a * a, m + n)), M("%d^{%d}" % (a, abs(m - n)))], "On additionne les exposants : $a^m\\times a^n=a^{m+n}$.")
    if p == 1:
        m = max(m, n) + 1
        return T(r, "Écris $\\frac{%d^{%d}}{%d^{%d}}$ sous la forme d'une seule puissance." % (a, m, a, n), M("%d^{%d}" % (a, m - n)), [M("%d^{%d}" % (a, m + n)), M("%d^{%d}" % (a, m * n)), M("1^{%d}" % (m - n))], "On soustrait les exposants.")
    if p == 2:
        return T(r, "Écris $(%d^{%d})^{%d}$ sous la forme d'une seule puissance." % (a, m, n), M("%d^{%d}" % (a, m * n)), [M("%d^{%d}" % (a, m + n)), M("%d^{%d}" % (a * m, n)), M("%d^{%d}" % (a, m ** n))], "On multiplie les exposants : $(a^m)^n=a^{mn}$.")
    if p == 3:
        return T(r, "Écris $%d^{%d} \\times 10^{%d}$ comme $%d \\times 10^{k}$ : quelle est la valeur de $k$ ?" % (a, 1, m, a), str(m), [str(m + 1), str(m - 1), str(a)], "Déjà sous cette forme.")
    if p == 4:
        return N(r, "Calcule $10^{%d} \\times 10^{%d}$ (exposant du résultat)." % (m, n), m + n, "$10^m\\times10^n=10^{m+n}$.")
    if p == 5:
        return N(r, "Écris $%d \\times 10^{%d}$ sous forme décimale." % (a, m), a * 10 ** m, "$%d$ suivi de $%d$ zéros." % (a, m))
    return N(r, "Écris $%s \\times 10^{-%d}$ sous forme décimale." % (a, m) if False else "Calcule $%d \\div 10^{%d}$." % (a * 10 ** m, m), a, "On divise par $10^%d$." % m)


def pu_carre(r, p):
    n = ri(r, 2, 15)
    ps = [k * k for k in range(1, 16)]
    if p == 0:
        return N(r, "Quel est le carré de $%d$ ?" % n, n * n, "$%d \\times %d$." % (n, n))
    if p == 1:
        return N(r, "Quel est le cube de $%d$ ?" % min(n, 9), min(n, 9) ** 3, "$a^3 = a \\times a \\times a$.")
    if p == 2:
        return N(r, "Quel nombre positif élevé au carré donne $%d$ ?" % (n * n), n, "$%d^2 = %d$." % (n, n * n))
    if p == 3:
        return YN(r, "Le nombre $%d$ est-il un carré parfait ?" % (n * n + r.choice([0, 0, 1, 2])), False, "") if False else \
            (lambda v: YN(r, "Le nombre $%d$ est-il un carré parfait ?" % v, v in ps, "Les carrés parfaits : $1, 4, 9, 16, 25, 36, \\ldots$"))(n * n + r.choice([0, 0, 1, 2]))
    return N(r, "Un carré a un côté de $%d$ cm. Quelle est son aire ?" % n, n * n, "Aire $= c^2$.", "cm²")


reg(S5, "Puissance", [
    ("Calculer une puissance", paliers(pu_val), grille(list(range(7)), 3)),
    ("Règles de calcul sur les puissances", paliers(pu_regle), grille(list(range(7)), 3)),
    ("Carrés et cubes", paliers(pu_carre), grille(list(range(5)), 3)),
])


# ---------------------------------------------------------------- Distance entre deux points
def di_d(r, p):
    a, b = ri(r, -9 * r.fd, 9 * r.fd), ri(r, -9 * r.fd, 9 * r.fd)
    if a == b:
        b += 3
    if p == 0:
        return N(r, "Sur une droite graduée, A a pour abscisse $%d$ et B $%d$. Calcule $AB$." % (a, b), abs(a - b), "$AB = |%d - %s| = %d$." % (a, rel_s(b), abs(a - b)))
    if p == 1:
        return N(r, "A a pour abscisse $%d$ et $AB = %d$ (B à droite de A). Quelle est l'abscisse de B ?" % (a, abs(b)), a + abs(b), "On ajoute la distance.")
    if p == 2:
        return N(r, "M est le milieu de $[AB]$ avec $A(%d)$ et $B(%d)$. Quelle est l'abscisse de M ?" % (a, b), Fraction(a + b, 2), "Milieu $=\\frac{a+b}{2}$.", neg=True) if False else \
            Nn(r, "M est le milieu de $[AB]$ avec $A(%d)$ et $B(%d)$. Quelle est l'abscisse de M ?" % (a, b), Fraction(a + b, 2), "Milieu $=\\frac{%d + %s}{2}$." % (a, rel_s(b)))
    if p == 3:
        return Nn(r, "M est le milieu de $[AB]$, $A(%d)$ et $M(%d)$. Quelle est l'abscisse de B ?" % (a, b), 2 * b - a, "$x_B = 2x_M - x_A$.")
    if p == 4:
        c = a + abs(b)
        return YN(r, "A$(%d)$, B$(%d)$, C$(%d)$ : le point B est-il entre A et C ?" % (a, a + 3, c + 4), True, "$%d < %d < %d$." % (a, a + 3, c + 4))
    x, y = ri(r, 2, 10), ri(r, 2, 10)
    return N(r, "Sur un quadrillage de $1$ cm, A et B sont sur la même ligne, séparés de $%d$ carreaux. A et C sont sur la même colonne, séparés de $%d$ carreaux. Calcule $AB + AC$ (en cm)." % (x, y), x + y, "$%d + %d$." % (x, y), "cm")


def di_ineg(r, p):
    a, b = ri(r, 2, 12), ri(r, 2, 12)
    if p == 0:
        return T(r, "Pour tous points A, B, C : $AC \\le AB + BC$. Cette inégalité s'appelle…", "l'inégalité triangulaire", ["le théorème de Pythagore", "la propriété de Thalès", "l'inégalité de Cauchy"], "Le plus court chemin est la ligne droite.")
    if p == 1:
        return N(r, "$AB = %d$ cm et $BC = %d$ cm. Quelle est la plus grande valeur possible de $AC$ ?" % (a, b), a + b, "$AC \\le AB + BC$ avec égalité si B est entre A et C.", "cm")
    if p == 2:
        return YN(r, "Un triangle ABC avec $AB = %d$, $BC = %d$, $AC = %d$ existe-t-il ?" % (a, b, a + b + 1), False, "$AC > AB + BC$ : impossible.")
    return YN(r, "Trois points A, B, C avec $AB = %d$, $BC = %d$, $AC = %d$ sont-ils alignés ?" % (a, b, a + b), True, "$AC = AB + BC$ : B est sur $[AC]$.")


def di_cercle(r, p):
    ra = ri(r, 2, 12)
    d = ri(r, 1, 20)
    pos = "à l'intérieur" if d < ra else "sur le cercle" if d == ra else "à l'extérieur"
    return T(r, "Un cercle de centre O a pour rayon $%d$ cm. Un point M vérifie $OM = %d$ cm. M est…" % (ra, d), pos, [x for x in ("à l'intérieur", "sur le cercle", "à l'extérieur") if x != pos], "On compare $OM$ au rayon.")


reg(S5, "Distance entre deux points", [
    ("Distances et milieux", paliers(di_d), grille(list(range(6)), 5)),
    ("Inégalité triangulaire", paliers(di_ineg), grille(list(range(4)), 4)),
    ("Position d'un point par rapport à un cercle", paliers(di_cercle), grille([0], 8)),
])


# ---------------------------------------------------------------- Angles (5ème)
def an5(r, p):
    x = ri(r, 20, 160)
    if p == 0:
        return N(r, "Deux angles opposés par le sommet : l'un mesure $%d^\\circ$. Combien mesure l'autre ?" % x, x, "Opposés par le sommet = égaux.", "°")
    if p == 1:
        return N(r, "Deux droites sécantes forment un angle de $%d^\\circ$. Combien mesure l'angle adjacent ?" % x, 180 - x, "Adjacents supplémentaires.", "°")
    if p == 2:
        return N(r, "Deux droites parallèles coupées par une sécante : des angles alternes-internes. L'un mesure $%d^\\circ$. Combien mesure l'autre ?" % x, x, "Alternes-internes égaux (droites parallèles).", "°")
    if p == 3:
        return N(r, "Deux droites parallèles coupées par une sécante : des angles correspondants. L'un mesure $%d^\\circ$. Combien mesure l'autre ?" % x, x, "Correspondants égaux (droites parallèles).", "°")
    if p == 4:
        return N(r, "Deux angles sont complémentaires : l'un mesure $%d^\\circ$. Combien mesure l'autre ?" % (x // 2), 90 - x // 2, "Somme $=90^\\circ$.", "°")
    if p == 5:
        y = ri(r, 20, 80)
        return N(r, "Dans un triangle ABC, $\\widehat A = %d^\\circ$ et $\\widehat B = %d^\\circ$. Combien mesure $\\widehat C$ ?" % (y, x // 3 + 10), 180 - y - x // 3 - 10, "Somme $=180^\\circ$.", "°")
    if p == 6:
        return N(r, "Un angle extérieur d'un triangle vaut la somme des deux angles non adjacents : $%d^\\circ + %d^\\circ$. Calcule-le." % (x // 3 + 10, x // 4 + 20), x // 3 + 10 + x // 4 + 20, "Propriété de l'angle extérieur.", "°")
    return N(r, "Un triangle isocèle a un angle à la base de $%d^\\circ$. Combien mesure l'angle au sommet ?" % (x // 3 + 20), 180 - 2 * (x // 3 + 20), "$180 - 2\\times$ angle à la base.", "°")


AN5_STAT = [
    ("Quand deux droites coupées par une sécante ont des angles alternes-internes égaux, elles sont…", "parallèles", ["perpendiculaires", "confondues obligatoirement", "sécantes"], "Réciproque de la propriété."),
    ("Des angles opposés par le sommet sont…", "égaux", ["supplémentaires", "complémentaires", "toujours droits"], "Propriété."),
    ("Des angles adjacents supplémentaires ont pour somme…", "$180^\\circ$", ["$90^\\circ$", "$360^\\circ$", "$45^\\circ$"], "Supplémentaires : $180^\\circ$."),
    ("La somme des angles d'un quadrilatère vaut…", "$360^\\circ$", ["$180^\\circ$", "$270^\\circ$", "$540^\\circ$"], "$(4-2)\\times180$."),
    ("La bissectrice d'un angle…", "le partage en deux angles égaux", ["est perpendiculaire à ses côtés", "le double", "est parallèle à un côté"], "Définition."),
]
reg(S5, "Angles", [
    ("Angles et parallèles", paliers(an5), grille(list(range(8)), 5)),
    ("Connaissances", lambda r, q: T(r, *q), AN5_STAT),
    ("Nature d'un angle", ang_type, [0, 30, 60, 89, 90, 91, 110, 150, 179, 180, 181, 250]),
])


# ---------------------------------------------------------------- Fraction (5ème)
def f5(r, p):
    d1, d2 = r.choice([2, 3, 4, 5, 6, 8, 9, 10]), r.choice([3, 4, 5, 6, 7, 8, 12])
    a, b = ri(r, 1, d1 - 1) if d1 > 1 else 1, ri(r, 1, d2 - 1)
    A, B = Fraction(a, d1), Fraction(b, d2)
    t = "\\frac{%d}{%d}" % (a, d1), "\\frac{%d}{%d}" % (b, d2)
    if p == 0:
        return N(r, "Calcule $%s + %s$." % t, A + B, "Dénominateur commun $%d$ : résultat $%s$." % (ppcm(d1, d2), fmt(A + B)))
    if p == 1:
        A, B = max(A, B), min(A, B)
        return N(r, "Calcule $%s - %s$." % ((\
            "\\frac{%d}{%d}" % (A.numerator, A.denominator)) if A.denominator > 1 else str(A), "\\frac{%d}{%d}" % (B.numerator, B.denominator) if B.denominator > 1 else str(B)), A - B, "Dénominateur commun puis soustraction.")
    if p == 2:
        return N(r, "Calcule $%s \\times %s$." % t, A * B, "On multiplie numérateurs et dénominateurs : $%s$." % fmt(A * B))
    if p == 3:
        return N(r, "Calcule $%s \\div %s$." % t, A / B, "Diviser, c'est multiplier par l'inverse : $%s$." % fmt(A / B))
    if p == 4:
        k = ri(r, 2, 9)
        return N(r, "Calcule $%s \\times %d$." % (t[0], k), A * k, "On multiplie le numérateur par $%d$." % k)
    if p == 5:
        return N(r, "Quel est l'inverse de $%s$ ?" % t[0], 1 / A, "Inverse de $\\frac{a}{b}$ : $\\frac{b}{a}$.")
    n = ri(r, 2, 9)
    return N(r, "Écris $%d + %s$ sous la forme d'une seule fraction." % (n, t[0]), n + A, "$%d = \\frac{%d}{%d}$ puis on additionne." % (n, n * d1, d1))


def f5_part(r, p):
    d = ri(r, 3, 9)
    n = ri(r, 1, d - 1)
    q = d * ri(r, 3, 15 * r.fd)
    if p == 0:
        return N(r, "Calcule $\\frac{%d}{%d}$ de $%d$." % (n, d, q), q // d * n, "On divise par $%d$ puis on multiplie par $%d$." % (d, n))
    if p == 1:
        return N(r, "Les $\\frac{%d}{%d}$ d'une somme valent $%d$ F. Quelle est la somme totale ?" % (n, d, q // d * n), q, "Total $= %d \\div %d \\times %d$." % (q // d * n, n, d), "F")
    return N(r, "Un réservoir de $%d$ L est rempli aux $\\frac{%d}{%d}$. Combien de litres manque-t-il ?" % (q, n, d), q - q // d * n, "Il manque $\\frac{%d}{%d}$ du réservoir." % (d - n, d), "L")


reg(S5, "Fraction", [
    ("Opérations sur les fractions", paliers(f5), grille(list(range(7)), 5)),
    ("Fraction d'une quantité", paliers(f5_part), grille(list(range(3)), 6)),
])


# ---------------------------------------------------------------- Calcul littéral (5ème)
def cl5(r, p):
    a, b, c = ri(r, 2, 9), ri(r, 2, 9), ri(r, 2, 9)
    if p == 0:
        return T(r, "Développe $%d(x + %d)$." % (a, b), M("%dx + %d" % (a, a * b)), [M("%dx + %d" % (a, b)), M("%dx + %d" % (a + b, a * b)), M("x + %d" % (a * b))], "$k(a+b)=ka+kb$.")
    if p == 1:
        return T(r, "Développe $%d(x - %d)$." % (a, b), M("%dx - %d" % (a, a * b)), [M("%dx - %d" % (a, b)), M("%dx + %d" % (a, a * b)), M("%dx - %d" % (a + 1, a * b))], "$k(a-b)=ka-kb$.")
    if p == 2:
        return T(r, "Factorise $%dx + %d$." % (a * b, a * c), M("%d(%dx + %d)" % (a, b, c)), [M("%d(%dx + %d)" % (b, a, c)), M("%dx(%d + %d)" % (a, b, c)), M("%d(x + %d)" % (a, c))], "On met le facteur commun $%d$ en évidence." % a)
    if p == 3:
        return T(r, "Réduis $%dx + %d - %dx + %d$ (avec $%d>%d$)." % (a + b, c, b, a, a + b, b), M("%dx + %d" % (a, c + a)), [M("%dx + %d" % (a + 2 * b, c + a)), M("%dx" % (a + c + a)), M("%dx + %d" % (a, c - a))], "On regroupe les $x$ et les constantes.")
    if p == 4:
        x = ri(r, -5, 5)
        return Nn(r, "Calcule $%dx - %d$ pour $x = %d$." % (a, b, x), a * x - b, "On remplace $x$ par $%s$ : $%d \\times %s - %d$." % (rel_s(x), a, rel_s(x), b))
    if p == 5:
        return N(r, "Calcule astucieusement $%d \\times %d + %d \\times %d$." % (a, 7, a, 3), a * 10, "$%d(7+3) = %d \\times 10$." % (a, a))
    if p == 6:
        return N(r, "Calcule astucieusement $%d \\times 101$." % (a + 10), (a + 10) * 101, "$(a)(100 + 1) = 100a + a$.")
    x = ri(r, 2, 8)
    return N(r, "Calcule $%d(x + %d)$ pour $x = %d$." % (a, b, x), a * (x + b), "$%d \\times %d$." % (a, x + b))


reg(S5, "Calcul littérale", [("Calcul littéral", paliers(cl5), grille(list(range(8)), 8))])


# ---------------------------------------------------------------- Notion d'équation
def eq5(r, p):
    a, b, x = ri(r, 2, 9 * r.fd), ri(r, 1, 15 * r.fd), ri(r, 1, 12)
    if p == 0:
        return N(r, "Résous $x + %d = %d$." % (b, x + b), x, "$x = %d - %d$." % (x + b, b))
    if p == 1:
        return N(r, "Résous $x - %d = %d$." % (b, x), x + b, "$x = %d + %d$." % (x, b))
    if p == 2:
        return N(r, "Résous $%dx = %d$." % (a, a * x), x, "$x = %d \\div %d$." % (a * x, a))
    if p == 3:
        return N(r, "Résous $%dx + %d = %d$." % (a, b, a * x + b), x, "$%dx = %d$ donc $x = %d$." % (a, a * x, x))
    if p == 4:
        return N(r, "Résous $%dx - %d = %d$." % (a, b, a * x - b), x, "$%dx = %d$ donc $x = %d$." % (a, a * x, x))
    if p == 5:
        return YN(r, "$x = %d$ est-il solution de $%dx + %d = %d$ ?" % (x, a, b, a * x + b + r.choice([0, 0, 1])), None, "") if False else \
            (lambda c: YN(r, "$x = %d$ est-il solution de $%dx + %d = %d$ ?" % (x, a, b, c), c == a * x + b, "On remplace $x$ : $%d \\times %d + %d = %d$." % (a, x, b, a * x + b)))(a * x + b + r.choice([0, 0, 1]))
    if p == 6:
        return N(r, "Un nombre multiplié par $%d$ donne $%d$. Quel est ce nombre ?" % (a, a * x), x, "Équation $%dx = %d$." % (a, a * x))
    if p == 7:
        return N(r, "Le double d'un nombre augmenté de $%d$ donne $%d$. Quel est ce nombre ?" % (b, 2 * x + b), x, "$2x + %d = %d$ donc $x = %d$." % (b, 2 * x + b, x))
    if p == 8:
        return N(r, "Résous $\\frac{x}{%d} = %d$." % (a, x), a * x, "$x = %d \\times %d$." % (x, a))
    return N(r, "Résous $%d + x = %d$." % (b, x + b), x, "$x = %d - %d$." % (x + b, b))


reg(S5, "Notion d’équation", [("Résoudre des équations simples", paliers(eq5), grille(list(range(10)), 6))])


# ---------------------------------------------------------------- Symétrie centrale et orthogonale
def sy5(r, p):
    if p % 2 == 0:
        return sy_axes(r, p // 2 % len(SYM_AXES))
    return None


def sy5b(r, p):
    x, o = ri(r, -9 * r.fd, 9 * r.fd), ri(r, -9 * r.fd, 9 * r.fd)
    if p == 0:
        return Nn(r, "Le symétrique de $A(%d\\,;\\,%d)$ par rapport à l'axe des abscisses a pour ordonnée :" % (x, o), -o, "On change le signe de l'ordonnée.")
    if p == 1:
        return Nn(r, "Le symétrique de $A(%d\\,;\\,%d)$ par rapport à l'axe des ordonnées a pour abscisse :" % (x, o), -x, "On change le signe de l'abscisse.")
    if p == 2:
        return Nn(r, "Le symétrique de $A(%d\\,;\\,%d)$ par rapport à l'origine a pour abscisse :" % (x, o), -x, "Symétrie centrale de centre O : $(x,y)\\to(-x,-y)$.")
    if p == 3:
        return Nn(r, "Le symétrique de $A(%d\\,;\\,%d)$ par rapport à l'origine a pour ordonnée :" % (x, o), -o, "$(x,y)\\to(-x,-y)$.")
    if p == 4:
        return Nn(r, "O est le milieu de $[AA']$, $A(%d\\,;\\,0)$ et $O(%d\\,;\\,0)$. Quelle est l'abscisse de $A'$ ?" % (x, o), 2 * o - x, "$x_{A'}=2x_O-x_A$.")
    return N(r, "Dans une symétrie orthogonale d'axe $(d)$, un segment de $%d$ cm a pour image un segment de combien de cm ?" % abs(x or 4), abs(x or 4), "Conservation des longueurs.", "cm")


SY5_STAT = SY_STAT + [
    ("Une symétrie orthogonale est aussi appelée…", "symétrie axiale", ["symétrie centrale", "translation", "rotation"], "Symétrie par rapport à une droite."),
    ("La médiatrice de $[AA']$ est l'axe de la symétrie qui transforme A en $A'$ :", "vrai", ["faux", "seulement si $AA'=0$", "seulement pour un cercle"], "L'axe est la médiatrice de $[AA']$."),
]
reg(S5, "Symétrie centrale et orthogonale", [
    ("Axes de symétrie", sy_axes, list(range(len(SYM_AXES)))),
    ("Symétrie dans un repère", paliers(sy5b), grille(list(range(6)), 5)),
    ("Symétrique d'un point (calcul)", paliers(sy_pt), grille(list(range(6)), 2)),
    ("Connaissances", lambda r, q: T(r, *q), SY5_STAT),
])


# ---------------------------------------------------------------- Médiatrice d'un segment
def me5(r, p):
    a, b = ri(r, 2, 12 * r.fd), ri(r, 2, 12 * r.fd)
    if p == 0:
        return N(r, "M est sur la médiatrice de $[AB]$ et $MA = %d$ cm. Combien mesure $MB$ ?" % a, a, "Tout point de la médiatrice est équidistant de A et B.", "cm")
    if p == 1:
        return N(r, "$MA = MB = %d$ cm et $AB = %d$ cm. Le périmètre du triangle MAB vaut :" % (a, b), 2 * a + b, "$MA + MB + AB$.", "cm")
    if p == 2:
        return N(r, "I est le milieu de $[AB]$ et $AB = %d$ cm. La médiatrice passe par I. Combien mesure $AI$ ?" % (2 * a), a, "$AI = AB \\div 2$.", "cm")
    if p == 3:
        return N(r, "La médiatrice de $[AB]$ coupe $[AB]$ en I. Combien mesure l'angle $\\widehat{AIM}$ (M sur la médiatrice, $M\\ne I$) ?", 90, "La médiatrice est perpendiculaire à $[AB]$.", "°")
    if p == 4:
        return YN(r, "Un point P tel que $PA = %d$ et $PB = %d$ est-il sur la médiatrice de $[AB]$ ?" % (a, b), a == b, "Il faut $PA = PB$.")
    if p == 5:
        return N(r, "O est le centre du cercle circonscrit à ABC : $OA = %d$ cm. Combien mesurent $OB$ et $OC$ (en cm, chacun) ?" % a, a, "O est à égale distance des trois sommets.", "cm")
    return N(r, "Combien de médiatrices a un triangle ?", 3, "Une par côté.")


ME_STAT = [
    ("La médiatrice d'un segment est la droite…", "perpendiculaire au segment en son milieu", ["parallèle au segment", "passant par une extrémité", "qui coupe le segment en deux angles de $45^\\circ$"], "Définition."),
    ("Les trois médiatrices d'un triangle se coupent en…", "un point : le centre du cercle circonscrit", ["trois points", "un point : le centre de gravité", "aucun point"], "Point de concours."),
    ("Un point équidistant de A et B se trouve…", "sur la médiatrice de $[AB]$", ["sur $[AB]$ uniquement", "sur la bissectrice", "n'importe où"], "Caractérisation."),
    ("Pour construire la médiatrice on utilise…", "la règle et le compas", ["seulement le rapporteur", "la calculatrice", "le chronomètre"], "Deux arcs de même rayon."),
    ("Le cercle circonscrit à un triangle passe par…", "ses trois sommets", ["ses trois milieux", "un seul sommet", "le centre de gravité"], "Définition."),
]
reg(S5, "Médiatrice d’un segment", [
    ("Calculs avec la médiatrice", paliers(me5), grille(list(range(7)), 7)),
    ("Connaissances", lambda r, q: T(r, *q), ME_STAT),
])


# ---------------------------------------------------------------- Repérage sur un quadrillage
def rq(r, p):
    x, y = ri(r, -8, 8), ri(r, -8, 8)
    x2, y2 = ri(r, -8, 8), ri(r, -8, 8)
    if p == 0:
        return Nn(r, "Quelle est l'abscisse du point $A(%d\\,;\\,%d)$ ?" % (x, y), x, "Abscisse = première coordonnée.")
    if p == 1:
        return Nn(r, "Quelle est l'ordonnée du point $A(%d\\,;\\,%d)$ ?" % (x, y), y, "Ordonnée = deuxième coordonnée.")
    if p == 2:
        q = 1 if (x > 0 and y > 0) else 2 if (x < 0 and y > 0) else 3 if (x < 0 and y < 0) else 4 if (x > 0 and y < 0) else 0
        if q == 0:
            return Nn(r, "Quelle est l'abscisse de $(%d\\,;\\,%d)$ ?" % (x + 1, y + 1), x + 1, "Première coordonnée.")
        return T(r, "Dans quel quadrant (numérotés 1 à 4 dans le sens trigonométrique) se trouve $A(%d\\,;\\,%d)$ ?" % (x, y), "le %de" % q if q > 1 else "le 1er", ["le %de" % k if k > 1 else "le 1er" for k in range(1, 5) if k != q][:3], "Signes : $(+,+)$ : 1er ; $(-,+)$ : 2e ; $(-,-)$ : 3e ; $(+,-)$ : 4e.")
    if p == 3:
        return N(r, "$A(%d\\,;\\,%d)$ et $B(%d\\,;\\,%d)$ sont sur la même ligne horizontale. Calcule $AB$." % (x, y, x2, y), abs(x - x2) or 1, "$AB = |x_B - x_A|$.") if x != x2 else N(r, "A$(2\\,;\\,3)$ et B$(7\\,;\\,3)$ : calcule $AB$.", 5, "$|7-2|$.")
    if p == 4:
        return N(r, "$A(%d\\,;\\,%d)$ et $B(%d\\,;\\,%d)$ sont sur la même colonne verticale. Calcule $AB$." % (x, y, x, y2), abs(y - y2) or 2, "$AB = |y_B - y_A|$.") if y != y2 else N(r, "A$(2\\,;\\,3)$ et B$(2\\,;\\,9)$ : calcule $AB$.", 6, "$|9-3|$.")
    if p == 5:
        return Nn(r, "ABCD est un rectangle aux côtés parallèles aux axes avec $A(%d\\,;\\,%d)$, $B(%d\\,;\\,%d)$, $D(%d\\,;\\,%d)$. Quelle est l'abscisse de C ?" % (x, y, x2 + 20, y, x, y2 + 20), x2 + 20, "C a l'abscisse de B.")
    if p == 6:
        return Nn(r, "Milieu de $A(%d\\,;\\,0)$ et $B(%d\\,;\\,0)$ : quelle est son abscisse ?" % (x * 2, x2 * 2), x + x2, "$\\frac{x_A+x_B}{2}$.")
    return Nn(r, "Après une translation de $%d$ unités vers la droite, le point $A(%d\\,;\\,%d)$ a pour abscisse :" % (abs(x2) + 1, x, y), x + abs(x2) + 1, "On ajoute le déplacement horizontal.")


reg(S5, "Repérage sur un quadrillage", [("Coordonnées et quadrillage", paliers(rq), grille(list(range(8)), 7))])


# ---------------------------------------------------------------- Proportionnalité, pourcentage (reprises avec fd 5ème)
reg(S5, "Proportionnalité", [
    ("Problèmes", paliers(pr_prix), grille(list(range(6)), 5)),
    ("Tableaux", paliers(pr_tab), grille(list(range(5)), 6)),
])
reg(S5, "Pourcentage et échelle", [
    ("Pourcentages", paliers(po_pct), grille(list(range(6)), 5)),
    ("Échelles", paliers(po_ech), grille(list(range(6)), 5)),
])


# ---------------------------------------------------------------- Polygone
def pg(r, p):
    n = ri(r, 3, 12)
    a, b, c = ri(r, 2, 15 * r.fd), ri(r, 2, 15 * r.fd), ri(r, 2, 12 * r.fd)
    if p == 0:
        return N(r, "Quelle est la somme des angles d'un polygone convexe à $%d$ côtés ?" % n, (n - 2) * 180, "$(n-2)\\times180^\\circ$.", "°")
    if p == 1:
        return N(r, "Combien de diagonales possède un polygone à $%d$ côtés ?" % n, n * (n - 3) // 2, "$\\frac{n(n-3)}{2}$.")
    if p == 2:
        return N(r, "Quelle est l'aire d'un rectangle de $%d$ cm sur $%d$ cm ?" % (a, b), a * b, "$L\\times l$.", "cm²")
    if p == 3:
        return N(r, "Quelle est l'aire d'un triangle de base $%d$ cm et de hauteur $%d$ cm ?" % (2 * a, b), a * b, "$\\frac{b\\times h}{2}$.", "cm²")
    if p == 4:
        return N(r, "Quelle est l'aire d'un parallélogramme de base $%d$ cm et de hauteur $%d$ cm ?" % (a, b), a * b, "$b\\times h$.", "cm²")
    if p == 5:
        return N(r, "Quelle est l'aire d'un losange de diagonales $%d$ cm et $%d$ cm ?" % (2 * a, b * 2), 2 * a * b, "$\\frac{D\\times d}{2}$.", "cm²")
    if p == 6:
        return N(r, "Quelle est l'aire d'un trapèze de bases $%d$ cm et $%d$ cm et de hauteur $%d$ cm ? (bases choisies avec somme paire)" % (2 * a, 2 * b, c), (a + b) * c, "$\\frac{(B+b)\\times h}{2}$.", "cm²")
    if p == 7:
        return N(r, "Quelle est l'aire d'un carré de côté $%d$ cm ?" % a, a * a, "$c^2$.", "cm²")
    if p == 8:
        return N(r, "Quel est le périmètre d'un polygone régulier de $%d$ côtés de $%d$ cm chacun ?" % (n, a), n * a, "$n\\times c$.", "cm")
    if p == 9:
        return N(r, "Quel est l'angle au centre d'un polygone régulier à $%d$ côtés ?" % n, round(360 / n, 2), "$360\\div n$.", "°")
    return N(r, "Quel est l'angle intérieur d'un polygone régulier à $%d$ côtés ?" % n, round((n - 2) * 180 / n, 2), "$\\frac{(n-2)\\times180}{n}$.", "°")


reg(S5, "Polygone", [("Polygones : angles, aires, périmètres", paliers(pg), grille(list(range(11)), 5))])


# ---------------------------------------------------------------- Prisme droit
def pd(r, p):
    n = ri(r, 3, 8)
    a, b, h = ri(r, 2, 9 * r.fd), ri(r, 2, 9 * r.fd), ri(r, 2, 12 * r.fd)
    if p == 0:
        return N(r, "Un prisme droit a pour base un polygone à $%d$ côtés. Combien a-t-il de faces ?" % n, n + 2, "$n$ faces latérales et $2$ bases.")
    if p == 1:
        return N(r, "Un prisme droit a pour base un polygone à $%d$ côtés. Combien a-t-il de sommets ?" % n, 2 * n, "$2n$.")
    if p == 2:
        return N(r, "Un prisme droit a pour base un polygone à $%d$ côtés. Combien a-t-il d'arêtes ?" % n, 3 * n, "$3n$.")
    if p == 3:
        return N(r, "Un prisme droit a une base d'aire $%d$ cm² et une hauteur de $%d$ cm. Quel est son volume ?" % (a * b, h), a * b * h, "$V = \\text{Aire de base} \\times h$.", "cm³")
    if p == 4:
        return N(r, "La base d'un prisme droit est un triangle rectangle de côtés de l'angle droit $%d$ cm et $%d$ cm. La hauteur du prisme est $%d$ cm (volume en cm³, bases choisies paires)." % (2 * a, 2 * b, h), 2 * a * b * h // 2 * 1 if False else (2 * a * 2 * b // 2) * h, "Aire de base $=\\frac{%d\\times%d}{2}$ puis $\\times h$." % (2 * a, 2 * b), "cm³")
    if p == 5:
        return N(r, "La base d'un prisme droit est un rectangle de $%d$ cm sur $%d$ cm, de hauteur $%d$ cm. Quelle est son aire latérale ?" % (a, b, h), 2 * (a + b) * h, "$A_{lat} = \\text{périmètre de base}\\times h$.", "cm²")
    if p == 6:
        return N(r, "Quel est le volume d'un cube d'arête $%d$ cm ?" % a, a ** 3, "$a^3$.", "cm³")
    return N(r, "Un prisme de base d'aire $%d$ cm² a un volume de $%d$ cm³. Quelle est sa hauteur ?" % (a * b, a * b * h), h, "$h = V \\div B$.", "cm")


reg(S5, "Prisme droit", [("Prisme droit", paliers(pd), grille(list(range(8)), 7))])


# ---------------------------------------------------------------- Pyramide
def py(r, p):
    n = ri(r, 3, 9)
    a, b, h = ri(r, 2, 9 * r.fd), ri(r, 2, 9 * r.fd), ri(r, 1, 6 * r.fd) * 3
    if p == 0:
        return N(r, "Une pyramide a pour base un polygone à $%d$ côtés. Combien a-t-elle de faces ?" % n, n + 1, "$n$ faces triangulaires $+\\ 1$ base.")
    if p == 1:
        return N(r, "Une pyramide a pour base un polygone à $%d$ côtés. Combien a-t-elle de sommets ?" % n, n + 1, "$n$ sommets de base $+\\ 1$ sommet principal.")
    if p == 2:
        return N(r, "Une pyramide a pour base un polygone à $%d$ côtés. Combien a-t-elle d'arêtes ?" % n, 2 * n, "$n$ arêtes de base $+\\ n$ arêtes latérales.")
    if p == 3:
        return N(r, "Une pyramide de base d'aire $%d$ cm² et de hauteur $%d$ cm. Quel est son volume ?" % (a * b, h), a * b * h // 3, "$V=\\frac{B\\times h}{3}$.", "cm³")
    if p == 4:
        return N(r, "Une pyramide à base carrée de côté $%d$ cm a pour hauteur $%d$ cm. Quel est son volume ? (côté choisi multiple de 3 ou hauteur multiple de 3)" % (a, h), a * a * h // 3, "$V=\\frac{c^2\\times h}{3}$.", "cm³")
    if p == 5:
        return N(r, "Combien de faces triangulaires a une pyramide à base rectangulaire ?", 4, "Une face par côté de la base.")
    return N(r, "Le volume d'une pyramide est $%d$ cm³ et sa base a pour aire $%d$ cm². Quelle est sa hauteur ?" % (a * b * h // 3 * 1, a * b) if (a * b * h) % 3 == 0 else "Une pyramide de base d'aire $%d$ cm² a un volume de $%d$ cm³. Quelle est sa hauteur ?" % (a * b, a * b * h // 3), (h if (a * b * h) % 3 == 0 else (a * b * h // 3) * 3 // (a * b)), "$h = \\frac{3V}{B}$.", "cm")


reg(S5, "Pyramide", [("Pyramide", paliers(py), grille(list(range(7)), 8))])
