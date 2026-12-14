# -*- coding: utf-8 -*-
"""Lycée : 2nde, 1ère, Terminale (2 chapitres chacune)."""
from bv_core import *
from bv_c6 import reg
from bv_c6c import Nn, rel_s
from bv_c4b import ov, rp4
from bv_c4a import TRIPLES

L2, L1, LT = ["2nde"], ["1ére"], ["Terminale"]


# ---------------------------------------------------------------- 2nde : Vecteurs et repérage
def v2(r, p):
    xa, ya, xb, yb, xc, yc = [ri(r, -9, 9) for _ in range(6)]
    a, b, c = r.choice(TRIPLES)
    n = ri(r, 2, 40)
    if p == 0:
        return N(r, "Dans un repère orthonormé, $A(%d\\,;\\,%d)$ et $B(%d\\,;\\,%d)$. Calcule $AB^{2}$." % (xa, ya, xb, yb), (xb - xa) ** 2 + (yb - ya) ** 2, "$AB^2=(x_B-x_A)^2+(y_B-y_A)^2$.")
    if p == 1:
        return Nn(r, "Coordonnées du milieu I de $[AB]$ avec $A(%d\\,;\\,%d)$, $B(%d\\,;\\,%d)$ : abscisse de I ?" % (2 * xa, ya, 2 * xb, yb), xa + xb, "$x_I=\\frac{x_A+x_B}{2}$.")
    if p == 2:
        return Nn(r, "$\\vec u(%d\\,;\\,%d)$ et $\\vec v(%d\\,;\\,%d)$. Calcule le déterminant $x y'-x'y$." % (xa, ya, xb, yb), xa * yb - xb * ya, "Colinéaires $\\iff\\det=0$.")
    if p == 3:
        k = ri(r, 2, 5)
        return YN(r, "Les vecteurs $\\vec u(%d\\,;\\,%d)$ et $\\vec v(%d\\,;\\,%d)$ sont-ils colinéaires ?" % (xa, ya, k * xa, k * ya + r.choice([0, 1])), None, "") if False else \
            (lambda e: YN(r, "Les vecteurs $\\vec u(%d\\,;\\,%d)$ et $\\vec v(%d\\,;\\,%d)$ sont-ils colinéaires ?" % (xa, ya, k * xa, k * ya + e), (xa * (k * ya + e) - ya * k * xa) == 0, "$\\det=%d\\times%d-%d\\times%d=%d$." % (xa, k * ya + e, ya, k * xa, xa * (k * ya + e) - ya * k * xa)))(r.choice([0, 0, 1]))
    if p == 4:
        return N(r, "Norme du vecteur $\\vec u(%d\\,;\\,%d)$ :" % (a, b), c, "$\\sqrt{%d^2+%d^2}=%d$." % (a, b, c))
    if p == 5:
        return Nn(r, "ABCD est un parallélogramme : $A(%d\\,;\\,%d)$, $B(%d\\,;\\,%d)$, $C(%d\\,;\\,%d)$. Abscisse de D ?" % (xa, ya, xb, yb, xc, yc), xa + xc - xb, "$\\vec{AB}=\\vec{DC}$.")
    if p == 6:
        return Nn(r, "G est le centre de gravité du triangle ABC, $A(%d\\,;\\,0)$, $B(%d\\,;\\,0)$, $C(%d\\,;\\,0)$ : abscisse de G ? (sommes multiples de 3)" % (xa, xb, -xa - xb + 3 * ri(r, -3, 3)), 0, "") if False else \
            (lambda s: Nn(r, "G est le centre de gravité de ABC avec $x_A=%d$, $x_B=%d$, $x_C=%d$. Abscisse de G ?" % (xa, xb, s - xa - xb), Fraction(s, 3), "$x_G=\\frac{x_A+x_B+x_C}{3}$."))(3 * ri(r, -3, 3))
    if p == 7:
        return T(r, "Que vaut $\\sqrt{%d}$ sous la forme $a\\sqrt b$ ($b$ sans facteur carré) ? (cas $%d=%d\\times%d$)" % (n * n * 2, n * n * 2, n * n, 2), M("%d\\sqrt{2}" % n), [M("%d\\sqrt{2}" % (n * n)), M("2\\sqrt{%d}" % n), M("%d\\sqrt{2}" % (2 * n))], "$\\sqrt{n^2\\times2}=n\\sqrt2$.")
    if p == 8:
        return Nn(r, "$\\vec{AB}(%d\\,;\\,%d)$ et $A(%d\\,;\\,%d)$. Abscisse de B ?" % (xb, yb, xa, ya), xa + xb, "$x_B=x_A+x_{\\vec{AB}}$.")
    if p == 9:
        return Nn(r, "$\\vec u(%d\\,;\\,%d)$, $\\vec v(%d\\,;\\,%d)$. Ordonnée de $2\\vec u-\\vec v$ :" % (xa, ya, xb, yb), 2 * ya - yb, "$2y-y'$.")
    return YN(r, "Un triangle de sommets $A(0\\,;\\,0)$, $B(%d\\,;\\,0)$, $C(0\\,;\\,%d)$ est-il rectangle en A (repère orthonormé) ?" % (a, b), True, "$\\vec{AB}$ est horizontal et $\\vec{AC}$ vertical.")


