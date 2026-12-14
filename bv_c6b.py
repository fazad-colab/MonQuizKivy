# -*- coding: utf-8 -*-
"""6ème (suite) : angles, fractions, triangles, calculs, cercle, relatifs, symétries, littéral, proportionnalité, solides, %."""
from bv_core import *
from bv_c6 import reg, S6, C5, C4, C3

DEG = "^\\circ"


# =============================================================== LES ANGLES
def ang_type(r, p):
    m = p
    nom = "nul" if m == 0 else "aigu" if m < 90 else "droit" if m == 90 else "obtus" if m < 180 else "plat" if m == 180 else "rentrant"
    return T(r, "Un angle mesure $%d%s$. Quelle est sa nature ?" % (m, DEG), nom, [x for x in ("aigu", "droit", "obtus", "plat", "nul", "rentrant") if x != nom][:3],
             "Aigu : $<90$ ; droit : $=90$ ; obtus : entre $90$ et $180$ ; plat : $=180$.")


def ang_comp(r, t):
    x = ri(r, 5, 85)
    if t == 0:
        return N(r, "Deux angles sont complémentaires. L'un mesure $%d%s$. Combien mesure l'autre ?" % (x, DEG), 90 - x, "Complémentaires : somme $=90%s$. $90 - %d = %d$." % (DEG, x, 90 - x), "°")
    y = ri(r, 5, 175)
    if t == 1:
        return N(r, "Deux angles sont supplémentaires. L'un mesure $%d%s$. Combien mesure l'autre ?" % (y, DEG), 180 - y, "Supplémentaires : somme $=180%s$." % DEG, "°")
    if t == 2:
        b = ri(r, 5, 80)
        return N(r, "Les angles adjacents $\\widehat{AOB}=%d%s$ et $\\widehat{BOC}=%d%s$ forment $\\widehat{AOC}$. Calcule sa mesure." % (x, DEG, b, DEG), x + b, "On additionne : $%d + %d$." % (x, b), "°")
    if t == 3:
        return N(r, "La bissectrice d'un angle de $%d%s$ le partage en deux angles égaux. Combien mesure chacun ?" % (2 * x, DEG), x, "$%d \\div 2 = %d$." % (2 * x, x), "°")
    if t == 4:
        return N(r, "Un angle plat est partagé en deux angles dont l'un mesure $%d%s$. Combien mesure l'autre ?" % (y, DEG), 180 - y, "$180 - %d$." % y, "°")
    return N(r, "Un angle droit est partagé en deux angles dont l'un mesure $%d%s$. Combien mesure l'autre ?" % (x, DEG), 90 - x, "$90 - %d$." % x, "°")


ANG_STAT = [
    ("Combien mesure un angle droit ?", "$90^\\circ$", ["$180^\\circ$", "$45^\\circ$", "$60^\\circ$"], "Un angle droit mesure $90^\\circ$."),
    ("Combien mesure un angle plat ?", "$180^\\circ$", ["$90^\\circ$", "$360^\\circ$", "$100^\\circ$"], "Un angle plat mesure $180^\\circ$."),
    ("Quel instrument sert à mesurer un angle ?", "le rapporteur", ["la règle graduée", "le compas", "l'équerre seule"], "On mesure un angle avec un rapporteur."),
    ("Quel instrument permet de tracer un angle droit ?", "l'équerre", ["le compas", "la règle", "le rapporteur gradué en cm"], "L'équerre possède un angle droit."),
    ("Un angle aigu est…", "plus petit qu'un angle droit", ["plus grand qu'un angle droit", "égal à un angle plat", "toujours nul"], "Aigu : mesure comprise entre $0$ et $90^\\circ$."),
    ("Un angle obtus est…", "compris entre $90^\\circ$ et $180^\\circ$", ["inférieur à $90^\\circ$", "égal à $180^\\circ$", "supérieur à $180^\\circ$"], "Obtus : entre l'angle droit et l'angle plat."),
    ("Une bissectrice est…", "la demi-droite qui partage un angle en deux angles égaux", ["une droite perpendiculaire à un côté", "un segment joignant deux sommets", "la droite parallèle à un côté"], "Définition de la bissectrice."),
    ("Le sommet de l'angle $\\widehat{ABC}$ est…", "B", ["A", "C", "le milieu de $[AC]$"], "Dans $\\widehat{ABC}$, la lettre du milieu est le sommet."),
]
def ang_horloge(r, h):
    a = (30 * h) % 360
    m = min(a, 360 - a)
    return N(r, "À %d heures pile, quel est l'angle (le plus petit) formé par les deux aiguilles d'une horloge ?" % h, m, "Chaque heure vaut $30%s$ : $%d \\times 30 = %d$, on garde le plus petit angle." % (DEG, h, a), "°")


