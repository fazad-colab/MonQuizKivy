# -*- coding: utf-8 -*-
"""3ème : 16 chapitres."""
from bv_core import *
from bv_core import REG
from bv_c6 import reg, C3, C4, C5
from bv_c6c import Nn, rel_s, po_pct, po_ech
from bv_c4a import TRIPLES, tr4, sy4, ce4
from bv_c4b import ov, rp4, pc, sb, st, eqi
from bv_c5 import sy5b

S3 = [C3]
PI = 3.14


def deleg(r, cle):
    """Délègue à une variante au hasard d'un autre chapitre (révision / sujets types)."""
    L = REG[cle]
    vid, titre, fn, p = L[r.randrange(len(L))]
    return fn(r, p)


# ---------------------------------------------------------------- Racine carrée et valeur absolue
def rc(r, p):
    k, n = ri(r, 2, 15 * r.fd), ri(r, 2, 9)
    sq = [1, 4, 9, 16, 25, 36, 49, 64, 81, 100, 121, 144, 169, 196, 225]
    if p == 0:
        return N(r, "Calcule $\\sqrt{%d}$." % (k * k), k, "$%d^2=%d$." % (k, k * k))
    if p == 1:
        return T(r, "Écris $\\sqrt{%d}$ sous la forme $a\\sqrt{b}$ ($b$ le plus petit possible)." % (n * n * 2), M("%d\\sqrt{2}" % n), [M("%d\\sqrt{2}" % (n * 2)), M("%d\\sqrt{2}" % (n * n)), M("2\\sqrt{%d}" % n)], "$\\sqrt{%d}=\\sqrt{%d\\times2}=%d\\sqrt2$." % (n * n * 2, n * n, n))
    if p == 2:
        return T(r, "Écris $\\sqrt{%d}$ sous la forme $a\\sqrt{3}$." % (n * n * 3), M("%d\\sqrt{3}" % n), [M("%d\\sqrt{3}" % (n * 3)), M("3\\sqrt{%d}" % n), M("%d\\sqrt{3}" % (n * n))], "$\\sqrt{%d\\times3}=%d\\sqrt3$." % (n * n * 3, n))
    if p == 3:
        return N(r, "Calcule $\\sqrt{%d}\\times\\sqrt{%d}$." % (n, n * 4), 2 * n, "$\\sqrt{%d\\times%d}=\\sqrt{%d}=%d$." % (n, n * 4, 4 * n * n, 2 * n))
    if p == 4:
        return N(r, "Calcule $\\dfrac{\\sqrt{%d}}{\\sqrt{%d}}$." % (n * n * 9, n * n), 3, "$\\sqrt{\\frac{%d}{%d}}=\\sqrt9=3$." % (n * n * 9, n * n))
    if p == 5:
        return N(r, "Calcule $(\\sqrt{%d})^{2}$." % (k + 1), k + 1, "$(\\sqrt a)^2=a$.")
    if p == 6:
        a, b = r.choice([(9, 16), (16, 9), (36, 64), (25, 144), (9, 16), (64, 36)])
        return YN(r, "A-t-on $\\sqrt{%d}+\\sqrt{%d}=\\sqrt{%d}$ ?" % (a, b, a + b), False, "$%d+%d=%d$ mais $\\sqrt{%d}=%d$ : en général $\\sqrt{a}+\\sqrt{b}\\ne\\sqrt{a+b}$." % (int(a ** .5), int(b ** .5), int(a ** .5) + int(b ** .5), a + b, round((a + b) ** .5, 3)))
    if p == 7:
        m = ri(r, 2, 14 * r.fd)
        low = int(math.isqrt(m))
        if low * low == m:
            m += 1
        return T(r, "Entre quels entiers consécutifs se trouve $\\sqrt{%d}$ ?" % m, "%d et %d" % (math.isqrt(m), math.isqrt(m) + 1), ["%d et %d" % (math.isqrt(m) + 1, math.isqrt(m) + 2), "%d et %d" % (math.isqrt(m) - 1, math.isqrt(m)), "%d et %d" % (m // 2, m // 2 + 1)], "$%d^2<%d<%d^2$." % (math.isqrt(m), m, math.isqrt(m) + 1))
    if p == 8:
        x = ri(r, -20, 20) or 5
        return N(r, "Calcule $|%d|$." % x, abs(x), "Valeur absolue = distance à $0$.")
    if p == 9:
        a, b = ri(r, -15, 15), ri(r, -15, 15)
        return N(r, "Calcule $|%d - %s|$." % (a, rel_s(b)), abs(a - b), "$|%d|=%d$." % (a - b, abs(a - b)))
    if p == 10:
        c = ri(r, 1, 12)
        return N(r, "Combien de solutions a l'équation $|x| = %d$ ?" % c, 2, "$x=%d$ ou $x=-%d$." % (c, c))
    if p == 11:
        c = ri(r, 1, 12)
        return N(r, "Quelle est la plus grande solution de $|x - %d| = %d$ ?" % (n, c), n + c, "$x-%d=%d$ ou $x-%d=-%d$." % (n, c, n, c))
    if p == 12:
        return T(r, "Rends le dénominateur rationnel : $\\dfrac{1}{\\sqrt{%d}}$." % (k + 1 if premier(k + 1) or True else 3), M("\\dfrac{\\sqrt{%d}}{%d}" % (k + 1, k + 1)), [M("\\dfrac{%d}{\\sqrt{%d}}" % (k + 1, k + 1)), M("\\sqrt{%d}" % (k + 1)), M("\\dfrac{1}{%d}" % (k + 1))], "On multiplie haut et bas par $\\sqrt{%d}$." % (k + 1))
    if p == 13:
        s = r.choice(sq)
        return YN(r, "Le nombre $\\sqrt{%d}$ est-il un entier ?" % (s + r.choice([0, 0, 1])), None, "") if False else \
            (lambda v: YN(r, "Le nombre $\\sqrt{%d}$ est-il un entier ?" % v, v in sq, "Un carré parfait a une racine entière."))(s + r.choice([0, 0, 1]))
    return N(r, "Donne l'arrondi au dixième de $\\sqrt{%d}$." % (k + 3), round((k + 3) ** .5, 1), "À la calculatrice : $%s$." % fmt(round((k + 3) ** .5, 3)))


def va(r, p):
    return rc(r, 8 + p % 4)


reg(S3, "Racine carrée et Valeur absolue", [("Racines carrées et valeur absolue", paliers(rc), grille(list(range(15)), 4))])


# ---------------------------------------------------------------- Triangle rectangle (Pythagore et trigonométrie)
def trr(r, p):
    a, b, c = r.choice(TRIPLES)
    k = ri(r, 1, 3)
    a, b, c = a * k, b * k, c * k
    A, B, C = "A", "B", "C"
    if p == 0:
        return N(r, "ABC est rectangle en A, $AB=%d$ cm, $AC=%d$ cm. Calcule $BC$." % (a, b), c, "Pythagore.", "cm")
    if p == 1:
        return N(r, "ABC est rectangle en A, $BC=%d$ cm, $AC=%d$ cm. Calcule $AB$." % (c, b), a, "$AB^2=BC^2-AC^2$.", "cm")
    if p == 2:
        return N(r, "Dans ABC rectangle en A avec $AB=%d$, $AC=%d$, $BC=%d$ : calcule $\\sin\\widehat{B}$ (fraction)." % (a, b, c), Fraction(b, c), "$\\sin=\\frac{\\text{opposé}}{\\text{hypoténuse}}=\\frac{AC}{BC}$.")
    if p == 3:
        return N(r, "Dans ABC rectangle en A avec $AB=%d$, $AC=%d$, $BC=%d$ : calcule $\\cos\\widehat{B}$ (fraction)." % (a, b, c), Fraction(a, c), "$\\cos=\\frac{\\text{adjacent}}{\\text{hypoténuse}}=\\frac{AB}{BC}$.")
    if p == 4:
        return N(r, "Dans ABC rectangle en A avec $AB=%d$, $AC=%d$ : calcule $\\tan\\widehat{B}$ (fraction)." % (a, b), Fraction(b, a), "$\\tan=\\frac{\\text{opposé}}{\\text{adjacent}}=\\frac{AC}{AB}$.")
    if p == 5:
        h = 2 * ri(r, 2, 9 * r.fd)
        return N(r, "ABC est rectangle en A, $\\widehat B=30^\\circ$ et $BC=%d$ cm. Calcule $AC$." % h, h // 2, "$\\sin30^\\circ=\\frac12$ donc $AC=BC\\times\\frac12$.", "cm")
    if p == 6:
        h = 2 * ri(r, 2, 9 * r.fd)
        return N(r, "ABC est rectangle en A, $\\widehat B=60^\\circ$ et $BC=%d$ cm. Calcule $AB$." % h, h // 2, "$\\cos60^\\circ=\\frac12$ donc $AB=BC\\times\\frac12$.", "cm")
    if p == 7:
        return N(r, "ABC est rectangle en A, $\\widehat B=45^\\circ$ et $AB=%d$ cm. Calcule $AC$." % a, a, "$\\tan45^\\circ=1$ donc $AC=AB$.", "cm")
    if p == 8:
        return YN(r, "Un triangle de côtés $%d$, $%d$ et $%d$ est-il rectangle ?" % (a, b, c + 1), False, "$%d^2+%d^2=%d\\ne%d$ : la réciproque de Pythagore ne s'applique pas." % (a, b, a * a + b * b, (c + 1) ** 2))
    if p == 9:
        return N(r, "Calcule $\\cos^{2}\\alpha+\\sin^{2}\\alpha$.", 1, "Relation fondamentale.")
    if p == 10:
        return T(r, "Dans un triangle rectangle, $\\tan\\alpha$ est égal à…", "$\\frac{\\sin\\alpha}{\\cos\\alpha}$", ["$\\frac{\\cos\\alpha}{\\sin\\alpha}$", "$\\sin\\alpha\\times\\cos\\alpha$", "$\\sin\\alpha+\\cos\\alpha$"], "$\\tan=\\frac{\\sin}{\\cos}$.")
    if p == 11:
        al = r.choice([30, 45, 60])
        v = {30: ("\\frac12", ["\\frac{\\sqrt3}{2}", "\\frac{\\sqrt2}{2}", "1"]), 45: ("\\frac{\\sqrt2}{2}", ["\\frac12", "\\frac{\\sqrt3}{2}", "1"]), 60: ("\\frac{\\sqrt3}{2}", ["\\frac12", "\\frac{\\sqrt2}{2}", "1"])}[al]
        return T(r, "Quelle est la valeur exacte de $\\sin%d^\\circ$ ?" % al, M(v[0]), [M(x) for x in v[1]], "Valeur remarquable.")
    return N(r, "Dans un triangle rectangle isocèle de côtés de l'angle droit $%d$ cm, quelle est l'hypoténuse ? (réponse : carré de l'hypoténuse)" % a, 2 * a * a, "$h^2=a^2+a^2=2a^2$.", "cm²")


reg(S3, "Triangle rectangle", [("Pythagore et trigonométrie", paliers(trr), grille(list(range(13)), 5))])


# ---------------------------------------------------------------- Monôme et polynôme
def mp(r, p):
    a, b, c, d = ri(r, 1, 9), ri(r, 1, 9), ri(r, 1, 9), ri(r, 1, 9)
    if p == 0:
        return T(r, "Développe $(x+%d)^{2}$." % a, M("x^{2}+%dx+%d" % (2 * a, a * a)), [M("x^{2}+%d" % (a * a)), M("x^{2}+%dx+%d" % (a, a * a)), M("x^{2}+%dx+%d" % (2 * a, 2 * a))], "$(a+b)^2=a^2+2ab+b^2$.")
    if p == 1:
        return T(r, "Développe $(x-%d)^{2}$." % a, M("x^{2}-%dx+%d" % (2 * a, a * a)), [M("x^{2}-%d" % (a * a)), M("x^{2}+%dx+%d" % (2 * a, a * a)), M("x^{2}-%dx-%d" % (2 * a, a * a))], "$(a-b)^2=a^2-2ab+b^2$.")
    if p == 2:
        return T(r, "Développe $(x+%d)(x-%d)$." % (a, a), M("x^{2}-%d" % (a * a)), [M("x^{2}+%d" % (a * a)), M("x^{2}-%dx" % (2 * a)), M("x^{2}-%d" % (2 * a))], "$(a+b)(a-b)=a^2-b^2$.")
    if p == 3:
        return T(r, "Factorise $x^{2}-%d$." % (a * a), M("(x-%d)(x+%d)" % (a, a)), [M("(x-%d)^{2}" % a), M("(x+%d)^{2}" % a), M("x(x-%d)" % (a * a))], "$a^2-b^2=(a-b)(a+b)$.")
    if p == 4:
        return T(r, "Factorise $x^{2}+%dx+%d$." % (2 * a, a * a), M("(x+%d)^{2}" % a), [M("(x+%d)(x-%d)" % (a, a)), M("(x-%d)^{2}" % a), M("x(x+%d)" % (2 * a))], "$a^2+2ab+b^2=(a+b)^2$.")
    if p == 5:
        return T(r, "Quel est le degré du polynôme $%dx^{3}+%dx-%d$ ?" % (a, b, c), "3", ["1", "2", "%d" % (a + 3)], "Plus grand exposant de $x$.")
    if p == 6:
        return T(r, "Réduis $(%dx^{2}+%dx)+(%dx^{2}-%dx)$ (avec $%d>%d$)." % (a + 1, b + 1, c, b, a + 1, 0), M("%dx^{2}+x" % (a + 1 + c)), [M("%dx^{2}+%dx" % (a + 1 + c, 2 * b + 1)), M("%dx^{4}+x" % (a + 1 + c)), M("%dx^{2}" % (a + c + 1))], "On regroupe les termes de même degré.")
    if p == 7:
        return T(r, "Calcule $(%dx)\\times(%dx^{2})$." % (a, b), M("%dx^{3}" % (a * b)), [M("%dx^{2}" % (a * b)), M("%dx^{3}" % (a + b)), M("%dx^{3}" % (a * b + 1))], "On multiplie les coefficients et on additionne les exposants.")
    if p == 8:
        x = ri(r, -4, 4)
        return Nn(r, "Calcule $x^{2}+%dx+%d$ pour $x=%d$." % (2 * a, a * a, x), (x + a) ** 2, "C'est $(x+%d)^2=(%d)^2$." % (a, x + a))
    if p == 9:
        return Nn(r, "Calcule $%d^2-%d^2$ avec une identité remarquable." % (a + b + 20, b + 20), (a + b + 20) ** 2 - (b + 20) ** 2, "$(A-B)(A+B)=%d\\times%d$." % (a, a + 2 * b + 40))
    if p == 10:
        return N(r, "Calcule astucieusement $%d^{2}$ avec $(%d+1)^2$ (donne le résultat)." % (a * 10 + 1, a * 10), (a * 10 + 1) ** 2, "$(10a+1)^2=100a^2+20a+1$.")
    if p == 11:
        return Nn(r, "Quelle est la plus grande solution de $(x-%d)(x+%d)=0$ ?" % (a, b), a, "Produit nul : $x=%d$ ou $x=-%d$." % (a, b))
    if p == 12:
        return T(r, "Factorise $%dx^{2}+%dx$." % (a * b, a * c), M("%dx(%dx+%d)" % (a, b, c)), [M("%dx(%dx+%d)" % (b, a, c)), M("x(%dx+%d)" % (a * b, a * c)), M("%d(x^{2}+%dx)" % (a, c))], "Facteur commun $%dx$." % a)
    return N(r, "Combien de termes a le polynôme $%dx^{3}-%dx^{2}+%dx-%d$ ?" % (a, b, c, d), 4, "Quatre termes.")


reg(S3, "Monôme et polynôme", [("Monômes, polynômes, identités remarquables", paliers(mp), grille(list(range(14)), 4))])


# ---------------------------------------------------------------- Thalès
def th(r, p):
    k = r.choice([Fraction(1, 2), Fraction(2, 3), Fraction(3, 4), Fraction(2, 5), Fraction(3, 5), Fraction(1, 3)])
    AB = k.denominator * ri(r, 2, 6 * r.fd)
    AM = k * AB
    AC = k.denominator * ri(r, 2, 6 * r.fd)
    AN = k * AC
    BC = ri(r, 4, 12 * r.fd) * k.denominator
    MN = k * BC
    if p == 0:
        return N(r, "$(MN)\\parallel(BC)$, M sur $[AB]$ et N sur $[AC]$. $AM=%s$, $AB=%d$, $AC=%d$. Calcule $AN$." % (fmt(AM), AB, AC), AN, "Thalès : $\\frac{AM}{AB}=\\frac{AN}{AC}$.", "cm")
    if p == 1:
        return N(r, "$(MN)\\parallel(BC)$. $AM=%s$, $AB=%d$, $BC=%d$. Calcule $MN$." % (fmt(AM), AB, BC), MN, "$\\frac{AM}{AB}=\\frac{MN}{BC}$.", "cm")
    if p == 2:
        return N(r, "$(MN)\\parallel(BC)$. $AM=%s$, $AN=%s$, $AC=%d$. Calcule $AB$." % (fmt(AM), fmt(AN), AC), AB, "$AB=\\frac{AM\\times AC}{AN}$.", "cm")
    if p == 3:
        return YN(r, "$AM=%s$, $AB=%d$, $AN=%s$, $AC=%d$ (M, N sur $[AB]$ et $[AC]$). Les droites $(MN)$ et $(BC)$ sont-elles parallèles ?" % (fmt(AM), AB, fmt(AN), AC), True, "$\\frac{AM}{AB}=\\frac{AN}{AC}=%s$ : réciproque de Thalès." % fmt(k))
    if p == 4:
        return YN(r, "$AM=%s$, $AB=%d$, $AN=%s$, $AC=%d$. Les droites $(MN)$ et $(BC)$ sont-elles parallèles ?" % (fmt(AM), AB, fmt(AN + 1), AC), AN + 1 == AN, "Les rapports $\\frac{AM}{AB}$ et $\\frac{AN}{AC}$ sont différents.")
    if p == 5:
        return N(r, "Deux triangles semblables ont un rapport de similitude $%s$. Un côté du petit mesure $%d$ cm. Combien mesure le côté correspondant du grand (rapport grand/petit $=\\frac{%d}{%d}$) ?" % (fmt(1 / k), k.numerator * 3, k.denominator, k.numerator), k.denominator * 3, "On multiplie par $\\frac{%d}{%d}$." % (k.denominator, k.numerator), "cm")
    if p == 6:
        return N(r, "Dans une réduction de rapport $%s$, une longueur de $%d$ cm devient :" % (fmt(k), k.denominator * 4), k.numerator * 4, "On multiplie par $%s$." % fmt(k), "cm")
    if p == 7:
        return N(r, "Dans un agrandissement de rapport $%d$, l'aire est multipliée par :" % (k.denominator), k.denominator ** 2, "Aire $\\times k^2$.")
    if p == 8:
        return N(r, "Dans un agrandissement de rapport $%d$, le volume est multiplié par :" % (k.denominator), k.denominator ** 3, "Volume $\\times k^3$.")
    if p == 9:
        return N(r, "Les droites $(AB)$ et $(CD)$ se coupent en O avec $(AC)\\parallel(BD)$ (configuration papillon). $OA=%d$, $OB=%d$, $OC=%d$. Calcule $OD$ (rapport entier)." % (3, 6, ri(r, 2, 9)), 2 * 0 + 0, "") if False else \
            (lambda c: N(r, "Configuration papillon : $(AC)\\parallel(BD)$, O = $(AB)\\cap(CD)$. $OA=3$, $OB=6$, $OC=%d$. Calcule $OD$." % c, 2 * c, "$\\frac{OA}{OB}=\\frac{OC}{OD}$ donc $OD=\\frac{OB\\times OC}{OA}$.", "cm"))(ri(r, 2, 9))
    return N(r, "Un arbre projette une ombre de $%d$ m quand un bâton de $1$ m projette $%s$ m. Quelle est la hauteur de l'arbre ? (arrondi si besoin)" % (k.denominator * 6, fmt(k)), k.denominator * 6 / k, "Thalès : $\\frac{h}{%d}=\\frac{1}{%s}$." % (k.denominator * 6, fmt(k)), "m")


reg(S3, "Thales", [("Théorème de Thalès", paliers(th), grille(list(range(11)), 5))])


# ---------------------------------------------------------------- Équation et inéquation (3ème)
def ei(r, p):
    a, b, c, x = ri(r, 2, 9), ri(r, 1, 15), ri(r, 2, 9), ri(r, -9, 9)
    if p == 0:
        return Nn(r, "Résous $\\dfrac{x}{%d}+%d=%d$." % (a, b, x // a * 0 + (x + 0) // 1 * 0 + ri(r, 1, 9) + b) if False else "Résous $\\dfrac{x}{%d}+%d=%d$." % (a, b, 5 + b), 5 * a, "$\\frac{x}{%d}=5$ donc $x=%d$." % (a, 5 * a))
    if p == 1:
        return Nn(r, "Résous $%d(x-%d)=%d$." % (a, c, a * (x - c)), x, "On divise par $%d$ : $x-%d=%d$." % (a, c, x - c))
    if p == 2:
        return Nn(r, "Résous $(x-%d)(x+%d)=0$ : quelle est la plus petite solution ?" % (c, a), -a, "$x=%d$ ou $x=-%d$." % (c, a))
    if p == 3:
        return Nn(r, "Résous $%dx+%d=%dx-%d$ (avec $%d>%d$)." % (a + c, b, c, a * x + b + 0, a + c, c) if False else "Résous $%dx+%d=%dx+%d$." % (a + c, b, c, b + a * x), x, "$%dx=%d$." % (a, a * x))
    if p == 4:
        borne = Fraction(b + a, a)
        return T(r, "Résous $%dx-%d\\ge%d$." % (a, a, b), M("x \\ge %s" % fmt(borne)), [M("x \\le %s" % fmt(borne)), M("x \\ge %s" % fmt(-borne)), M("x > %s" % fmt(borne))], "$%dx\\ge%d$ puis on divise par $%d>0$." % (a, a + b, a))
    if p == 5:
        return T(r, "Résous $-%dx<%d$." % (a, a * c), M("x > -%d" % c), [M("x < -%d" % c), M("x > %d" % c), M("x < %d" % c)], "On divise par $-%d<0$ : on change le sens." % a)
    if p == 6:
        return N(r, "Un nombre augmenté de $%d$ est égal au triple de ce nombre. Quel est ce nombre ?" % (2 * a), a, "$n+%d=3n$ donc $n=%d$." % (2 * a, a))
    if p == 7:
        return N(r, "La somme de trois entiers consécutifs est $%d$. Quel est le plus petit ?" % (3 * a + 3), a, "$(n)+(n+1)+(n+2)=3n+3$.")
    if p == 8:
        return N(r, "Combien d'entiers naturels vérifient $x \\le %d$ ?" % (a + 2), a + 3, "De $0$ à $%d$ : $%d$ entiers." % (a + 2, a + 3))
    if p == 9:
        return Nn(r, "Résous $\\dfrac{%d x}{%d}=%d$." % (a, c, a), c, "$x=\\frac{%d\\times%d}{%d}$." % (a, c, a))
    return N(r, "Une location coûte $%d$ F de base plus $%d$ F par jour. Pour $%d$ F au total, combien de jours ?" % (a * 1000, c * 100, a * 1000 + c * 100 * x if x > 0 else a * 1000 + c * 100 * 3), x if x > 0 else 3, "Équation $%d+%dn=\\text{total}$." % (a * 1000, c * 100), "jours")


reg(S3, "Equation et Inéquation", [("Équations et inéquations", paliers(ei), grille(list(range(11)), 5))])


# ---------------------------------------------------------------- Vecteur et Homothétie
def vh(r, p):
    k = r.choice([2, 3, 4, -2, -3, Fraction(1, 2), Fraction(1, 3), Fraction(3, 2)])
    x, y = ri(r, -6, 6), ri(r, -6, 6)
    cx, cy = ri(r, -4, 4), ri(r, -4, 4)
    L = ri(r, 2, 12 * r.fd)
    if p == 0:
        return Nn(r, "L'homothétie de centre O (origine) et de rapport $%s$ transforme $A(%d\\,;\\,%d)$ en $A'$. Donne l'abscisse de $A'$." % (fmt(k), x, y), k * x, "$x'=k\\,x$.")
    if p == 1:
        return Nn(r, "L'homothétie de centre O et de rapport $%s$ transforme $A(%d\\,;\\,%d)$ en $A'$. Donne l'ordonnée de $A'$." % (fmt(k), x, y), k * y, "$y'=k\\,y$.")
    if p == 2:
        return N(r, "Une homothétie de rapport $%s$ transforme un segment de $%d$ cm en un segment de combien de cm ?" % (fmt(k), L), abs(k) * L, "Les longueurs sont multipliées par $|k|$.", "cm")
    if p == 3:
        return N(r, "Une homothétie de rapport $%s$ transforme une surface de $%d$ cm² en une surface de combien de cm² ?" % (fmt(k), L), k * k * L, "Les aires sont multipliées par $k^2$.", "cm²")
    if p == 4:
        return N(r, "Une homothétie de rapport $%s$ transforme un volume de $%d$ cm³ en un volume de combien de cm³ ?" % (fmt(abs(k)), L), abs(k) ** 3 * L, "Les volumes sont multipliés par $|k|^3$.", "cm³")
    if p == 5:
        return Nn(r, "Homothétie de centre $C(%d\\,;\\,%d)$ et de rapport $%d$ (entier). Image de $A(%d\\,;\\,%d)$ : abscisse ?" % (cx, cy, 2, x, y), cx + 2 * (x - cx), "$x'=x_C+k(x_A-x_C)$.")
    if p == 6:
        return Nn(r, "Homothétie de centre $C(%d\\,;\\,%d)$ et de rapport $%d$. Image de $A(%d\\,;\\,%d)$ : ordonnée ?" % (cx, cy, 3, x, y), cy + 3 * (y - cy), "$y'=y_C+k(y_A-y_C)$.")
    if p == 7:
        return YN(r, "Les vecteurs $\\vec u(%d\\,;\\,%d)$ et $\\vec v(%d\\,;\\,%d)$ sont-ils colinéaires ?" % (2, 3, 4, 6 + r.choice([0, 0, 1])), None, "") if False else \
            (lambda e: YN(r, "Les vecteurs $\\vec u(2\\,;\\,3)$ et $\\vec v(4\\,;\\,%d)$ sont-ils colinéaires ?" % (6 + e), e == 0, "Colinéaires si $2\\times%d-3\\times4=0$ : ici $%d$." % (6 + e, 2 * (6 + e) - 12)))(r.choice([0, 0, 1, -1]))
    if p == 8:
        return Nn(r, "$\\vec{AB}=k\\,\\vec{AC}$ avec $AC=%d$ cm et $k=%d$. Calcule $AB$." % (L, 2), 2 * L, "$AB=|k|\\,AC$.")
    if p == 9:
        return T(r, "Dans une homothétie de rapport négatif, l'image d'une figure est…", "retournée (de l'autre côté du centre)", ["identique", "dans le même sens que l'original", "de même aire que l'original"], "Un rapport négatif inverse le sens.")
    if p == 10:
        return N(r, "L'image du centre d'une homothétie est…", 0, "Le centre est invariant.") if False else \
            T(r, "Par une homothétie, l'image du centre est…", "le centre lui-même", ["un point à l'infini", "le symétrique du centre", "l'origine du repère"], "Le centre est le seul point invariant.")
    return N(r, "Une photo de $%d$ cm de large est agrandie avec un rapport $%d$. Quelle est la nouvelle largeur ?" % (L, 3), 3 * L, "$\\times3$.", "cm")


reg(S3, "Vecteur et Homothétie", [
    ("Homothétie", paliers(vh), grille(list(range(12)), 4)),
    ("Calcul vectoriel (rappels 4ème)", paliers(ov), grille(list(range(11)), 2)),
])


# ---------------------------------------------------------------- Repère
reg(S3, "Repère", [
    ("Distance, milieu, coordonnées", paliers(rp4), grille(list(range(9)), 5)),
    ("Vecteurs dans un repère", paliers(ov), grille(list(range(11)), 3)),
])


# ---------------------------------------------------------------- Équation d'une droite
def ed(r, p):
    m, q = ri(r, -5, 5) or 2, ri(r, -9, 9)
    x1, x2 = ri(r, -5, 0), ri(r, 1, 6)
    y1, y2 = m * x1 + q, m * x2 + q
    if p == 0:
        return Nn(r, "Quel est le coefficient directeur de la droite $y=%dx%s$ ?" % (m, (" + %d" % q) if q >= 0 else (" - %d" % -q)), m, "Dans $y=mx+p$, c'est $m$.")
    if p == 1:
        return Nn(r, "Quelle est l'ordonnée à l'origine de $y=%dx%s$ ?" % (m, (" + %d" % q) if q >= 0 else (" - %d" % -q)), q, "Dans $y=mx+p$, c'est $p$.")
    if p == 2:
        return Nn(r, "Droite passant par $A(%d\\,;\\,%d)$ et $B(%d\\,;\\,%d)$ : coefficient directeur ?" % (x1, y1, x2, y2), m, "$m=\\frac{y_B-y_A}{x_B-x_A}=\\frac{%d}{%d}$." % (y2 - y1, x2 - x1))
    if p == 3:
        return Nn(r, "Droite passant par $A(%d\\,;\\,%d)$ et $B(%d\\,;\\,%d)$ : ordonnée à l'origine ?" % (x1, y1, x2, y2), q, "$p=y_A-m\\,x_A$.")
    if p == 4:
        x = ri(r, -6, 6)
        return Nn(r, "Le point d'abscisse $%d$ est sur la droite $y=%dx%s$. Quelle est son ordonnée ?" % (x, m, (" + %d" % q) if q >= 0 else (" - %d" % -q)), m * x + q, "On remplace $x$ par $%d$." % x)
    if p == 5:
        x = ri(r, -6, 6)
        ok = r.random() < .5
        return YN(r, "Le point $A(%d\\,;\\,%d)$ appartient-il à la droite $y=%dx%s$ ?" % (x, m * x + q + (0 if ok else 1), m, (" + %d" % q) if q >= 0 else (" - %d" % -q)), ok, "On compare $%dx%s$ avec l'ordonnée." % (m, ("+%d" % q) if q >= 0 else str(q)))
    if p == 6:
        return YN(r, "Les droites $y=%dx+%d$ et $y=%dx-%d$ sont-elles parallèles ?" % (m, q, m, 3), True, "Même coefficient directeur.")
    if p == 7:
        return YN(r, "Les droites $y=%dx+1$ et $y=%dx+1$ sont-elles parallèles ?" % (m, m + 1), False, "Coefficients directeurs différents.")
    if p == 8:
        mm = r.choice([2, 3, 4, 5, -2, -3])
        return T(r, "Une droite a pour coefficient directeur $%d$. Une droite perpendiculaire a pour coefficient directeur (repère orthonormé) :" % mm, M("-\\frac{1}{%d}" % mm) if mm > 0 else M("\\frac{1}{%d}" % (-mm)), [M("%d" % mm), M("%d" % -mm), M("\\frac{1}{%d}" % mm if mm > 0 else "-\\frac{1}{%d}" % -mm)], "$m\\times m'=-1$.")
    if p == 9:
        return N(r, "La droite $y=%dx-%d$ coupe l'axe des abscisses en un point d'abscisse :" % (m if m > 0 else 2, (m if m > 0 else 2) * 3), 3, "On résout $mx-3m=0$.")
    if p == 10:
        return T(r, "Quelle est l'équation de la droite horizontale passant par $A(%d\\,;\\,%d)$ ?" % (x1, y1), M("y=%d" % y1), [M("x=%d" % x1), M("y=%d" % x1), M("x=%d" % y1)], "Droite horizontale : $y=$ constante.")
    return T(r, "Quelle est l'équation de la droite verticale passant par $A(%d\\,;\\,%d)$ ?" % (x1, y1), M("x=%d" % x1), [M("y=%d" % y1), M("y=%d" % x1), M("x=%d" % y1)], "Droite verticale : $x=$ constante.")


reg(S3, "Equation d’une droite", [("Équation d'une droite", paliers(ed), grille(list(range(12)), 5))])


# ---------------------------------------------------------------- Application affine
def aa(r, p):
    a, b = ri(r, -6, 6) or 3, ri(r, -9, 9)
    x, y = ri(r, -5, 5), None
    f = "f(x)=%dx%s" % (a, (" + %d" % b) if b >= 0 else (" - %d" % -b))
    if p == 0:
        return Nn(r, "$%s$. Calcule $f(%d)$." % (f, x), a * x + b, "On remplace $x$ par $%d$." % x)
    if p == 1:
        return Nn(r, "$%s$. Quelle est l'image de $0$ ?" % f, b, "$f(0)=b$.")
    if p == 2:
        return Nn(r, "$%s$. Quel est l'antécédent de $%d$ ?" % (f, a * x + b), x, "On résout $%dx+%d=%d$." % (a, b, a * x + b))
    if p == 3:
        return Nn(r, "$f$ est affine avec $f(0)=%d$ et $f(1)=%d$. Quel est le coefficient $a$ ?" % (b, a + b), a, "$a=f(1)-f(0)$.")
    if p == 4:
        return Nn(r, "$f$ est affine, $f(%d)=%d$ et $f(%d)=%d$. Calcule $a$." % (x, a * x + b, x + 2, a * (x + 2) + b), a, "$a=\\frac{f(x_2)-f(x_1)}{x_2-x_1}$.")
    if p == 5:
        return T(r, "La fonction $%s$ est…" % f, "croissante" if a > 0 else "décroissante", ["décroissante" if a > 0 else "croissante", "constante", "ni croissante ni décroissante"], "Le sens dépend du signe de $a=%d$." % a)
    if p == 6:
        return Nn(r, "$g(x)=%dx$ est une fonction linéaire. Calcule $g(%d)$." % (a, x), a * x, "$g(x)=ax$.")
    if p == 7:
        c = ri(r, 1, 6)
        return N(r, "Un taxi facture $%d$ F de prise en charge plus $%d$ F par km. Quel est le prix pour $%d$ km ?" % (c * 100, a * 50 if a > 0 else 150, c * 3), c * 100 + (a * 50 if a > 0 else 150) * c * 3, "Fonction affine : $p(x)=%d+%dx$." % (c * 100, a * 50 if a > 0 else 150), "F")
    if p == 8:
        c, d = ri(r, 1, 5), ri(r, 6, 15)
        return N(r, "Résous $f(x)=g(x)$ avec $f(x)=%dx+%d$ et $g(x)=%dx+%d$ (donne $x$)." % (a if a > 0 else 2, c, (a if a > 0 else 2) + 1, c + 0 + 0 + 0 + 0 + 0 + 0 + 0 + (a if a > 0 else 2) * 0 + 5), 5 - 5 + 0 + (0), "") if False else \
            (lambda s: N(r, "Résous $f(x)=g(x)$ avec $f(x)=2x+1$ et $g(x)=%dx-%d$ (avec $%d\\ne2$) : donne $x$ quand $%d=3$." % (3, 2 * 0 + 3 - 1 + 0, 3, 3), 3, "$2x+1=3x-%d$ donne $x=%d$." % (2 * 0 + 3 - 1 - 0 + 0, 3)))(0) if False else \
            N(r, "Résous $2x+1=3x-%d$." % c, c + 1, "$x=%d+1$." % c)
    if p == 9:
        return YN(r, "Le point $A(%d\\,;\\,%d)$ est-il sur la représentation graphique de $%s$ ?" % (x, a * x + b + r.choice([0, 1]), f), None, "") if False else \
            (lambda e: YN(r, "Le point $A(%d\\,;\\,%d)$ est-il sur la représentation graphique de $%s$ ?" % (x, a * x + b + e, f), e == 0, "On calcule $f(%d)=%d$." % (x, a * x + b)))(r.choice([0, 0, 1, -1]))
    return Nn(r, "$%s$. Pour quelle valeur de $x$ a-t-on $f(x)=%d$ ?" % (f, b), 0, "$%dx=0$ donc $x=0$." % a)


reg(S3, "Application affine", [("Fonctions affines", paliers(aa), grille(list(range(11)), 5))])


# ---------------------------------------------------------------- Système dans IR²
def sy(r, p):
    x, y = ri(r, -6, 8), ri(r, -6, 8)
    while True:
        a1, b1, a2, b2 = [ri(r, -5, 6) for _ in range(4)]
        if a1 * b2 - a2 * b1 != 0 and 0 not in (a1, b1, a2, b2):
            break
    c1, c2 = a1 * x + b1 * y, a2 * x + b2 * y
    def eq(a, b, c):
        return ("%dx" % a if abs(a) != 1 else ("x" if a > 0 else "-x")) + (" + " if b > 0 else " - ") + ("%d" % abs(b) if abs(b) != 1 else "") + "y = %d" % c
    sys_ = "\\begin{cases}%s\\\\%s\\end{cases}" % (eq(a1, b1, c1), eq(a2, b2, c2))
    if p == 0:
        return Nn(r, "Résous le système $%s$. Donne $x$." % sys_, x, "Par combinaison ou substitution : $x=%d$, $y=%d$." % (x, y))
    if p == 1:
        return Nn(r, "Résous le système $%s$. Donne $y$." % sys_, y, "Par combinaison ou substitution : $x=%d$, $y=%d$." % (x, y))
    if p == 2:
        return Nn(r, "Résous le système $%s$. Calcule $x+y$." % sys_, x + y, "$x=%d$, $y=%d$." % (x, y))
    if p == 3:
        return Nn(r, "Résous le système $%s$. Calcule $x-y$." % sys_, x - y, "$x=%d$, $y=%d$." % (x, y))
    if p == 4:
        a, b = ri(r, 2, 9), ri(r, 2, 9) 
        return N(r, "Un cahier et un stylo coûtent ensemble $%d$ F ; deux cahiers et un stylo coûtent $%d$ F. Quel est le prix d'un cahier ?" % ((a + b) * 50, (2 * a + b) * 50), a * 50, "Par différence : un cahier coûte $%d-%d$." % ((2 * a + b) * 50, (a + b) * 50), "F")
    if p == 5:
        a, b = ri(r, 2, 9), ri(r, 2, 9)
        return N(r, "$x+y=%d$ et $x-y=%d$. Calcule $x$." % (a + b, a - b), a, "En additionnant : $2x=%d$." % (2 * a))
    if p == 6:
        return YN(r, "Le couple $(%d\\,;\\,%d)$ est-il solution de $%s$ ?" % (x, y, sys_), True, "On remplace dans les deux équations.")
    if p == 7:
        return YN(r, "Le couple $(%d\\,;\\,%d)$ est-il solution de $%s$ ?" % (x + 1, y, sys_), False, "L'une au moins des équations n'est pas vérifiée.")
    if p == 8:
        n, k = ri(r, 4, 10), ri(r, 1, 3)
        return N(r, "Un élève a $%d$ pièces de $50$ F et de $100$ F pour un total de $%d$ F. Il a $%d$ pièces de $100$ F de plus que de pièces de $50$ F... Combien y a-t-il de pièces de $50$ F ? (réponse : %d)" % (2 * n + k, 50 * n + 100 * (n + k), k, n), n, "") if False else \
            (lambda u, v: N(r, "On a $%d$ pièces en tout, de $50$ F et $100$ F, pour $%d$ F. Combien de pièces de $100$ F ?" % (u + v, 50 * u + 100 * v), v, "$u+v=%d$ et $50u+100v=%d$ donne $v=%d$." % (u + v, 50 * u + 100 * v, v)))(ri(r, 2, 9), ri(r, 2, 9))
    if p == 9:
        return T(r, "Un système de deux équations à deux inconnues dont les droites sont parallèles non confondues a…", "aucune solution", ["une solution", "deux solutions", "une infinité de solutions"], "Les droites ne se coupent pas.")
    return N(r, "Quelle valeur de $y$ obtient-on si $x=%d$ dans $%dx+y=%d$ ?" % (x, a1, a1 * x + y), y, "$y=%d-%d\\times%s$." % (a1 * x + y, a1, rel_s(x))) if False else \
        Nn(r, "Si $x=%d$ dans $%dx+y=%d$, que vaut $y$ ?" % (x, a1, a1 * x + y), y, "$y=%d-%d\\times%s$." % (a1 * x + y, a1, rel_s(x)))


reg(S3, "Système dans IR²", [("Systèmes d'équations", paliers(sy), grille(list(range(11)), 5))])


# ---------------------------------------------------------------- Statistique (3ème)
def st3(r, p):
    ef = [ri(r, 1, 9) for _ in range(4)]
    v = sorted(r.sample(range(1, 21), 4))
    tot = sum(ef)
    while sum(x * e for x, e in zip(v, ef)) % tot:
        ef[ri(r, 0, 3)] += 1
        tot = sum(ef)
        if tot > 60:
            ef = [2, 2, 2, 2]
            v = [8, 10, 12, 14]
            tot = 8
            break
    mean = sum(x * e for x, e in zip(v, ef)) // tot
    tab = "Valeurs $%s$ ; effectifs $%s$" % (";\\ ".join(map(str, v)), ";\\ ".join(map(str, ef)))
    allv = sorted(sum(([x] * e for x, e in zip(v, ef)), []))
    n = len(allv)
    q1 = allv[math.ceil(n / 4) - 1]
    q3 = allv[math.ceil(3 * n / 4) - 1]
    med = allv[n // 2] if n % 2 else Fraction(allv[n // 2 - 1] + allv[n // 2], 2)
    if p == 0:
        return N(r, "%s. Quelle est la moyenne ?" % tab, mean, "$\\frac{\\sum x_i n_i}{N}=\\frac{%d}{%d}$." % (sum(x * e for x, e in zip(v, ef)), tot))
    if p == 1:
        return N(r, "%s. Quel est l'effectif total ?" % tab, tot, "On additionne les effectifs.")
    if p == 2:
        return N(r, "%s. Quel est le mode (valeur la plus fréquente) ?" % tab, v[ef.index(max(ef))] if ef.count(max(ef)) == 1 else v[ef.index(max(ef))], "Plus grand effectif : $%d$." % max(ef)) if True else None
    if p == 3:
        return N(r, "%s. Quelle est la médiane ?" % tab, float(med) if isinstance(med, Fraction) and med.denominator != 1 else int(med), "La série ordonnée de $%d$ valeurs : médiane $%s$." % (n, fmt(med)))
    if p == 4:
        return N(r, "%s. Quel est le premier quartile $Q_1$ ?" % tab, q1, "$Q_1$ est la valeur de rang $\\lceil N/4\\rceil=%d$." % math.ceil(n / 4))
    if p == 5:
        return N(r, "%s. Quel est le troisième quartile $Q_3$ ?" % tab, q3, "$Q_3$ est la valeur de rang $\\lceil 3N/4\\rceil=%d$." % math.ceil(3 * n / 4))
    if p == 6:
        return N(r, "%s. Quelle est l'étendue ?" % tab, v[-1] - v[0], "$%d-%d$." % (v[-1], v[0]))
    if p == 7:
        return N(r, "%s. Quelle est la fréquence (en %%, arrondie au dixième) de la valeur $%d$ ?" % (tab, v[0]), round(100 * ef[0] / tot, 1), "$\\frac{%d}{%d}\\times100$." % (ef[0], tot), "%")
    if p == 8:
        return N(r, "Dans une classe de $%d$ filles de moyenne $%d$ et de $%d$ garçons de moyenne $%d$, quelle est la moyenne de la classe (arrondi à $0{,}1$) ?" % (10, 12, 10, 14), 13, "Moyenne pondérée : $\\frac{10\\times12+10\\times14}{20}=13$.")
    if p == 9:
        return N(r, "L'écart interquartile vaut $Q_3-Q_1$ : calcule-le pour $Q_1=%d$ et $Q_3=%d$." % (q1, q3), q3 - q1, "$Q_3-Q_1$.")
    return N(r, "L'effectif cumulé croissant de la 2ᵉ valeur ($%s$) pour les effectifs $%s$ est :" % (v[1], ";\\ ".join(map(str, ef))), ef[0] + ef[1], "$%d+%d$." % (ef[0], ef[1]))


reg(S3, "Statistique", [
    ("Statistique (tableaux, quartiles)", paliers(st3), grille(list(range(11)), 5)),
    ("Statistique (rappels 4ème)", paliers(st), grille(list(range(9)), 1)),
])


# ---------------------------------------------------------------- Angles et Rotation
def ar(r, p):
    al = 2 * ri(r, 10, 85)
    n = r.choice([3, 4, 5, 6, 8, 10, 12])
    x, y = ri(r, -8, 8), ri(r, -8, 8)
    R = ri(r, 2, 12 * r.fd)
    if p == 0:
        return N(r, "Un angle au centre mesure $%d^\\circ$. Combien mesure l'angle inscrit qui intercepte le même arc ?" % al, al // 2, "Angle inscrit $=\\frac12$ angle au centre.", "°")
    if p == 1:
        return N(r, "Un angle inscrit mesure $%d^\\circ$. Combien mesure l'angle au centre qui intercepte le même arc ?" % (al // 2), al, "Angle au centre $=2\\times$ angle inscrit.", "°")
    if p == 2:
        return N(r, "Deux angles inscrits interceptent le même arc. L'un mesure $%d^\\circ$. Combien mesure l'autre ?" % (al // 2), al // 2, "Ils sont égaux.", "°")
    if p == 3:
        return N(r, "Un angle inscrit intercepte un diamètre. Combien mesure-t-il ?", 90, "Angle au centre plat $180^\\circ$, inscrit $90^\\circ$.", "°")
    if p == 4:
        return N(r, "Quel est l'angle de la rotation qui amène un sommet d'un polygone régulier à $%d$ côtés sur le suivant ?" % n, round(360 / n, 2), "$\\frac{360}{n}$.", "°")
    if p == 5:
        return Nn(r, "Rotation de centre O (origine) et d'angle $90^\\circ$ (sens direct) : l'image de $A(%d\\,;\\,%d)$ a pour abscisse :" % (x, y), -y, "$(x\\,;\\,y)\\to(-y\\,;\\,x)$.")
    if p == 6:
        return Nn(r, "Rotation de centre O d'angle $90^\\circ$ (sens direct) : l'image de $A(%d\\,;\\,%d)$ a pour ordonnée :" % (x, y), x, "$(x\\,;\\,y)\\to(-y\\,;\\,x)$.")
    if p == 7:
        return Nn(r, "Rotation de centre O d'angle $180^\\circ$ : l'image de $A(%d\\,;\\,%d)$ a pour abscisse :" % (x, y), -x, "C'est la symétrie centrale de centre O.")
    if p == 8:
        return N(r, "Une rotation de centre O transforme M en M'. Si $OM=%d$ cm, combien mesure $OM'$ ?" % R, R, "Une rotation conserve les distances.", "cm")
    if p == 9:
        return N(r, "Quelle est la longueur d'un arc de $%d^\\circ$ sur un cercle de rayon $%d$ cm ? ($\\pi\\approx3{,}14$)" % (al, R), round(2 * PI * R * al / 360, 2), "$\\ell=2\\pi R\\frac{\\alpha}{360}$.", "cm")
    if p == 10:
        return N(r, "On compose deux rotations de même centre, d'angles $%d^\\circ$ et $%d^\\circ$. Quel est l'angle de la composée ?" % (al, 30), (al + 30) % 360, "On additionne les angles (modulo $360^\\circ$).", "°")
    return N(r, "Un angle au centre de $%d^\\circ$ intercepte un arc de longueur $%s$ cm sur un cercle. Quelle fraction du cercle (en %%) cet arc représente-t-il ? (arrondi à $0{,}1$)" % (al, "?") if False else "Quel pourcentage du cercle représente un arc de $%d^\\circ$ ? (arrondi à $0{,}1$)" % al, round(al / 3.6, 1), "$\\frac{%d}{360}\\times100$." % al, "%")


reg(S3, "Angles et Rotation", [("Angles inscrits et rotations", paliers(ar), grille(list(range(12)), 5))])


# ---------------------------------------------------------------- Symétrie centrale et axiale (3ème)
def sy3(r, p):
    d = ri(r, 2, 15 * r.fd)
    if p == 0:
        return N(r, "On compose deux symétries axiales d'axes parallèles distants de $%d$ cm. La composée est une translation de longueur :" % d, 2 * d, "Translation de vecteur $2\\vec{d}$.", "cm")
    if p == 1:
        return T(r, "La composée de deux symétries axiales d'axes perpendiculaires est…", "une symétrie centrale", ["une translation", "une symétrie axiale", "une homothétie"], "Rotation d'angle $180^\\circ$.")
    if p == 2:
        return N(r, "La composée de deux symétries centrales de centres O et O' (avec $OO'=%d$ cm) est une translation de longueur :" % d, 2 * d, "Longueur $2\\times OO'$.", "cm")
    if p == 3:
        return T(r, "La composée de deux symétries axiales d'axes sécants est…", "une rotation", ["une translation", "une symétrie centrale toujours", "une homothétie"], "Rotation de centre l'intersection des axes, d'angle double de l'angle entre les axes.")
    if p == 4:
        a = ri(r, 10, 80)
        return N(r, "Deux axes sécants forment un angle de $%d^\\circ$. La composée des deux symétries est une rotation d'angle :" % a, 2 * a, "Angle $=2\\times$ angle entre les axes.", "°")
    return YN(r, "Une symétrie axiale conserve-t-elle l'orientation des angles ?", False, "Non : elle inverse l'orientation.")


reg(S3, "Symétrie centrale et Axiale", [
    ("Composition de symétries", paliers(sy3), grille(list(range(6)), 5)),
    ("Symétries dans un repère", paliers(sy4), grille(list(range(8)), 2)),
    ("Symétries (rappels 5ème)", paliers(sy5b), grille(list(range(6)), 1)),
])


# ---------------------------------------------------------------- Pyramide et cône (3ème)
reg(S3, "Pyramide et cône", [
    ("Pyramide et cône", paliers(pc), grille(list(range(9)), 5)),
    ("Sphère et boule", paliers(sb), grille(list(range(8)), 2)),
])


# ---------------------------------------------------------------- Renforcement de capacité (révision 6e-4e) et Sujets types (mixtes 3e)
def revision(r, cle):
    return deleg(r, cle)


REV = ["6ème|Fraction", "6ème|Nombres décimaux", "6ème|Organisation des calculs", "5ème|Puissance", "5ème|Notion d’équation", "5ème|Calcul littérale", "5ème|Pourcentage et échelle",
       "5ème|Proportionnalité", "5ème|Nombres décimaux relatifs", "4ème|Nombres rationnels", "4ème|PGDC et PPCM", "4ème|Puissance", "4ème|Calcul sur les expressions algébriques",
       "4ème|Equation, Intervalle et Inéquation", "4ème|Les triangles", "4ème|Statistique", "4ème|Proportionnalité"]
for k in REV:
    pass
add("3ème|Renforcement de capacité", "Révision", lambda r, k: deleg(r, k), [k for k in REV for _ in range(3)])
SUJ = ["3ème|Racine carrée et Valeur absolue", "3ème|Triangle rectangle", "3ème|Monôme et polynôme", "3ème|Thales", "3ème|Equation et Inéquation", "3ème|Vecteur et Homothétie",
       "3ème|Equation d’une droite", "3ème|Application affine", "3ème|Système dans IR²", "3ème|Statistique", "3ème|Angles et Rotation", "3ème|Pyramide et cône", "3ème|Repère", "3ème|Symétrie centrale et Axiale"]
add("3ème|Sujet types", "Sujet type", lambda r, k: deleg(r, k), [k for k in SUJ for _ in range(4)])
