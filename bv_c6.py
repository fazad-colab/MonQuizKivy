# -*- coding: utf-8 -*-
"""Banque de variantes — 6ème (14 chapitres, 50+ variantes chacun)."""
from bv_core import *

C6, C5, C4, C3 = "6ème", "5ème", "4ème", "3ème"
S6 = [C6]


def reg(classes, chap, entrees):
    for titre, fn, params in entrees:
        pour(classes, chap, titre, fn, params)


# =============================================================== ARITHMÉTIQUES (6ème) / ARITHMÉTIQUE (5ème)
def a_div(r, d):
    k = ri(r, 5, 30 * r.fd)
    bon = d * k
    faux = []
    while len(faux) < 3:
        x = d * ri(r, 5, 30 * r.fd) + ri(r, 1, d - 1)
        if x not in faux:
            faux.append(x)
    return T(r, "Lequel de ces nombres est divisible par %s ?" % M(d), M(bon), [M(x) for x in faux],
             "%s $= %d \\times %d$ : c'est un multiple de %s." % (M(bon), d, k, M(d)))


def a_euc(r, p):
    mode, t = p
    b = ri(r, 3, 9 + 4 * t)
    q = ri(r, 4, 15 + 10 * t * r.fd)
    rr = ri(r, 0, b - 1)
    a = b * q + rr
    base = "Division euclidienne de %s par %s : " % (M(a), M(b))
    exp = "%s $= %d \\times %d + %d$ avec $0 \\le %d < %d$." % (M(a), b, q, rr, rr, b)
    if mode == "q":
        return N(r, base + "quel est le quotient ?", q, exp)
    if mode == "r":
        return N(r, base + "quel est le reste ?", rr, exp)
    if mode == "a":
        return N(r, "Dans une division euclidienne, le diviseur est %s, le quotient %s et le reste %s. Quel est le dividende ?" % (M(b), M(q), M(rr)), a, exp)
    return N(r, "Dans une division euclidienne, le dividende est %s, le quotient %s et le reste %s. Quel est le diviseur ?" % (M(a), M(q), M(rr)), b, exp)


def a_prem(r, n):
    v = premier(n)
    div = next((i for i in range(2, n) if n % i == 0), None)
    return YN(r, "Le nombre %s est-il premier ?" % M(n), v,
              ("%s n'a que deux diviseurs : $1$ et lui-même." % M(n)) if v else "%s est divisible par %s : il n'est pas premier." % (M(n), M(div)))


def a_mult(r, k):
    n = ri(r, 3, 12 + 3 * r.fd)
    return N(r, "Quel est le %de multiple non nul de %s ?" % (k, M(n)) if k > 1 else "Quel est le plus petit multiple non nul de %s ?" % M(n), n * k,
             "%s $\\times %d = %d$." % (M(n), k, n * k))