reg(L2, "Vecteurs et repérage", [
    ("Vecteurs et repérage", paliers(v2), grille(list(range(11)), 4)),
    ("Calcul vectoriel", paliers(ov), grille(list(range(11)), 2)),
    ("Repérage et distances", paliers(rp4), grille(list(range(9)), 2)),
])


# ---------------------------------------------------------------- 2nde : Valeur absolue et intervalles
def vi(r, p):
    a, b, c = ri(r, -9, 9), ri(r, 1, 9), ri(r, 2, 12)
    if p == 0:
        return T(r, "Écris $|x-%d|<%d$ sous forme d'intervalle." % (a, b), M("]%d\\,;\\,%d[" % (a - b, a + b)), [M("[%d\\,;\\,%d]" % (a - b, a + b)), M("]-\\infty\\,;\\,%d[\\cup]%d\\,;\\,+\\infty[" % (a - b, a + b)), M("]%d\\,;\\,%d[" % (-a - b, -a + b))], "$|x-a|<r\\iff a-r<x<a+r$.")
    if p == 1:
        return T(r, "Écris $|x-%d|\\le%d$ sous forme d'intervalle." % (a, b), M("[%d\\,;\\,%d]" % (a - b, a + b)), [M("]%d\\,;\\,%d[" % (a - b, a + b)), M("]-\\infty\\,;\\,%d]\\cup[%d\\,;\\,+\\infty[" % (a - b, a + b)), M("[%d\\,;\\,%d]" % (a, a + b))], "$|x-a|\\le r\\iff a-r\\le x\\le a+r$.")
    if p == 2:
        return T(r, "Écris $|x-%d|>%d$ sous forme de réunion d'intervalles." % (a, b), M("]-\\infty\\,;\\,%d[\\cup]%d\\,;\\,+\\infty[" % (a - b, a + b)), [M("]%d\\,;\\,%d[" % (a - b, a + b)), M("]-\\infty\\,;\\,%d]\\cup[%d\\,;\\,+\\infty[" % (a - b, a + b)), M("]%d\\,;\\,+\\infty[" % (a + b))], "$|x-a|>r\\iff x<a-r$ ou $x>a+r$.")
    if p == 3:
        return Nn(r, "Quelle est la somme des solutions de $|x-%d|=%d$ ?" % (a, b), 2 * a, "Solutions $%d\\pm%d$ : somme $=2\\times%s$." % (a, b, rel_s(a)))
    if p == 4:
        return N(r, "Quelle est la distance entre $%d$ et $%d$ sur la droite réelle ?" % (a, a + c), c, "$|%d-%s|$." % (a + c, rel_s(a)))
    if p == 5:
        return N(r, "Quelle est l'amplitude (longueur) de l'intervalle $[%d\\,;\\,%d]$ ?" % (a, a + c), c, "$%d-%s$." % (a + c, rel_s(a)))
    if p == 6:
        m, n = sorted(r.sample(range(-9, 10), 2))
        v = ri(r, -10, 10)
        return YN(r, "$%d\\in\\,]%d\\,;\\,%d]$ ?" % (v, m, n), m < v <= n, "On teste $%d<%d\\le%d$." % (m, v, n))
    if p == 7:
        m, n = sorted(r.sample(range(-9, 10), 2))
        return T(r, "L'intersection $]-\\infty\\,;\\,%d]\\cap[%d\\,;\\,+\\infty[$ vaut :" % (n, m), M("[%d\\,;\\,%d]" % (m, n)), [M("]-\\infty\\,;\\,+\\infty[") , M("[%d\\,;\\,%d]" % (n, m)), M("\\emptyset")], "Les valeurs vérifiant les deux conditions.")
    if p == 8:
        return N(r, "Combien d'entiers appartiennent à $[%d\\,;\\,%d]$ ?" % (a, a + c), c + 1, "De $%d$ à $%d$ inclus." % (a, a + c))
    if p == 9:
        return Nn(r, "Calcule $|%d-%d|+|%d-%d|$." % (a, a + b, a + b, a), 2 * b, "$|{-%d}|+|%d|=%d+%d$." % (b, b, b, b))
    if p == 10:
        return T(r, "Pour tout réel $x$, $|x|^{2}$ est égal à…", "$x^{2}$", ["$x$", "$-x^{2}$", "$2|x|$"], "$|x|^2=x^2$.")
    if p == 11:
        return T(r, "La valeur absolue de $x-%d$ vaut $%d-x$ lorsque…" % (a, a), M("x\\le%d" % a), [M("x\\ge%d" % a), M("x>%d" % (a + 1)), M("x\\ge0")], "$|u|=-u$ si $u\\le0$.")
    return N(r, "Le centre de l'intervalle $[%d\\,;\\,%d]$ est :" % (a - c, a + c), a, "$\\frac{a-c+a+c}{2}$ .") if False else Nn(r, "Centre de l'intervalle $[%d\\,;\\,%d]$ :" % (a - c, a + c), a, "Milieu : $\\frac{(a-c)+(a+c)}{2}=%d$." % a)


