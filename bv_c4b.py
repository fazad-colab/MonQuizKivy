# -*- coding: utf-8 -*-
"""4ème (2/2) : vecteurs, puissances, algébrique, équations/inéquations, proportionnalité, statistique, repérage, solides."""
from bv_core import *
from bv_c6 import reg, C4, C3
from bv_c6c import Nn, rel_s, po_pct, po_ech, pr_prix, pr_tab
from bv_c4a import S4, TRIPLES

PI = 3.14


# ---------------------------------------------------------------- Outil vectoriel
def ov(r, p):
    xa, ya, xb, yb = [ri(r, -8, 8) for _ in range(4)]
    xc, yc = ri(r, -8, 8), ri(r, -8, 8)
    a, b, c = r.choice(TRIPLES)
    if p == 0:
        return Nn(r, "Calcule l'abscisse du vecteur $\\vec{AB}$ avec $A(%d\\,;\\,%d)$ et $B(%d\\,;\\,%d)$." % (xa, ya, xb, yb), xb - xa, "$x_B-x_A=%s-%s$." % (rel_s(xb), rel_s(xa)))
    if p == 1:
        return Nn(r, "Calcule l'ordonnée du vecteur $\\vec{AB}$ avec $A(%d\\,;\\,%d)$ et $B(%d\\,;\\,%d)$." % (xa, ya, xb, yb), yb - ya, "$y_B-y_A=%s-%s$." % (rel_s(yb), rel_s(ya)))
    if p == 2:
        return Nn(r, "$\\vec u(%d\\,;\\,%d)$ et $\\vec v(%d\\,;\\,%d)$. Calcule l'abscisse de $\\vec u+\\vec v$." % (xa, ya, xb, yb), xa + xb, "On additionne les abscisses.")
    if p == 3:
        return Nn(r, "$\\vec u(%d\\,;\\,%d)$ et $\\vec v(%d\\,;\\,%d)$. Calcule l'ordonnée de $\\vec u-\\vec v$." % (xa, ya, xb, yb), ya - yb, "On soustrait les ordonnées.")
    if p == 4:
        k = ri(r, 2, 5)
        return Nn(r, "$\\vec u(%d\\,;\\,%d)$. Quelle est l'abscisse de $%d\\vec u$ ?" % (xa, ya, k), k * xa, "On multiplie chaque coordonnée par $%d$." % k)
    if p == 5:
        return Nn(r, "ABCD est un parallélogramme avec $A(%d\\,;\\,%d)$, $B(%d\\,;\\,%d)$, $C(%d\\,;\\,%d)$. Quelle est l'abscisse de D ?" % (xa, ya, xb, yb, xc, yc), xa + xc - xb, "$\\vec{AB}=\\vec{DC}$ donc $D=A+C-B$.")
    if p == 6:
        return Nn(r, "ABCD est un parallélogramme avec $A(%d\\,;\\,%d)$, $B(%d\\,;\\,%d)$, $C(%d\\,;\\,%d)$. Quelle est l'ordonnée de D ?" % (xa, ya, xb, yb, xc, yc), ya + yc - yb, "$\\vec{AB}=\\vec{DC}$ donc $D=A+C-B$.")
    if p == 7:
        return N(r, "Quelle est la norme du vecteur $\\vec u(%d\\,;\\,%d)$ ?" % (a, b), c, "$\\|\\vec u\\|=\\sqrt{%d^2+%d^2}=%d$." % (a, b, c))
    if p == 8:
        return Nn(r, "$\\vec{AB}=\\vec{CD}$ : A$(%d\\,;\\,%d)$, B$(%d\\,;\\,%d)$, C$(%d\\,;\\,%d)$. Abscisse de D ?" % (xa, ya, xb, yb, xc, yc), xc + xb - xa, "$D=C+\\vec{AB}$.")
    if p == 9:
        return Nn(r, "Quel est l'opposé du vecteur $\\vec u(%d\\,;\\,%d)$ ? Donne son abscisse." % (xa, ya), -xa, "$-\\vec u(-x\\,;\\,-y)$.")
    return Nn(r, "M est le milieu de $[AB]$, $A(%d\\,;\\,%d)$ et $B(%d\\,;\\,%d)$. Quelle est l'abscisse de M ?" % (2 * xa, ya, 2 * xb, yb), xa + xb, "$\\frac{x_A+x_B}{2}$.")