def a_ppdp(r, n):
    d = next(i for i in range(2, n + 1) if n % i == 0)
    return N(r, "Quel est le plus petit diviseur premier de %s ?" % M(n), d, "%s $= %d \\times %d$ ; aucun nombre premier plus petit ne divise %s." % (M(n), d, n // d, M(n)))


def a_ndiv(r, n):
    k = sum(1 for i in range(1, n + 1) if n % i == 0)
    ds = [i for i in range(1, n + 1) if n % i == 0]
    return N(r, "Combien le nombre %s possède-t-il de diviseurs ?" % M(n), k, "Diviseurs de %s : $%s$." % (M(n), ";\\ ".join(map(str, ds))))


def a_fact(r, n):
    f, m, out = 2, n, []
    while m > 1:
        while m % f == 0:
            out.append(f)
            m //= f
        f += 1
    s = " \\times ".join(map(str, out))
    faux = []
    for _ in range(3):
        g = list(out)
        i = r.randrange(len(g))
        g[i] += r.choice([1, 2, -1]) if g[i] > 2 else 1
        faux.append(" \\times ".join(map(str, g)))
    return T(r, "Quelle est la décomposition de %s en produit de facteurs premiers ?" % M(n), M(s), [M(x) for x in faux if x != s],
             "On divise successivement par les nombres premiers : %s $= %s$." % (M(n), s))


ARITH = [
    ("Critères de divisibilité", a_div, [2, 3, 4, 5, 6, 8, 9, 10, 11, 25]),
    ("Division euclidienne", a_euc, [(m, t) for m in ("q", "r", "a", "b") for t in range(3)]),
    ("Nombre premier ?", a_prem, [13, 21, 29, 33, 37, 49, 51, 57, 61, 77, 83, 87, 91, 97, 111, 119, 127, 143]),
    ("Multiples", a_mult, list(range(2, 12))),
    ("Plus petit diviseur premier", a_ppdp, [49, 77, 91, 119, 133, 143, 169, 187, 221, 247]),
    ("Nombre de diviseurs", a_ndiv, [6, 8, 10, 12, 15, 18, 20, 24, 28, 30]),
]
ARITH5 = ARITH + [("Décomposition en facteurs premiers", a_fact, [12, 18, 20, 24, 30, 36, 45, 48, 60, 72, 84, 90, 100, 108, 126, 144])]
reg(S6, "Arithmétiques", ARITH)
reg([C5], "Arithmétique", ARITH5)


# =============================================================== DROITES ET SEGMENTS
def d_milieu(r, t):
    L = r.choice([8, 10, 12, 14, 16, 18, 20, 24, 30, 36, 40, 50]) * r.fd
    if t == 0:
        return N(r, "M est le milieu de $[AB]$ et $AB = %d\\ \\text{cm}$. Combien mesure $AM$ ?" % L, L // 2, "$AM = AB \\div 2 = %d \\div 2$." % L, "cm")
    if t == 1:
        return N(r, "M est le milieu de $[AB]$ et $AM = %d\\ \\text{cm}$. Combien mesure $AB$ ?" % (L // 2), L, "$AB = 2 \\times AM = 2 \\times %d$." % (L // 2), "cm")
    if t == 2:
        return N(r, "M est le milieu de $[AB]$ et $MB = %d\\ \\text{cm}$. Combien mesure $AM$ ?" % (L // 2), L // 2, "$AM = MB$ car M est le milieu.", "cm")
    return N(r, "I est le milieu de $[EF]$ avec $EI = %d\\ \\text{cm}$. Quelle est la longueur $EF$ ?" % (L // 2 + 1), L + 2, "$EF = 2 \\times EI$.", "cm")


def d_somme(r, t):
    x, y = ri(r, 3, 20 * r.fd), ri(r, 3, 20 * r.fd)
    if t == 0:
        return N(r, "$M \\in [AB]$, $AM = %d\\ \\text{cm}$ et $MB = %d\\ \\text{cm}$. Calcule $AB$." % (x, y), x + y, "$AB = AM + MB$.", "cm")
    if t == 1:
        return N(r, "$M \\in [AB]$, $AB = %d\\ \\text{cm}$ et $AM = %d\\ \\text{cm}$. Calcule $MB$." % (x + y, x), y, "$MB = AB - AM$.", "cm")
    if t == 2:
        return N(r, "A, B, C sont alignés dans cet ordre, $AB = %d$ et $BC = %d$ (en cm). Calcule $AC$." % (x, y), x + y, "B est entre A et C : $AC = AB + BC$.", "cm")
    return N(r, "A, B, C sont alignés, B entre A et C. $AC = %d\\ \\text{cm}$ et $BC = %d\\ \\text{cm}$. Calcule $AB$." % (x + y, y), x, "$AB = AC - BC$.", "cm")


def d_dist(r, t):
    a, b, c = ri(r, 2, 9 * r.fd), ri(r, 2, 9 * r.fd), ri(r, 2, 9 * r.fd)
    if t == 0:
        return N(r, "Sur une droite graduée, A est en $%d$ et B en $%d$ (graduation en cm). Calcule $AB$." % (a, a + b), b, "$AB = %d - %d$." % (a + b, a), "cm")
    if t == 1:
        return N(r, "A, B, C alignés dans cet ordre : $AB = %d$, $BC = %d$, $CD = %d$ (D après C). Calcule $AD$." % (a, b, c), a + b + c, "On additionne les trois longueurs.", "cm")
    if t == 2:
        return N(r, "Un segment $[AB]$ mesure $%d\\ \\text{cm}$. M est le milieu de $[AB]$ et N le milieu de $[AM]$. Calcule $AN$." % (4 * a), a, "$AM = %d$ puis $AN = %d \\div 2$." % (2 * a, 2 * a), "cm")
    if t == 3:
        return N(r, "Un fil de $%d$ cm est coupé en deux parties dont l'une mesure $%d$ cm. Quelle est la longueur de l'autre ?" % (a + b + c, a + b), c, "On soustrait : $%d - %d$." % (a + b + c, a + b), "cm")
    if t == 4:
        return N(r, "Combien y a-t-il de segments distincts formés avec %d points alignés ?" % (3 + (b % 3)), (3 + (b % 3)) * (2 + (b % 3)) // 2, "Avec $n$ points : $\\frac{n(n-1)}{2}$ segments.")
    return N(r, "Un pas de géant mesure $%d$ dm. Quelle distance en cm font $%d$ pas ?" % (a, b), a * b * 10, "$1$ dm $=10$ cm : $%d \\times %d \\times 10$." % (a, b), "cm")


STAT = [
    ("Deux droites perpendiculaires à une même droite sont…", "parallèles", ["perpendiculaires", "sécantes", "confondues"], "$(d_1)\\perp(d_3)$ et $(d_2)\\perp(d_3)$ donc $(d_1)\\parallel(d_2)$."),
    ("Par deux points distincts, il passe combien de droites ?", "une seule", ["deux", "aucune", "une infinité"], "Deux points distincts déterminent une unique droite."),
    ("Un segment possède…", "deux extrémités", ["aucune extrémité", "une seule extrémité", "trois extrémités"], "Un segment est limité par deux points."),
    ("Une demi-droite possède…", "une seule extrémité (l'origine)", ["deux extrémités", "aucune extrémité", "un milieu"], "Elle commence en un point et continue sans fin."),
    ("Une droite a une longueur…", "infinie (non mesurable)", ["de 10 cm", "égale à celle d'un segment", "nulle"], "La droite n'est limitée dans aucun sens."),
    ("Deux droites parallèles ont combien de points communs (si elles sont distinctes) ?", "aucun", ["un", "deux", "une infinité"], "Distinctes et parallèles : aucun point commun."),
    ("Deux droites sécantes ont combien de point(s) commun(s) ?", "un seul", ["aucun", "deux", "une infinité"], "Sécantes = elles se coupent en un unique point."),
    ("Deux droites parallèles à une même troisième sont…", "parallèles entre elles", ["perpendiculaires", "sécantes", "de longueurs égales"], "Le parallélisme est transitif."),
    ("Si $(d_1)\\parallel(d_2)$ et $(d_3)\\perp(d_1)$ alors…", "$(d_3)\\perp(d_2)$", ["$(d_3)\\parallel(d_2)$", "$(d_3)$ est un segment", "$(d_1)\\perp(d_2)$"], "Une perpendiculaire à l'une de deux parallèles l'est aussi à l'autre."),
    ("Le milieu d'un segment est…", "le point du segment à égale distance des extrémités", ["l'une des extrémités", "un point hors du segment", "toujours à 5 cm"], "Définition du milieu."),
    ("Des points alignés sont des points…", "situés sur une même droite", ["situés sur un même cercle", "toujours équidistants", "du même côté d'un segment"], "Alignés = sur une même droite."),
    ("Le symbole $\\perp$ signifie…", "perpendiculaire", ["parallèle", "égal", "sécant"], "$\\perp$ : perpendiculaire."),
    ("Le symbole $\\parallel$ signifie…", "parallèle", ["perpendiculaire", "sécant", "milieu"], "$\\parallel$ : parallèle."),
    ("Deux droites perpendiculaires forment…", "quatre angles droits", ["quatre angles aigus", "deux angles plats", "un seul angle droit"], "Elles forment 4 angles droits."),
]


def stat(r, q):
    return T(r, q[0], q[1], q[2], q[3])


reg(S6, "Droites et Segments", [
    ("Milieu d'un segment", paliers(d_milieu), grille([0, 1, 2, 3], 3)),
    ("Somme / différence de longueurs", paliers(d_somme), grille([0, 1, 2, 3], 3)),
    ("Propriétés des droites", stat, STAT),
    ("Distances sur une droite", paliers(d_dist), grille(list(range(6)), 3)),
])


# =============================================================== NOMBRES DÉCIMAUX
def dec_pos(r, k):
    # chiffre de rang donné
    n = ri(r, 1000, 99999)
    d = ri(r, 1, 9)
    t = ri(r, 1, 9)
    c = ri(r, 1, 9)
    x = float("%d.%d%d" % (n, d, t))
    noms = {0: ("des dixièmes", 1), 1: ("des centièmes", 2), 2: ("des unités", None), 3: ("des dizaines", None), 4: ("des centaines", None)}
    nom, dig = noms[k]
    s = "%d,%d%d" % (n, d, t)
    ent = str(n)
    if k == 0:
        rep = d
    elif k == 1:
        rep = t
    elif k == 2:
        rep = int(ent[-1])
    elif k == 3:
        rep = int(ent[-2])
    else:
        rep = int(ent[-3])
    return N(r, "Quel est le chiffre %s dans le nombre $%s$ ?" % (nom, s.replace(",", "{,}")), rep, "On lit le rang demandé dans l'écriture décimale.")


def dec_comp(r, t):
    a = round(r.uniform(1, 20 * r.fd), 2)
    b = round(a + r.choice([-1, 1]) * r.choice([0.01, 0.1, 0.5, 1.1]), 2)
    if a == b:
        b = round(a + 0.1, 2)
    p = M(fmt(a) + (r"\ \text{ ... }\ ") + fmt(b))
    sym = ">" if a > b else "<"
    return T(r, "Quel signe place-t-on entre %s et %s ?" % (M(fmt(a)), M(fmt(b))), M(sym), [M(x) for x in "<>=" if x != sym],
             "On compare partie entière puis décimales : %s %s %s." % (M(fmt(a)), M(sym), M(fmt(b))))


def dec_ope(r, k):
    a = round(r.uniform(1, 30 * r.fd), 1)
    b = round(r.uniform(1, 20 * r.fd), 1)
    if k == 0:
        return N(r, "Calcule $%s + %s$." % (fmt(a), fmt(b)), round(a + b, 1), "On aligne les virgules : $%s + %s = %s$." % (fmt(a), fmt(b), fmt(round(a + b, 1))))
    if k == 1:
        a, b = max(a, b), min(a, b)
        return N(r, "Calcule $%s - %s$." % (fmt(a), fmt(b)), round(a - b, 1), "On aligne les virgules : $%s - %s = %s$." % (fmt(a), fmt(b), fmt(round(a - b, 1))))
    if k == 2:
        return N(r, "Calcule $%s \\times 10$." % fmt(a), round(a * 10, 1), "Multiplier par $10$ décale la virgule d'un rang vers la droite.")
    if k == 3:
        return N(r, "Calcule $%s \\times 100$." % fmt(a), round(a * 100, 1), "Multiplier par $100$ décale la virgule de deux rangs.")
    if k == 4:
        return N(r, "Calcule $%s \\div 10$." % fmt(a), round(a / 10, 2), "Diviser par $10$ décale la virgule d'un rang vers la gauche.")
    if k == 5:
        b = r.choice([2, 3, 4, 5, 6])
        return N(r, "Calcule $%s \\times %d$." % (fmt(a), b), round(a * b, 1), "$%s \\times %d = %s$." % (fmt(a), b, fmt(round(a * b, 1)))
                 )
    q = r.choice([2, 4, 5, 8]) 
    a2 = round(q * r.choice([1.5, 2.5, 3.5, 0.5, 1.25, 4.5, 6.5]), 2)
    return N(r, "Calcule $%s \\div %d$." % (fmt(a2), q), round(a2 / q, 4), "$%s \\div %d = %s$." % (fmt(a2), q, fmt(round(a2 / q, 4))))


def dec_arrondi(r, k):
    x = round(r.uniform(1, 500), 3)
    if k == 0:
        v, nom = round(x, 0), "à l'unité"
        v = int(v)
    elif k == 1:
        v, nom = round(x, 1), "au dixième"
    else:
        v, nom = round(x, 2), "au centième"
    return N(r, "Arrondis $%s$ %s." % (fmt(x), nom), v, "On regarde le chiffre suivant le rang demandé.")


def dec_frac(r, k):
    n = ri(r, 1, 99)
    if k == 0:
        return N(r, "Écris $\\frac{%d}{10}$ sous forme décimale." % n, n / 10, "Diviser par $10$ : $%s$." % fmt(n / 10))
    if k == 1:
        return N(r, "Écris $\\frac{%d}{100}$ sous forme décimale." % n, n / 100, "Diviser par $100$ : $%s$." % fmt(n / 100))
    if k == 2:
        d = r.choice([2, 4, 5, 8])
        a = ri(r, 1, d - 1)
        return N(r, "Écris $\\frac{%d}{%d}$ sous forme décimale." % (a, d), a / d, "$%d \\div %d = %s$." % (a, d, fmt(a / d)))
    x = r.choice([0.5, 0.25, 0.75, 0.2, 0.4, 0.6, 0.8, 0.1, 0.3, 0.7])
    f = Fraction(x).limit_denominator(100)
    return N(r, "Écris $%s$ sous la forme d'une fraction irréductible." % fmt(x), f, "$%s = \\frac{%d}{%d}$." % (fmt(x), f.numerator, f.denominator))


def dec_enc(r, k):
    a = round(r.uniform(2, 90), 1)
    ent = int(a)
    return N(r, "Quel est l'entier le plus proche de $%s$ ?" % fmt(a), int(round(a + 1e-9)) if a - ent != 0.5 else ent + 1, "On regarde la partie décimale : %s." % fmt(a)) if k == 0 else \
        N(r, "Quelle est la partie entière de $%s$ ?" % fmt(a), ent, "Ce qui est avant la virgule : $%d$." % ent)


reg(S6, "Nombres décimaux", [
    ("Rang d'un chiffre", paliers(dec_pos), grille([0, 1, 2, 3, 4], 2)),
    ("Comparer des décimaux", dec_comp, list(range(10))),
    ("Opérations sur les décimaux", paliers(dec_ope), grille(list(range(7)), 3)),
    ("Arrondir", paliers(dec_arrondi), grille([0, 1, 2], 3)),
    ("Fraction décimale", paliers(dec_frac), grille([0, 1, 2, 3], 2)),
    ("Entier / partie entière", paliers(dec_enc), grille([0, 1], 3)),
])