reg(L2, "Valeur absolue et intervalles", [("Valeur absolue et intervalles", paliers(vi), grille(list(range(13)), 4))])


# ---------------------------------------------------------------- 1ère : Dérivation fonctionnelle
def poly(c):
    s = ""
    n = len(c) - 1
    for i, k in enumerate(c):
        e = n - i
        if k == 0:
            continue
        mon = ("x^{%d}" % e if e > 1 else "x" if e == 1 else "")
        a = abs(k)
        co = "" if (a == 1 and e > 0) else str(a)
        t = co + mon
        s += (("-" if k < 0 else "") + t) if not s else ((" - " if k < 0 else " + ") + t)
    return s or "0"


def dv(r, p):
    a, b, c, d = ri(r, 1, 6), ri(r, -6, 6), ri(r, -6, 6), ri(r, -6, 6)
    x0 = ri(r, -3, 4)
    f = [a, b, c, d]
    fp = [3 * a, 2 * b, c]
    if p == 0:
        return T(r, "Dérivée de $f(x)=%s$ :" % poly(f), M(poly(fp)), [M(poly([a, b, c])), M(poly([3 * a, b, c])), M(poly([3 * a, 2 * b, c, d]))], "$(x^n)'=nx^{n-1}$ et $(k)'=0$.")
    if p == 1:
        return Nn(r, "$f(x)=%s$. Calcule $f'(%d)$." % (poly(f), x0), 3 * a * x0 ** 2 + 2 * b * x0 + c, "$f'(x)=%s$ puis on remplace $x$." % poly(fp))
    if p == 2:
        return Nn(r, "Coefficient directeur de la tangente à la courbe de $f(x)=%s$ au point d'abscisse $%d$ :" % (poly(f), x0), 3 * a * x0 ** 2 + 2 * b * x0 + c, "C'est $f'(%d)$." % x0)
    if p == 3:
        m = 3 * a * x0 ** 2 + 2 * b * x0 + c
        y0 = a * x0 ** 3 + b * x0 ** 2 + c * x0 + d
        return Nn(r, "Tangente à la courbe de $f(x)=%s$ en $x=%d$ : quelle est son ordonnée à l'origine ?" % (poly(f), x0), y0 - m * x0, "$y=f'(x_0)(x-x_0)+f(x_0)$ : $p=f(x_0)-f'(x_0)\\,x_0$.")
    if p == 4:
        return T(r, "Dérivée de $f(x)=(%dx+%d)^{2}$ :" % (a, b), M("%s" % poly([2 * a * a, 2 * a * b])), [M(poly([2 * a, 2 * b])), M("%d(%dx+%d)" % (a, a, b)), M(poly([a * a, a * b]))], "$(u^2)'=2u'u=2\\times%d(%dx+%d)$." % (a, a, b))
    if p == 5:
        return Nn(r, "Dérivée de $f(x)=x\\,(%dx+%d)$ en $x=1$ ? (produit)" % (a, b), 2 * a + b, "$f(x)=%dx^2+%dx$ donc $f'(1)=%d+%d$." % (a, b, 2 * a, b))
    if p == 6:
        return T(r, "Dérivée de $f(x)=\\dfrac{1}{x}$ :", "$-\\dfrac{1}{x^{2}}$", ["$\\dfrac{1}{x^{2}}$", "$\\ln x$", "$-\\dfrac{1}{x}$"], "$(1/x)'=-1/x^2$.")
    if p == 7:
        return T(r, "Dérivée de $f(x)=\\sqrt{x}$ ($x>0$) :", "$\\dfrac{1}{2\\sqrt{x}}$", ["$\\dfrac{1}{\\sqrt{x}}$", "$2\\sqrt{x}$", "$\\dfrac{\\sqrt x}{2}$"], "$(\\sqrt x)'=\\frac{1}{2\\sqrt x}$.")
    if p == 8:
        m = 2 * a * ri(r, 1, 4)
        return Nn(r, "Pour quelle valeur de $x$ la dérivée de $f(x)=%dx^{2}-%dx$ s'annule-t-elle ?" % (a, m), Fraction(m, 2 * a), "$f'(x)=%dx-%d=0$." % (2 * a, m))
    if p == 9:
        return T(r, "Si $f'(x)>0$ sur un intervalle alors $f$ est…", "strictement croissante", ["strictement décroissante", "constante", "nulle"], "Signe de la dérivée = sens de variation.")
    if p == 10:
        return Nn(r, "La fonction $f(x)=x^{2}%s$ admet un minimum en $x=$ ?" % (("+%d" % (2 * ri(r, 1, 4)) + "x")), 0, "") if False else \
            (lambda m: Nn(r, "La fonction $f(x)=x^{2}+%dx+%d$ admet un minimum en quelle valeur de $x$ ?" % (2 * m, m * m + 1), -m, "$f'(x)=2x+%d=0$." % (2 * m)))(ri(r, 1, 6))
    if p == 11:
        return T(r, "Dérivée de $f(x)=e^{x}$ :", "$e^{x}$", ["$xe^{x-1}$", "$\\ln x$", "$1$"], "$(e^x)'=e^x$.")
    return Nn(r, "Vitesse instantanée à $t=%d$ pour une position $s(t)=%dt^{2}+%dt$ :" % (x0 + 5, a, abs(b) + 1), 2 * a * (x0 + 5) + abs(b) + 1, "$v=s'(t)=%dt+%d$." % (2 * a, abs(b) + 1))