reg(S4, "Outil vectoriel", [("Vecteurs", paliers(ov), grille(list(range(11)), 5))])


# ---------------------------------------------------------------- Puissance (4ème)
def pu4(r, p):
    a, m, n = ri(r, 2, 9), ri(r, 1, 6), ri(r, 1, 6)
    if p == 0:
        return N(r, "Écris $%d^{-%d}$ sous forme de fraction ou de nombre décimal exact." % (10, m), Fraction(1, 10 ** m) if m < 0 else 10.0 ** (-m), "$10^{-n}=\\frac{1}{10^n}$.") if False else \
            N(r, "Écris $10^{-%d}$ sous forme décimale." % m, round(10.0 ** (-m), 8), "$10^{-n}=0{,}0\\ldots01$ avec $n$ décimales.")
    if p == 1:
        return N(r, "Calcule $%d^{-1}$ (sous forme de fraction irréductible)." % a, Fraction(1, a), "$a^{-1}=\\frac{1}{a}$.")
    if p == 2:
        return N(r, "Calcule $%d^{-2}$ (fraction)." % a, Fraction(1, a * a), "$a^{-n}=\\frac1{a^n}$.")
    if p == 3:
        return N(r, "Écris $10^{%d}\\times10^{-%d}$ sous la forme $10^k$ : quelle est la valeur de $k$ ?" % (m + n, n), m, "$k=%d+(-%d)$." % (m + n, n), neg=True) if False else \
            Nn(r, "Écris $10^{%d}\\times10^{-%d}$ sous la forme $10^k$ : quelle est la valeur de $k$ ?" % (m, m + n), -n, "$k=%d-%d$." % (m, m + n))
    if p == 4:
        return Nn(r, "Écris $\\frac{10^{%d}}{10^{%d}}$ sous la forme $10^k$ : $k$ vaut ?" % (m, m + n), -n, "$10^{m-n}$.")
    if p == 5:
        return N(r, "Écris $%d \\times 10^{%d}$ en notation décimale." % (a, m + 1), a * 10 ** (m + 1), "On ajoute $%d$ zéros." % (m + 1))
    if p == 6:
        x = ri(r, 12, 98)
        return T(r, "Écris $%d\\,000$ en notation scientifique." % (x), M("%s\\times10^{4}" % fmt(round(x / 10, 1)) if x % 10 else "%d\\times10^{4}" % (x // 10)), [M("%d\\times10^{3}" % x), M("%d\\times10^{5}" % x), M("%s\\times10^{3}" % fmt(round(x / 10, 1)))], "Un seul chiffre non nul avant la virgule.") if False else \
            T(r, "Écris $%d\\,000$ en notation scientifique." % a, M("%d\\times10^{3}" % a), [M("%d\\times10^{4}" % a), M("%d\\times10^{2}" % a), M("%d\\times10^{3}" % (a * 10))], "$%d\\,000=%d\\times1000$." % (a, a))
    if p == 7:
        return Nn(r, "Calcule $(-%d)^{%d}$." % (a, 2 * m), (-a) ** (2 * m), "Exposant pair : résultat positif.")
    if p == 8:
        return N(r, "Calcule $%d^{%d}\\times%d^{%d}$ en écrivant le résultat sous la forme $%d^k$ : donne $k$." % (a, m, a, n, a), m + n, "$a^m\\times a^n=a^{m+n}$.")
    if p == 9:
        return N(r, "Calcule $\\left(%d^{%d}\\right)^{%d}$ : exposant final ?" % (a, m, n), m * n, "$(a^m)^n=a^{mn}$.")
    return N(r, "Calcule $%d \\times 10^{-%d}$." % (a, 1), a / 10, "Multiplier par $10^{-1}$ = diviser par $10$.")


reg(S4, "Puissance", [("Puissances (exposants entiers relatifs)", paliers(pu4), grille(list(range(11)), 5))])


# ---------------------------------------------------------------- Calcul sur les expressions algébriques
def ex(r, p):
    a, b, c, d = ri(r, 1, 9), ri(r, 1, 9), ri(r, 1, 9), ri(r, 1, 9)
    sg = lambda v: ("+ %d" % v) if v > 0 else ("- %d" % -v)
    if p == 0:
        return T(r, "Développe $(x + %d)(x + %d)$." % (a, b), M("x^{2} + %dx + %d" % (a + b, a * b)), [M("x^{2} + %d" % (a * b)), M("x^{2} + %dx + %d" % (a * b, a + b)), M("2x + %d" % (a + b))], "$x^2+(a+b)x+ab$.")
    if p == 1:
        return T(r, "Développe $(x - %d)(x + %d)$ (avec $%d\\ne%d$)." % (a, b, a, b), M("x^{2} %s x - %d" % (("+ %dx" % (b - a)) if b - a > 0 else ("- %dx" % (a - b)) if a != b else "+ 0", a * b)).replace("x^{2} + 0 x", "x^{2}") if a != b else M("x^{2} - %d" % (a * a)), [M("x^{2} - %d" % (a * b)), M("x^{2} + %dx - %d" % (a + b, a * b)), M("x^{2} - %dx + %d" % (a + b, a * b))], "On développe terme à terme.") if a != b else \
            T(r, "Développe $(x - %d)(x + %d)$." % (a, a), M("x^{2} - %d" % (a * a)), [M("x^{2} + %d" % (a * a)), M("x^{2} - %dx" % (a * a)), M("x^{2} - %d" % (2 * a))], "$(x-a)(x+a)=x^2-a^2$.")
    if p == 2:
        return T(r, "Développe $(%dx + %d)(x + %d)$." % (a, b, c), M("%dx^{2} + %dx + %d" % (a, a * c + b, b * c)), [M("%dx^{2} + %d" % (a, b * c)), M("%dx^{2} + %dx + %d" % (a, a * c, b * c)), M("%dx^{2} + %dx + %d" % (a, a + b + c, b * c))], "Double distributivité.")
    if p == 3:
        return Nn(r, "Calcule la valeur de $%dx^{2} %s$ pour $x=%d$." % (a, sg(b), c), a * c * c + b, "On remplace $x$ puis on calcule : $%d\\times%d + %d$." % (a, c * c, b))
    if p == 4:
        return T(r, "Réduis $%dx + %d - %dx + %d$ (avec $%d>%d$)." % (a + b, c, b, d, a + b, b), M("%dx + %d" % (a, c + d)), [M("%dx + %d" % (a + 2 * b, c + d)), M("%dx" % (a + c + d)), M("%dx + %d" % (a, c - d))], "On regroupe les $x$ puis les constantes.")
    if p == 5:
        return T(r, "Factorise $%dx + %d$." % (a * b, a * c), M("%d(%dx + %d)" % (a, b, c)), [M("%d(%dx + %d)" % (b, a, c)), M("%dx(%d + %d)" % (a, b, c)), M("%d(x + %d)" % (a, c))], "Facteur commun $%d$." % a)
    if p == 6:
        return T(r, "Factorise $x^{2} + %dx$." % a, M("x(x + %d)" % a), [M("x^{2}(x + %d)" % a), M("%d(x + 1)" % a), M("x(x^{2} + %d)" % a)], "Facteur commun $x$.")
    if p == 7:
        return Nn(r, "Calcule $(%d - %d)(%d + %d)$." % (a + b, b, c, d), a * (c + d), "$%d\\times%d$." % (a, c + d))
    if p == 8:
        return N(r, "Combien de termes a l'expression $%dx^{2} + %dx + %d$ ?" % (a, b, c), 3, "$%dx^2$, $%dx$ et $%d$." % (a, b, c))
    if p == 9:
        return N(r, "Quel est le degré du monôme $%dx^{%d}$ ?" % (a, b), b, "Le degré est l'exposant de $x$.")
    if p == 10:
        return T(r, "Développe $%d(%dx - %d)$." % (a, b, c), M("%dx - %d" % (a * b, a * c)), [M("%dx - %d" % (a * b, c)), M("%dx + %d" % (a * b, a * c)), M("%dx - %d" % (a + b, a * c))], "$k(a-b)=ka-kb$.")
    return T(r, "Développe $x(x + %d) + %d$." % (a, b), M("x^{2} + %dx + %d" % (a, b)), [M("x^{2} + %d" % (a + b)), M("2x + %d" % (a + b)), M("x^{2} + %dx" % (a + b))], "$x\\times x+x\\times%d+%d$." % (a, b))


reg(S4, "Calcul sur les expressions algébriques", [("Expressions algébriques", paliers(ex), grille(list(range(12)), 5))])


# ---------------------------------------------------------------- Équation, intervalle et inéquation
def eqi(r, p):
    a, b, x, c = ri(r, 2, 9 * r.fd), ri(r, 1, 15 * r.fd), ri(r, -9, 9), ri(r, 1, 9)
    if p == 0:
        return Nn(r, "Résous $%dx + %d = %d$." % (a, b, a * x + b), x, "$%dx=%d$ donc $x=%d$." % (a, a * x, x))
    if p == 1:
        return Nn(r, "Résous $%dx - %d = %dx + %d$ (avec $%d\\neq%d$)." % (a + c, b, c, b + a * x, a + c, c), x + (2 * b - b - b) * 0 + 0, "") if False else \
            Nn(r, "Résous $%dx - %d = %dx + %d$." % (a + c, b, c, a * x + b + b), x + (0), "$%dx=%d$ donc $x=%d$." % (a, a * x + 2 * b, x + 2 * b / a)) if False else \
            (lambda xx: Nn(r, "Résous $%dx + %d = %dx + %d$." % (a + c, b, c, b + a * xx), xx, "On regroupe : $%dx=%d$ donc $x=%d$." % (a, a * xx, xx)))(x)
    if p == 2:
        return Nn(r, "Résous $%d(x + %d) = %d$." % (a, c, a * (x + c)), x, "On divise par $%d$ : $x+%d=%d$." % (a, c, x + c))
    if p == 3:
        borne = Fraction(b, a)
        return T(r, "Résous $%dx > %d$." % (a, b), M("x > %s" % fmt(borne)), [M("x < %s" % fmt(borne)), M("x > %s" % fmt(-borne)), M("x < %s" % fmt(-borne))], "On divise par $%d>0$ : le sens est conservé." % a)
    if p == 4:
        borne = Fraction(b, a)
        return T(r, "Résous $-%dx \\le %d$." % (a, b), M("x \\ge %s" % fmt(-borne)), [M("x \\le %s" % fmt(-borne)), M("x \\ge %s" % fmt(borne)), M("x \\le %s" % fmt(borne))], "On divise par un nombre négatif : on change le sens.")
    if p == 5:
        return T(r, "Résous $x + %d < %d$." % (b, a + b + x), M("x < %d" % (a + x)), [M("x > %d" % (a + x)), M("x < %d" % (a + b + x + b)), M("x > %d" % (a + b + x - b))], "On soustrait $%d$ aux deux membres." % b)
    if p == 6:
        m, n = sorted([ri(r, -9, 3), ri(r, 4, 12)])
        v = ri(r, m - 3, n + 3)
        return YN(r, "Le nombre $%d$ appartient-il à l'intervalle $[%d\\,;\\,%d]$ ?" % (v, m, n), m <= v <= n, "On vérifie $%d\\le%d\\le%d$." % (m, v, n))
    if p == 7:
        m, n = sorted([ri(r, -9, 3), ri(r, 4, 12)])
        return T(r, "Écris l'inégalité $%d < x \\le %d$ sous forme d'intervalle." % (m, n), M("]%d\\,;\\,%d]" % (m, n)), [M("[%d\\,;\\,%d]" % (m, n)), M("]%d\\,;\\,%d[" % (m, n)), M("[%d\\,;\\,%d[" % (m, n))], "Crochet ouvert pour une borne exclue, fermé pour une borne incluse.")
    if p == 8:
        return Nn(r, "Un nombre multiplié par $%d$ puis diminué de $%d$ donne $%d$. Quel est ce nombre ?" % (a, b, a * x - b), x, "$%dx-%d=%d$." % (a, b, a * x - b))
    if p == 9:
        n = ri(r, 5, 30)
        return N(r, "Un entier $n$ vérifie $n + %d = %d$. Quelle est la valeur de $n$ ?" % (a, n + a), n, "$n=%d-%d$." % (n + a, a))
    if p == 10:
        return N(r, "Quel est le plus petit entier $x$ vérifiant $x > %d$ ?" % x, x + 1, "L'entier qui suit $%d$." % x) if True else None
    return N(r, "Combien d'entiers $x$ vérifient $%d \\le x \\le %d$ ?" % (x, x + c + 3), c + 4, "De $%d$ à $%d$ : $%d$ entiers." % (x, x + c + 3, c + 4))


reg(S4, "Equation, Intervalle et Inéquation", [("Équations, intervalles, inéquations", paliers(eqi), grille(list(range(12)), 5))])


# ---------------------------------------------------------------- Proportionnalité (4ème)
def pr4(r, p):
    v, t = ri(r, 2, 12 * r.fd) * 5, ri(r, 2, 9)
    if p == 0:
        return N(r, "Un cycliste roule à $%d$ km/h pendant $%d$ h. Quelle distance parcourt-il ?" % (v, t), v * t, "$d=v\\times t$.", "km")
    if p == 1:
        return N(r, "Une voiture parcourt $%d$ km en $%d$ h à vitesse constante. Quelle est sa vitesse ?" % (v * t, t), v, "$v=\\frac dt$.", "km/h")
    if p == 2:
        return N(r, "Un train roule à $%d$ km/h. Combien de temps met-il pour parcourir $%d$ km ?" % (v, v * t), t, "$t=\\frac dv$.", "h")
    if p == 3:
        return N(r, "Convertis $%d$ km/h en m/s (arrondi au dixième si besoin)." % (v if v % 18 == 0 else 36), round((v if v % 18 == 0 else 36) / 3.6, 1), "$1$ km/h $=\\frac{1}{3{,}6}$ m/s.", "m/s")
    if p == 4:
        return N(r, "Partage $%d$ F en deux parts proportionnelles à $2$ et $3$. Quelle est la plus grande part ?" % (v * 5), v * 3, "Une unité vaut $%d\\div5=%d$ ; la plus grande part est $3$ unités." % (v * 5, v), "F")
    if p == 5:
        return N(r, "Partage $%d$ F en deux parts proportionnelles à $1$ et $4$. Quelle est la plus petite part ?" % (v * 5), v, "Une unité $=%d\\div5$." % (v * 5), "F")
    if p == 6:
        return N(r, "Un robinet débite $%d$ L en $%d$ min. Quel est son débit en L/min ?" % (v * t, t), v, "$\\frac{%d}{%d}$." % (v * t, t), "L/min")
    if p == 7:
        return N(r, "$%d$ ouvriers font un travail en $%d$ jours. Combien de jours pour $%d$ ouvriers (même rythme, grandeurs inversement proportionnelles) ?" % (t * 2, 6, t), 12, "Le produit ouvriers $\\times$ jours est constant : $%d\\times6\\div%d$." % (t * 2, t), "jours") if False else \
            N(r, "Un travail demande $%d$ ouvriers pendant $12$ jours. Avec $%d$ ouvriers (inversement proportionnel), combien de jours ?" % (6, 12), 6, "$6\\times12=72$ donc $72\\div12$.", "jours")
    return N(r, "Un prix passe de $%d$ F à $%d$ F. Quelle est l'augmentation en pourcentage ?" % (100 * t, 100 * t + 10 * t), 10, "$\\frac{%d}{%d}\\times100$." % (10 * t, 100 * t), "%")


reg(S4, "Proportionnalité", [
    ("Grandeurs proportionnelles", paliers(pr4), grille(list(range(9)), 4)),
    ("Problèmes (rappels)", paliers(pr_prix), grille(list(range(6)), 2)),
    ("Pourcentages", paliers(po_pct), grille(list(range(6)), 2)),
    ("Échelles", paliers(po_ech), grille(list(range(6)), 1)),
])


# ---------------------------------------------------------------- Statistique
def donnees(r, n, m=20):
    d = [ri(r, 1, m) for _ in range(n)]
    return d


def st(r, p):
    n = ri(r, 5, 9)
    d = donnees(r, n, 10 + 5 * r.fd)
    s = sum(d)
    while s % n:
        d[0] += 1
        s += 1
    lst = ";\\ ".join(map(str, d))
    sd = sorted(d)
    mid = sd[n // 2] if n % 2 else Fraction(sd[n // 2 - 1] + sd[n // 2], 2)
    if p == 0:
        return N(r, "Calcule la moyenne de la série : $%s$." % lst, s // n, "Somme $%d$ divisée par l'effectif $%d$." % (s, n))
    if p == 1:
        return N(r, "Quelle est l'étendue de la série : $%s$ ?" % lst, max(d) - min(d), "$%d-%d$." % (max(d), min(d)))
    if p == 2:
        return N(r, "Quelle est la médiane de la série : $%s$ ?" % lst, float(mid) if isinstance(mid, Fraction) and mid.denominator != 1 else int(mid), "On range : $%s$ ; valeur centrale : $%s$." % (";\\ ".join(map(str, sd)), fmt(mid)))
    if p == 3:
        c = collections_mode(d)
        if c is None:
            return N(r, "Quelle est la valeur maximale de : $%s$ ?" % lst, max(d), "La plus grande valeur.")
        return N(r, "Quel est le mode de la série : $%s$ ?" % lst, c, "Valeur la plus fréquente.")
    if p == 4:
        x = ri(r, 1, 20)
        return N(r, "La moyenne de $%d$ notes est $%d$. Quelle est la somme des notes ?" % (n, x), n * x, "Somme $=$ moyenne $\\times$ effectif.")
    if p == 5:
        ef = [ri(r, 1, 8) for _ in range(4)]
        v = [ri(r, 1, 20) for _ in range(4)]
        if len(set(v)) < 4:
            v = [2, 5, 8, 12]
        tot = sum(ef)
        return N(r, "Effectif total d'une série dont les effectifs sont $%s$ ?" % ";\\ ".join(map(str, ef)), tot, "On additionne les effectifs.")
    if p == 6:
        ef = [ri(r, 1, 8) for _ in range(4)]
        tot = sum(ef)
        k = ri(r, 0, 3)
        return N(r, "Effectifs : $%s$ (total $%d$). Quelle est la fréquence en %% de la 1ère valeur (effectif $%d$) ? (arrondi à $0{,}1$)" % (";\\ ".join(map(str, ef)), tot, ef[0]), round(100 * ef[0] / tot, 1), "$\\frac{%d}{%d}\\times100$." % (ef[0], tot), "%")
    if p == 7:
        return N(r, "Un élève a eu $%d$, $%d$ et $%d$. Quelle note doit-il avoir à la 4ème évaluation pour avoir $%d$ de moyenne ?" % (d[0], d[1], d[2], 10 + 0), 40 - d[0] - d[1] - d[2], "Somme voulue $4\\times10=40$.", "")
    return N(r, "Combien y a-t-il de valeurs dans la série : $%s$ ?" % lst, n, "On compte les valeurs.")


def collections_mode(d):
    from collections import Counter
    c = Counter(d).most_common()
    return c[0][0] if len(c) == 1 or c[0][1] > c[1][1] else None


reg(S4, "Statistique", [("Statistiques", paliers(st), grille(list(range(9)), 6))])


# ---------------------------------------------------------------- Repérage (4ème)
def rp4(r, p):
    a, b, c = r.choice(TRIPLES)
    x, y = ri(r, -9, 9), ri(r, -9, 9)
    k = ri(r, 1, 3)
    a, b, c = a * k, b * k, c * k
    if p == 0:
        return N(r, "Dans un repère orthonormé, $A(%d\\,;\\,%d)$ et $B(%d\\,;\\,%d)$. Calcule $AB$." % (x, y, x + a, y + b), c, "$AB=\\sqrt{(%d)^2+(%d)^2}=\\sqrt{%d}=%d$." % (a, b, c * c, c))
    if p == 1:
        return Nn(r, "Milieu de $A(%d\\,;\\,%d)$ et $B(%d\\,;\\,%d)$ : abscisse ?" % (2 * x, y, 2 * x + 4, y + 2), 2 * x + 2, "$\\frac{x_A+x_B}{2}$.")
    if p == 2:
        return Nn(r, "Milieu de $A(%d\\,;\\,%d)$ et $B(%d\\,;\\,%d)$ : ordonnée ?" % (x, 2 * y, x + 2, 2 * y + 6), 2 * y + 3, "$\\frac{y_A+y_B}{2}$.")
    if p == 3:
        return Nn(r, "M$(%d\\,;\\,%d)$ est le milieu de $[AB]$ avec $A(%d\\,;\\,%d)$. Abscisse de B ?" % (x, y, x - 3, y + 1), x + 3, "$x_B=2x_M-x_A$.")
    if p == 4:
        return N(r, "A$(%d\\,;\\,0)$ et B$(0\\,;\\,%d)$ : calcule $AB$." % (a, b), c, "$\\sqrt{%d^2+%d^2}$." % (a, b))
    if p == 5:
        return N(r, "L'origine O et $A(%d\\,;\\,%d)$ : calcule $OA$." % (a, b), c, "$OA=\\sqrt{%d^2+%d^2}$." % (a, b))
    if p == 6:
        return YN(r, "Le point $A(%d\\,;\\,%d)$ est-il sur l'axe des ordonnées ?" % (x, y), x == 0, "Sur l'axe des ordonnées l'abscisse vaut $0$.")
    if p == 7:
        return N(r, "ABCD est un rectangle de sommets $A(0\\,;\\,0)$, $B(%d\\,;\\,0)$, $D(0\\,;\\,%d)$. Calcule son aire." % (a, b), a * b, "$L\\times l$.", "")
    return N(r, "Le triangle $O A B$ avec $O(0;0)$, $A(%d\\,;\\,0)$, $B(0\\,;\\,%d)$ a pour aire :" % (a, b), a * b / 2, "$\\frac{a\\times b}{2}$.")


reg(S4, "Repérage", [("Repérage dans le plan", paliers(rp4), grille(list(range(9)), 6))])


# ---------------------------------------------------------------- Sphère et boule
def sb(r, p):
    R = ri(r, 1, 6 * r.fd) * 3
    if p == 0:
        return T(r, "Aire d'une sphère de rayon $%d$ cm (en fonction de $\\pi$) :" % R, M("%d\\pi\\ \\text{cm}^2" % (4 * R * R)), [M("%d\\pi\\ \\text{cm}^2" % (R * R)), M("%d\\pi\\ \\text{cm}^2" % (2 * R * R)), M("%d\\pi\\ \\text{cm}^2" % (4 * R * R * R // 3))], "$A=4\\pi R^2$.")
    if p == 1:
        return T(r, "Volume d'une boule de rayon $%d$ cm (en fonction de $\\pi$) :" % R, M("%s\\pi\\ \\text{cm}^3" % fmt(Fraction(4 * R ** 3, 3))), [M("%d\\pi\\ \\text{cm}^3" % (4 * R * R)), M("%s\\pi\\ \\text{cm}^3" % fmt(Fraction(2 * R ** 3, 3))), M("%d\\pi\\ \\text{cm}^3" % (R ** 3))], "$V=\\frac43\\pi R^3$.")
    if p == 2:
        return N(r, "Aire d'une sphère de rayon $%d$ cm ($\\pi\\approx3{,}14$)." % R, round(4 * PI * R * R, 2), "$4\\pi R^2$.", "cm²")
    if p == 3:
        return N(r, "Volume d'une boule de rayon $%d$ cm ($\\pi\\approx3{,}14$)." % R, round(4 / 3 * PI * R ** 3, 2), "$\\frac43\\pi R^3$.", "cm³")
    if p == 4:
        return N(r, "Quel est le diamètre d'une sphère de rayon $%d$ cm ?" % R, 2 * R, "$2R$.", "cm")
    if p == 5:
        return N(r, "Une sphère a un diamètre de $%d$ cm. Quel est son rayon ?" % (2 * R), R, "$R=d\\div2$.", "cm")
    if p == 6:
        return T(r, "Une boule de rayon $%d$ cm a pour volume $\\frac{4}{3}\\pi R^3$. En multipliant son rayon par $2$, son volume est multiplié par…" % R, "8", ["2", "4", "16"], "$(2R)^3=8R^3$.")
    return T(r, "En multipliant le rayon d'une sphère par $3$, son aire est multipliée par…", "9", ["3", "6", "27"], "$(3R)^2=9R^2$.")


reg(S4, "Sphère et boule", [("Sphère et boule", paliers(sb), grille(list(range(8)), 7))])


# ---------------------------------------------------------------- Polygone régulier
def pr_(r, p):
    n = r.choice([3, 4, 5, 6, 8, 9, 10, 12])
    c = ri(r, 2, 15 * r.fd)
    if p == 0:
        return N(r, "Quel est l'angle au centre d'un polygone régulier à $%d$ côtés ?" % n, round(360 / n, 2), "$\\frac{360}{n}$.", "°")
    if p == 1:
        return N(r, "Quel est l'angle intérieur d'un polygone régulier à $%d$ côtés ?" % n, round((n - 2) * 180 / n, 2), "$\\frac{(n-2)\\times180}{n}$.", "°")
    if p == 2:
        return N(r, "Quel est le périmètre d'un polygone régulier à $%d$ côtés de $%d$ cm ?" % (n, c), n * c, "$n\\times c$.", "cm")
    if p == 3:
        return N(r, "Combien de diagonales possède un polygone régulier à $%d$ côtés ?" % n, n * (n - 3) // 2, "$\\frac{n(n-3)}{2}$.")
    if p == 4:
        return N(r, "Un hexagone régulier est inscrit dans un cercle de rayon $%d$ cm. Quel est son côté ?" % c, c, "Le côté de l'hexagone régulier est égal au rayon.", "cm")
    if p == 5:
        return N(r, "Un polygone régulier a un périmètre de $%d$ cm et $%d$ côtés. Combien mesure un côté ?" % (n * c, n), c, "$P\\div n$.", "cm")
    if p == 6:
        return N(r, "L'aire d'un polygone régulier se calcule par $\\frac{P\\times a}{2}$ ($a$ = apothème). Calcule-la pour $P=%d$ cm et $a=%d$ cm." % (2 * n * c, c), n * c * c, "$\\frac{%d\\times%d}{2}$." % (2 * n * c, c), "cm²")
    return N(r, "Un polygone régulier a un angle au centre de $%d^\\circ$. Combien a-t-il de côtés ?" % (360 // n), n, "$n=\\frac{360}{\\text{angle au centre}}$.")


reg(S4, "Polygone régulier", [("Polygone régulier", paliers(pr_), grille(list(range(8)), 7))])


# ---------------------------------------------------------------- Pyramide et cône de révolution
def pc(r, p):
    a, b, c = r.choice(TRIPLES[:6])
    R, h = (a, b)
    h3 = ri(r, 1, 5 * r.fd) * 3
    B = ri(r, 2, 9 * r.fd)
    if p == 0:
        return T(r, "Volume d'un cône de rayon $%d$ cm et de hauteur $%d$ cm (en fonction de $\\pi$) :" % (R * 3, h), M("%s\\pi\\ \\text{cm}^3" % fmt(Fraction(R * R * 9 * h, 3))), [M("%d\\pi\\ \\text{cm}^3" % (R * R * 9 * h)), M("%d\\pi\\ \\text{cm}^3" % (R * 3 * h)), M("%d\\pi\\ \\text{cm}^3" % (R * R * h))], "$V=\\frac13\\pi R^2h$.")
    if p == 1:
        return N(r, "Un cône a pour rayon de base $%d$ cm et pour hauteur $%d$ cm. Calcule sa génératrice." % (a, b), c, "$g=\\sqrt{R^2+h^2}=\\sqrt{%d}=%d$." % (c * c, c), "cm")
    if p == 2:
        return N(r, "Un cône a une génératrice de $%d$ cm et un rayon de base de $%d$ cm. Calcule sa hauteur." % (c, a), b, "$h=\\sqrt{g^2-R^2}$.", "cm")
    if p == 3:
        return T(r, "Aire latérale d'un cône de rayon $%d$ cm et de génératrice $%d$ cm (en fonction de $\\pi$) :" % (a, c), M("%d\\pi\\ \\text{cm}^2" % (a * c)), [M("%d\\pi\\ \\text{cm}^2" % (a * b)), M("%d\\pi\\ \\text{cm}^2" % (2 * a * c)), M("%d\\pi\\ \\text{cm}^2" % (a * a))], "$A_{lat}=\\pi Rg$.")
    if p == 4:
        return N(r, "Volume d'une pyramide de base d'aire $%d$ cm² et de hauteur $%d$ cm." % (B, h3), B * h3 // 3, "$V=\\frac{B\\times h}{3}$.", "cm³")
    if p == 5:
        return N(r, "Une pyramide a un volume de $%d$ cm³ et une base d'aire $%d$ cm². Quelle est sa hauteur ?" % (B * h3 // 3, B), h3, "$h=\\frac{3V}{B}$.", "cm")
    if p == 6:
        return N(r, "Quel est le volume d'une pyramide à base carrée de côté $%d$ cm et de hauteur $%d$ cm ?" % (3 * a, h), (3 * a) ** 2 * h // 3, "$\\frac{c^2\\times h}{3}$.", "cm³")
    if p == 7:
        return N(r, "Combien de faces possède une pyramide dont la base a $%d$ côtés ?" % (a % 5 + 3), a % 5 + 4, "$n$ faces latérales $+\\ 1$ base.")
    return N(r, "Un cône de révolution a pour base un disque de rayon $%d$ cm. Quelle est l'aire de sa base ($\\pi\\approx3{,}14$) ?" % R, round(PI * R * R, 2), "$\\pi R^2$.", "cm²")


reg(S4, "Pyramide et cône de révolution", [("Pyramide et cône", paliers(pc), grille(list(range(9)), 6))])