reg(S6, "Les angles", [
    ("Nature d'un angle", ang_type, [0, 20, 45, 60, 89, 90, 91, 120, 135, 150, 179, 180, 200, 270]),
    ("Calculs d'angles", paliers(ang_comp), grille(list(range(6)), 3)),
    ("Angles d'une horloge", ang_horloge, list(range(1, 13))),
    ("Connaissances sur les angles", lambda r, q: T(r, *q), ANG_STAT),
])


# =============================================================== FRACTION (6ème)
def fr_lect(r, p):
    n = ri(r, 3, 12)
    k = ri(r, 1, n - 1)
    return N(r, "Une pizza est coupée en $%d$ parts égales. On en mange $%d$. Quelle fraction a-t-on mangée ?" % (n, k), Fraction(k, n), "On en mange $%d$ sur $%d$ : $\\frac{%d}{%d}$." % (k, n, k, n)) if p == 0 else \
        N(r, "Quelle fraction de la pizza reste-t-il si on a mangé $\\frac{%d}{%d}$ ?" % (k, n), Fraction(n - k, n), "$1 - \\frac{%d}{%d} = \\frac{%d}{%d}$." % (k, n, n - k, n))


def fr_part(r, p):
    d = ri(r, 2, 9)
    n = ri(r, 1, d - 1)
    q = d * ri(r, 2, 12 * r.fd)
    return N(r, "Calcule $\\frac{%d}{%d}$ de $%d$." % (n, d, q), q // d * n, "$%d \\div %d \\times %d = %d$." % (q, d, n, q // d * n))


def fr_somme(r, p):
    d = ri(r, 3, 15)
    a = ri(r, 1, d - 2)
    b = ri(r, 1, d - a - 1) if d - a - 1 >= 1 else 1
    if p % 2 == 0:
        return N(r, "Calcule $\\frac{%d}{%d} + \\frac{%d}{%d}$." % (a, d, b, d), Fraction(a + b, d) if (a + b) % d else Fraction(a + b, d), "Même dénominateur : on additionne les numérateurs : $\\frac{%d}{%d}$ (à simplifier)." % (a + b, d))
    a, b = max(a, b), min(a, b)
    return N(r, "Calcule $\\frac{%d}{%d} - \\frac{%d}{%d}$." % (a, d, b, d), Fraction(a - b, d), "Même dénominateur : on soustrait les numérateurs : $\\frac{%d}{%d}$ (à simplifier)." % (a - b, d))


def fr_egal(r, p):
    d = ri(r, 2, 9)
    n = ri(r, 1, d - 1)
    k = ri(r, 2, 9)
    return N(r, "Complète : $\\frac{%d}{%d} = \\frac{?}{%d}$." % (n, d, d * k), n * k, "On multiplie le dénominateur par $%d$, donc aussi le numérateur : $%d \\times %d$." % (k, n, k)) if p % 2 == 0 else \
        N(r, "Complète : $\\frac{%d}{%d} = \\frac{%d}{?}$." % (n, d, n * k), d * k, "Le numérateur est multiplié par $%d$, donc le dénominateur aussi : $%d \\times %d$." % (k, d, k))


def fr_comp(r, p):
    if p % 2 == 0:
        d = ri(r, 5, 20)
        a, b = r.sample(range(1, d), 2) if d > 3 else (1, 2)
        s = ">" if a > b else "<"
        return T(r, "Compare $\\frac{%d}{%d}$ et $\\frac{%d}{%d}$." % (a, d, b, d), M(s), [M(x) for x in "<>=" if x != s], "Même dénominateur : la plus grande fraction a le plus grand numérateur.")
    n = ri(r, 1, 9)
    a, b = r.sample(range(n + 1, n + 12), 2)
    s = ">" if a < b else "<"
    return T(r, "Compare $\\frac{%d}{%d}$ et $\\frac{%d}{%d}$." % (n, a, n, b), M(s), [M(x) for x in "<>=" if x != s], "Même numérateur : plus le dénominateur est grand, plus la fraction est petite.")


def fr_un(r, p):
    d = ri(r, 3, 12)
    n = ri(r, 1, 2 * d)
    if n == d:
        n += 1
    s = ">" if n > d else "<"
    return T(r, "Compare $\\frac{%d}{%d}$ à $1$." % (n, d), M(s + " 1") if False else M(s), [M(x) for x in "<>=" if x != s], "Si le numérateur dépasse le dénominateur, la fraction dépasse $1$.")


def fr_irr(r, p):
    k = ri(r, 2, 9)
    d = ri(r, 2, 9)
    n = ri(r, 1, d - 1)
    while math.gcd(n, d) != 1:
        n = ri(r, 1, d - 1)
        if d == 2:
            n = 1
    return N(r, "Simplifie $\\frac{%d}{%d}$ au maximum." % (n * k, d * k), Fraction(n, d), "On divise haut et bas par $%d$ : $\\frac{%d}{%d}$." % (k, n, d))


reg(S6, "Fraction", [
    ("Lire une fraction", paliers(fr_lect), grille([0, 1], 4)),
    ("Fraction d'une quantité", paliers(fr_part), grille([0], 8)),
    ("Somme / différence", paliers(fr_somme), grille([0, 1], 5)),
    ("Fractions égales", paliers(fr_egal), grille([0, 1], 5)),
    ("Comparer deux fractions", paliers(fr_comp), grille([0, 1], 4)),
    ("Comparer à 1", paliers(fr_un), grille([0], 4)),
    ("Simplifier", paliers(fr_irr), grille([0], 6)),
])


# =============================================================== TRIANGLES
def tr_angle(r, p):
    a, b = ri(r, 20, 80), ri(r, 20, 80)
    return N(r, "Dans un triangle, deux angles mesurent $%d%s$ et $%d%s$. Combien mesure le troisième ?" % (a, DEG, b, DEG), 180 - a - b, "Somme des angles d'un triangle $=180%s$ : $180 - %d - %d$." % (DEG, a, b), "°")


def tr_isoc(r, p):
    a = ri(r, 20, 80)
    if p == 0:
        return N(r, "Un triangle isocèle a un angle au sommet de $%d%s$. Combien mesure chaque angle à la base ?" % (2 * a, DEG), 90 - a, "$(180 - %d)\\div 2$." % (2 * a), "°")
    if p == 1:
        return N(r, "Dans un triangle isocèle, un angle à la base mesure $%d%s$. Combien mesure l'angle au sommet ?" % (a, DEG), 180 - 2 * a, "$180 - 2 \\times %d$." % a, "°")
    return N(r, "Chaque angle d'un triangle équilatéral mesure…", 60, "$180 \\div 3 = 60$.", "°")


def tr_perim(r, p):
    a, b, c = ri(r, 3, 12 * r.fd), ri(r, 3, 12 * r.fd), ri(r, 3, 12 * r.fd)
    if p == 0:
        return N(r, "Un triangle a pour côtés $%d$ cm, $%d$ cm et $%d$ cm. Quel est son périmètre ?" % (a, b, c), a + b + c, "On additionne les trois côtés.", "cm")
    if p == 1:
        return N(r, "Un triangle équilatéral a un côté de $%d$ cm. Quel est son périmètre ?" % a, 3 * a, "$3 \\times %d$." % a, "cm")
    return N(r, "Un triangle isocèle a deux côtés égaux de $%d$ cm et une base de $%d$ cm. Quel est son périmètre ?" % (a, b), 2 * a + b, "$2 \\times %d + %d$." % (a, b), "cm")


def tr_constr(r, p):
    a, b = sorted([ri(r, 2, 12), ri(r, 2, 12)])
    ok = r.random() < 0.5
    c = ri(r, b - a + 1, a + b - 1) if (ok and b - a + 1 <= a + b - 1) else a + b + ri(r, 0, 4)
    vrai = c < a + b and c > b - a
    return YN(r, "Peut-on construire un triangle de côtés $%d$ cm, $%d$ cm et $%d$ cm ?" % (a, b, c), vrai,
              "Le plus grand côté doit être plus petit que la somme des deux autres : %s." % ("oui" if vrai else "ici ce n'est pas le cas"))


def tr_nat(r, p):
    a = ri(r, 3, 12)
    t = p % 3
    if t == 0:
        return T(r, "Un triangle de côtés $%d$ cm, $%d$ cm, $%d$ cm est…" % (a, a, a), "équilatéral", ["isocèle non équilatéral", "scalène", "rectangle"], "Trois côtés égaux.")
    if t == 1:
        return T(r, "Un triangle de côtés $%d$ cm, $%d$ cm, $%d$ cm est…" % (a, a, a + 1), "isocèle", ["équilatéral", "scalène", "rectangle"], "Exactement deux côtés égaux.")
    return T(r, "Un triangle de côtés $%d$ cm, $%d$ cm, $%d$ cm est…" % (a, a + 1, a + 2), "scalène", ["équilatéral", "isocèle", "rectangle en forcément"], "Trois côtés de longueurs différentes.")


TR_STAT = [
    ("Combien de sommets a un triangle ?", "3", ["2", "4", "5"], "Un triangle a 3 sommets, 3 côtés."),
    ("Dans un triangle rectangle, un angle mesure…", "$90^\\circ$", ["$180^\\circ$", "$60^\\circ$", "$45^\\circ$ forcément"], "Rectangle : un angle droit."),
    ("Un triangle rectangle isocèle a des angles aigus de…", "$45^\\circ$ chacun", ["$60^\\circ$ chacun", "$30^\\circ$ et $60^\\circ$", "$90^\\circ$ chacun"], "$(180-90)\\div2=45$."),
    ("Un triangle peut-il avoir deux angles droits ?", "non", ["oui", "oui, s'il est isocèle", "oui, s'il est équilatéral"], "La somme dépasserait $180^\\circ$."),
    ("Combien de hauteurs possède un triangle ?", "3", ["1", "2", "4"], "Une hauteur issue de chaque sommet."),
    ("Les trois médiatrices d'un triangle sont…", "concourantes", ["parallèles", "confondues", "perpendiculaires entre elles"], "Elles se coupent en un point : le centre du cercle circonscrit."),
    ("Un triangle équilatéral a combien d'axes de symétrie ?", "3", ["1", "2", "0"], "Un axe par sommet."),
    ("Un triangle isocèle a combien d'axe(s) de symétrie ?", "1", ["2", "3", "0"], "L'axe est la médiatrice de la base."),
]
def tr_rect(r, p):
    a = ri(r, 10, 80)
    return N(r, "Un triangle est rectangle. Un de ses angles aigus mesure $%d%s$. Combien mesure l'autre ?" % (a, DEG), 90 - a, "Dans un triangle rectangle les angles aigus sont complémentaires : $90 - %d$." % a, "°")


reg(S6, "Triangles", [
    ("Triangle rectangle : angles aigus", paliers(tr_rect), grille([0], 3)),
    ("Somme des angles", paliers(tr_angle), grille([0], 8)),
    ("Triangle isocèle / équilatéral", paliers(tr_isoc), grille([0, 1, 2], 3)),
    ("Périmètre", paliers(tr_perim), grille([0, 1, 2], 3)),
    ("Constructibilité", paliers(tr_constr), grille([0], 8)),
    ("Nature d'un triangle", paliers(tr_nat), grille([0, 1, 2], 2)),
    ("Connaissances", lambda r, q: T(r, *q), TR_STAT),
])


# =============================================================== ORGANISATION DES CALCULS
PAT = ["{a}+{b}*{c}", "({a}+{b})*{c}", "{a}*{b}-{c}", "{a}-{b}*{c}", "{a}+{b}-{c}", "{a}*({b}+{c})", "{a}/{b}+{c}", "{a}-({b}-{c})",
       "{a}*{b}+{c}*{d}", "({a}+{b})/{c}", "{a}+{b}*{c}-{d}", "{a}*{b}/{c}", "{a}-{b}-{c}", "({a}-{b})*({c}+{d})", "{a}*({b}-{c})+{d}"]


def calc_ord(r, pt):
    pat = PAT[pt]
    for _ in range(3000):
        m = 6 + 3 * r.fd
        v = {k: ri(r, 2, m) for k in "abcd"}
        s = pat.format(**v)
        try:
            val = eval(s.replace("/", "//"))
        except ZeroDivisionError:
            continue
        # divisions exactes seulement
        if "/" in pat and any(abs(eval(s.replace("/", "/ 1.0*1*"), {}, {})) % 1 for _ in [0]) if False else False:
            continue
        if "/" in pat:
            if abs(eval(s) - val) > 1e-9:
                continue
        if val < 0 or (not "-" in pat and val > 10 ** 4):
            continue
        tex = pat.format(**v).replace("*", " \\times ").replace("/", " \\div ")
        etapes = "Priorités : parenthèses, puis $\\times$ et $\\div$, puis $+$ et $-$. Résultat : $%d$." % val
        return N(r, "Calcule $%s$." % tex, val, etapes)
    return N(r, "Calcule $2+3\\times4$.", 14, "$3\\times4=12$ puis $2+12$.")


def calc_regle(r, p):
    Q = [("Dans $5 + 4 \\times 3$, quelle opération effectue-t-on en premier ?", "$4 \\times 3$", ["$5 + 4$", "$5 \\times 3$", "aucune"], "La multiplication est prioritaire sur l'addition."),
         ("Dans $(8 - 2) \\times 3$, que calcule-t-on en premier ?", "$8 - 2$", ["$2 \\times 3$", "$8 \\times 3$", "$3$ seul"], "Les parenthèses d'abord."),
         ("Dans $20 - 6 - 3$, que calcule-t-on en premier ?", "$20 - 6$", ["$6 - 3$", "$20 - 3$", "$3$"], "Sans parenthèses, on va de gauche à droite."),
         ("Dans $24 \\div 4 \\times 3$, quel est le résultat ?", "$18$", ["$2$", "$8$", "$72$"], "De gauche à droite : $24\\div4=6$ puis $6\\times3=18$."),
         ("Pour effectuer un calcul sans parenthèses on commence par…", "les multiplications et divisions", ["les additions", "les soustractions", "le dernier nombre"], "$\\times$ et $\\div$ avant $+$ et $-$."),
         ("Laquelle de ces égalités est vraie ?", "$3 + 2 \\times 5 = 13$", ["$3 + 2 \\times 5 = 25$", "$3 + 2 \\times 5 = 15$", "$3 + 2 \\times 5 = 10$"], "$2\\times5=10$ puis $3+10=13$.")]
    return T(r, *Q[p])


def calc_prob(r, p):
    a, b, c = ri(r, 2, 9 * r.fd), ri(r, 2, 9 * r.fd), ri(r, 2, 6)
    if p == 0:
        return N(r, "Un cahier coûte $%d$ F et un stylo $%d$ F. Combien coûtent $%d$ cahiers et $%d$ stylos ?" % (a * 10, b * 10, c, c), (a + b) * 10 * c, "$%d \\times %d + %d \\times %d$." % (c, a * 10, c, b * 10), "F")
    if p == 1:
        return N(r, "Ali a $%d$ billes. Il en gagne $%d$ puis en perd $%d$. Combien en a-t-il ?" % (a * 5, b, c), a * 5 + b - c, "$%d + %d - %d$." % (a * 5, b, c), "")
    return N(r, "Un paquet contient $%d$ gâteaux. On en achète $%d$ paquets et on en mange $%d$. Combien en reste-t-il ?" % (a, c, b), a * c - b if a * c >= b else None, "$%d \\times %d - %d$." % (a, c, b)) if a * c >= b else \
        N(r, "Un paquet contient $%d$ gâteaux. On achète $%d$ paquets. Combien de gâteaux ?" % (a, c), a * c, "$%d \\times %d$." % (a, c))


reg(S6, "Organisation des calculs", [
    ("Priorités opératoires", paliers(calc_ord), grille(list(range(len(PAT))), 3)),
    ("Règles de priorité", lambda r, p: calc_regle(r, p), list(range(6))),
    ("Problèmes en une expression", paliers(calc_prob), grille([0, 1, 2], 3)),
])