reg(L1, "Dérivation fonctionnelle", [("Dérivation", paliers(dv), grille(list(range(13)), 4))])


# ---------------------------------------------------------------- 1ère : Polynômes du second degré
def pd2(r, p):
    r1, r2 = ri(r, -6, 6), ri(r, -6, 6)
    if r1 == r2:
        r2 += 2
    a = r.choice([1, 1, 2, 3, -1, -2])
    B, C = -a * (r1 + r2), a * r1 * r2
    P = poly([a, B, C])
    D = B * B - 4 * a * C
    if p == 0:
        return N(r, "Calcule le discriminant de $%s$." % P, D, "$\\Delta=b^2-4ac=%d^2-4\\times%d\\times%s$." % (B, a, rel_s(C)))
    if p == 1:
        return Nn(r, "Quelle est la plus grande racine de $%s$ ?" % P, max(r1, r2), "$\\Delta=%d$, racines $%d$ et $%d$." % (D, r1, r2))
    if p == 2:
        return Nn(r, "Quelle est la plus petite racine de $%s$ ?" % P, min(r1, r2), "$\\Delta=%d$, racines $%d$ et $%d$." % (D, r1, r2))
    if p == 3:
        return Nn(r, "Quelle est la somme des racines de $%s$ ?" % P, r1 + r2, "$S=-\\frac{b}{a}=%s$." % fmt(Fraction(-B, a)))
    if p == 4:
        return Nn(r, "Quel est le produit des racines de $%s$ ?" % P, r1 * r2, "$P=\\frac{c}{a}$.")
    if p == 5:
        al = Fraction(-B, 2 * a)
        return Nn(r, "Abscisse du sommet de la parabole $y=%s$ :" % P, al, "$\\alpha=-\\frac{b}{2a}$.")
    if p == 6:
        al = Fraction(-B, 2 * a)
        be = a * al * al + B * al + C
        return Nn(r, "Ordonnée du sommet de la parabole $y=%s$ :" % P, be, "$\\beta=f(\\alpha)$ avec $\\alpha=%s$." % fmt(al))
    if p == 7:
        return T(r, "L'équation $%s=0$ a combien de solutions réelles ?" % P, "2", ["0", "1", "3"], "$\\Delta=%d>0$." % D)
    if p == 8:
        k = ri(r, 1, 9)
        return T(r, "L'équation $x^{2}+%d=0$ a combien de solutions réelles ?" % k, "0", ["1", "2", "3"], "$x^2=-%d<0$ : impossible." % k)
    if p == 9:
        return T(r, "Factorise $%s$." % P, M(("%s" % (a if a != 1 else "")) + "(x%s)(x%s)" % (("-%d" % r1) if r1 > 0 else ("+%d" % -r1) if r1 < 0 else "", ("-%d" % r2) if r2 > 0 else ("+%d" % -r2) if r2 < 0 else "")) if (r1 and r2) else "x(x%s)" % (("-%d" % (r1 + r2)) if r1 + r2 > 0 else ("+%d" % -(r1 + r2)))) if False else \
            T(r, "Pour $%s$, quelle est la forme factorisée $a(x-x_1)(x-x_2)$ avec $x_1=%d$ et $x_2=%d$ ? (valeur de $a$)" % (P, r1, r2), str(a), [str(-a), str(a + 1), str(2 * a)], "$a$ est le coefficient de $x^2$.")
    if p == 10:
        return Nn(r, "Pour $f(x)=%s$, que vaut $f(%d)$ ?" % (P, r1 + 1), a * (r1 + 1) ** 2 + B * (r1 + 1) + C, "On remplace $x$ par $%d$." % (r1 + 1))
    if p == 11:
        k = ri(r, 1, 5)
        return N(r, "Résous $x^{2}=%d$ : quelle est la solution positive ?" % (k * k), k, "$x=\\pm%d$." % k)
    return T(r, "Le signe de $ax^2+bx+c$ ($a>0$, $\\Delta>0$) à l'extérieur des racines est…", "positif", ["négatif", "nul", "alterné"], "Signe de $a$ à l'extérieur des racines.")


reg(L1, "Polynômes du second degré", [("Second degré", paliers(pd2), grille(list(range(13)), 4))])


# ---------------------------------------------------------------- Terminale : Nombres complexes
def cx(r, p):
    a, b, c, d = ri(r, -6, 6), ri(r, -6, 6), ri(r, -6, 6), ri(r, -6, 6)
    a, b = a or 2, b or 3
    c, d = c or 1, d or -2
    z1, z2 = complex(a, b), complex(c, d)
    A, B = a * 1, b * 1
    s = lambda x, y: "%s%s%si" % (x, "+" if y >= 0 else "-", abs(y) if abs(y) != 1 else "")
    s = lambda x, y: ("%d" % x if x else "") + (("+" if y > 0 and x else "-" if y < 0 else "") + ("%d" % abs(y) if abs(y) != 1 else "") + "i" if y else "") if (x or y) else "0"
    t1, t2 = s(a, b), s(c, d)
    P = lambda z: "(%s)" % s(int(z.real), int(z.imag))
    if p == 0:
        z = z1 + z2
        return T(r, "Calcule $(%s)+(%s)$." % (t1, t2), M(s(int(z.real), int(z.imag))), [M(s(a - c, b - d)), M(s(a + c, b)), M(s(a, b + d))], "On additionne parties réelles et imaginaires.")
    if p == 1:
        z = z1 * z2
        return T(r, "Calcule $(%s)(%s)$." % (t1, t2), M(s(int(z.real), int(z.imag))), [M(s(a * c, b * d)), M(s(a * c + b * d, a * d - b * c)), M(s(a * c - b * d, a * d))], "$(a+ib)(c+id)=(ac-bd)+i(ad+bc)$.")
    if p == 2:
        return N(r, "Quel est le carré du module de $%s$ ?" % t1, a * a + b * b, "$|z|^2=a^2+b^2$.")
    if p == 3:
        k = r.choice(TRIPLES)
        return N(r, "Quel est le module de $%s$ ?" % s(k[0], k[1]), k[2], "$\\sqrt{%d^2+%d^2}=%d$." % (k[0], k[1], k[2]))
    if p == 4:
        return T(r, "Quel est le conjugué de $%s$ ?" % t1, M(s(a, -b)), [M(s(-a, b)), M(s(-a, -b)), M(s(b, a))], "On change le signe de la partie imaginaire.")
    if p == 5:
        n = ri(r, 0, 11)
        v = [1, 1j, -1, -1j][n % 4]
        nom = {1: "1", 1j: "i", -1: "-1", -1j: "-i"}[v]
        return T(r, "Calcule $i^{%d}$." % n, M(nom), [M(x) for x in ("1", "i", "-1", "-i") if x != nom], "Les puissances de $i$ sont de période $4$ : $i^{%d}=i^{%d}$." % (n, n % 4))
    if p == 6:
        return N(r, "Quelle est la partie imaginaire de $%s$ ?" % t1, b, "Coefficient de $i$.")
    if p == 7:
        return Nn(r, "Quelle est la partie réelle de $(%s)\\times i$ ?" % t1, -b, "$(a+ib)i=-b+ia$.")
    if p == 8:
        k = ri(r, 1, 9)
        return T(r, "Résous $z^{2}=-%d$ : les solutions sont…" % (k * k), M("%di\\ \\text{et}\\ -%di" % (k, k)), [M("%d\\ \\text{et}\\ -%d" % (k, k)), M("%d\\ \\text{seulement}" % k), M("%di\\ \\text{seulement}" % k)], "$z=\\pm i\\sqrt{%d}$." % (k * k))
    if p == 9:
        return T(r, "Un argument de $-1$ est…", M("\\pi"), [M("0"), M("\\dfrac{\\pi}{2}"), M("-\\dfrac{\\pi}{2}")], "$-1=e^{i\\pi}$.")
    if p == 10:
        return T(r, "Un argument de $i$ est…", M("\\dfrac{\\pi}{2}"), [M("\\pi"), M("0"), M("-\\dfrac{\\pi}{2}")], "$i=e^{i\\pi/2}$.")
    if p == 11:
        return Nn(r, "Quel est le produit $z\\bar z$ pour $z=%s$ ?" % t1, a * a + b * b, "$z\\bar z=|z|^2$.")
    if p == 12:
        D = ri(r, 1, 9)
        return T(r, "L'équation $z^{2}+%d=0$ a pour solutions dans $\\mathbb C$…" % D, M("\\pm i\\sqrt{%d}" % D), [M("\\pm\\sqrt{%d}" % D), M("\\pm %d" % D), M("\\pm i%d" % D)], "$z^2=-%d$." % D)
    return N(r, "Quel est le module de $1+i$ au carré ?", 2, "$|1+i|^2=1+1$.")


reg(LT, "Nombres complexes", [("Nombres complexes", paliers(cx), grille(list(range(14)), 4))])


# ---------------------------------------------------------------- Terminale : Calcul intégral
def ci(r, p):
    a, n, b = ri(r, 1, 9), ri(r, 1, 5), ri(r, 1, 4)
    if p == 0:
        return N(r, "Calcule $\\displaystyle\\int_0^1 %dx^{%d}\\,dx$." % (a, n), Fraction(a, n + 1), "$\\left[\\frac{%dx^{%d}}{%d}\\right]_0^1$." % (a, n + 1, n + 1))
    if p == 1:
        return N(r, "Calcule $\\displaystyle\\int_0^{%d} %d\\,dx$." % (b, a), a * b, "$[%dx]_0^{%d}$." % (a, b))
    if p == 2:
        return N(r, "Calcule $\\displaystyle\\int_0^{%d} x\\,dx$." % (2 * b), 2 * b * b, "$\\left[\\frac{x^2}{2}\\right]_0^{%d}=\\frac{%d}{2}$." % (2 * b, 4 * b * b))
    if p == 3:
        return N(r, "Calcule $\\displaystyle\\int_1^{%d} 2x\\,dx$." % (b + 1), (b + 1) ** 2 - 1, "$[x^2]_1^{%d}$." % (b + 1))
    if p == 4:
        return T(r, "Une primitive de $f(x)=%dx^{%d}$ est…" % (a * (n + 1), n), M("%dx^{%d}" % (a, n + 1)) if False else M("%dx^{%d}" % (a * (n + 1) // (n + 1), n + 1)), [M("%dx^{%d}" % (a * (n + 1), n - 1)), M("%dx^{%d}" % (a * (n + 1) * (n + 1), n + 1)), M("%dx^{%d}" % (a, n))], "$\\int x^n=\\frac{x^{n+1}}{n+1}$.")
    if p == 5:
        return N(r, "Calcule $\\displaystyle\\int_0^{%d}(2x+1)\\,dx$." % b, b * b + b, "$[x^2+x]_0^{%d}$." % b)
    if p == 6:
        return N(r, "Calcule l'aire (en u.a.) sous la courbe de $f(x)=%d$ entre $x=0$ et $x=%d$." % (a, b + 1), a * (b + 1), "Rectangle $%d\\times%d$." % (a, b + 1), "")
    if p == 7:
        return N(r, "Valeur moyenne de $f(x)=2x$ sur $[0\\,;\\,%d]$ :" % (2 * b), 2 * b, "$\\frac{1}{b-a}\\int_a^bf=\\frac{1}{%d}\\times%d$." % (2 * b, 4 * b * b))
    if p == 8:
        return T(r, "Calcule $\\displaystyle\\int_0^{\\ln 2} e^{x}\\,dx$.", "$1$", ["$\\ln 2$", "$2$", "$e^2-1$"], "$[e^x]_0^{\\ln2}=2-1$.")
    if p == 9:
        return T(r, "Calcule $\\displaystyle\\int_1^{e}\\frac{1}{x}\\,dx$.", "$1$", ["$e$", "$e-1$", "$0$"], "$[\\ln x]_1^e=1-0$.")
    if p == 10:
        return T(r, "Calcule $\\displaystyle\\int_0^{\\pi}\\sin x\\,dx$.", "$2$", ["$0$", "$1$", "$\\pi$"], "$[-\\cos x]_0^\\pi=1+1$.")
    if p == 11:
        return T(r, "Calcule $\\displaystyle\\int_0^{1} x\\,e^{x}\\,dx$ (par parties).", "$1$", ["$e$", "$e-1$", "$\\dfrac{e}{2}$"], "$[xe^x-e^x]_0^1=0-(-1)=1$.")
    if p == 12:
        return N(r, "Si $\\displaystyle\\int_0^{%d} f=%d$ et $\\displaystyle\\int_%d^{%d} f=%d$, calcule $\\displaystyle\\int_0^{%d} f$." % (b, a, b, b + 2, a + 3, b + 2), 2 * a + 3, "Relation de Chasles.")
    return N(r, "Si $\\displaystyle\\int_0^{%d} f=%d$, calcule $\\displaystyle\\int_0^{%d} 3f$." % (b, a, b), 3 * a, "Linéarité de l'intégrale.")


reg(LT, "Calcul intégral", [("Intégrales", paliers(ci), grille(list(range(14)), 4))])
