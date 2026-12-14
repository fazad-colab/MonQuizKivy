# -*- coding: utf-8 -*-
"""6ème (fin) : cercle/parallélogramme, relatifs, symétries, littéral, proportionnalité, solides, pourcentage/échelle."""
from bv_core import *
from bv_c6 import reg, S6, C5, C4, C3


def Nn(*a, **k):
    k["neg"] = True
    return N(*a, **k)


PI = 3.14


# =============================================================== CERCLE ET PARALLÉLOGRAMME
def ce_rd(r, p):
    x = ri(r, 2, 12 * r.fd)
    if p == 0:
        return N(r, "Un cercle a un rayon de $%d$ cm. Quel est son diamètre ?" % x, 2 * x, "$d = 2r$.", "cm")
    if p == 1:
        return N(r, "Un cercle a un diamètre de $%d$ cm. Quel est son rayon ?" % (2 * x), x, "$r = d \\div 2$.", "cm")
    if p == 2:
        return N(r, "Quel est le périmètre d'un cercle de rayon $%d$ cm ? (prends $\\pi \\approx 3{,}14$)" % x, round(2 * PI * x, 2), "$P = 2 \\times \\pi \\times r = 2 \\times 3{,}14 \\times %d$." % x, "cm")
    if p == 3:
        return N(r, "Quel est le périmètre d'un cercle de diamètre $%d$ cm ? (prends $\\pi \\approx 3{,}14$)" % x, round(PI * x, 2), "$P = \\pi \\times d$.", "cm")
    if p == 4:
        return N(r, "Un segment $[AB]$ est un diamètre d'un cercle de centre O avec $AB = %d$ cm. Combien mesure $OA$ ?" % (2 * x), x, "O est le milieu de $[AB]$ : $OA = AB \\div 2$.", "cm")
    return N(r, "Un point M est sur le cercle de centre O et de rayon $%d$ cm. Combien mesure $OM$ ?" % x, x, "Tous les points du cercle sont à la distance $r$ du centre.", "cm")


def pa_per(r, p):
    a, b = ri(r, 2, 15 * r.fd), ri(r, 2, 15 * r.fd)
    if p == 0:
        return N(r, "Un parallélogramme a pour côtés $%d$ cm et $%d$ cm. Quel est son périmètre ?" % (a, b), 2 * (a + b), "$2 \\times (%d + %d)$." % (a, b), "cm")
    if p == 1:
        return N(r, "Un losange a un côté de $%d$ cm. Quel est son périmètre ?" % a, 4 * a, "4 côtés égaux : $4 \\times %d$." % a, "cm")
    if p == 2:
        return N(r, "Un rectangle mesure $%d$ cm sur $%d$ cm. Quel est son périmètre ?" % (a, b), 2 * (a + b), "$2 \\times (L + l)$.", "cm")
    if p == 3:
        return N(r, "Un carré a un côté de $%d$ cm. Quel est son périmètre ?" % a, 4 * a, "$4 \\times c$.", "cm")
    if p == 4:
        return N(r, "Dans un parallélogramme ABCD, $AB = %d$ cm. Combien mesure $CD$ ?" % a, a, "Les côtés opposés ont la même longueur.", "cm")
    if p == 5:
        return N(r, "Dans un parallélogramme ABCD, $\\widehat{A} = %d^\\circ$. Combien mesure $\\widehat{C}$ ?" % (a * 4 + 10), a * 4 + 10, "Les angles opposés sont égaux.", "°")
    if p == 6:
        return N(r, "Dans un parallélogramme ABCD, $\\widehat{A} = %d^\\circ$. Combien mesure $\\widehat{B}$ ?" % (a * 4 + 10), 180 - (a * 4 + 10), "Deux angles consécutifs sont supplémentaires.", "°")
    return N(r, "Les diagonales d'un parallélogramme se coupent en O. $AC = %d$ cm. Combien mesure $AO$ ?" % (2 * a), a, "Les diagonales se coupent en leur milieu.", "cm")


CP_STAT = [
    ("Un parallélogramme est un quadrilatère…", "dont les côtés opposés sont parallèles", ["qui a quatre angles droits", "qui a trois côtés égaux", "dont les diagonales sont perpendiculaires"], "Définition."),
    ("Un losange est un parallélogramme…", "dont les quatre côtés sont égaux", ["dont les quatre angles sont droits", "qui a seulement deux côtés égaux", "qui a une seule diagonale"], "Définition du losange."),
    ("Un rectangle est un parallélogramme…", "qui a quatre angles droits", ["dont les diagonales sont perpendiculaires", "qui a quatre côtés égaux", "qui a trois angles droits seulement"], "Définition."),
    ("Un carré est…", "à la fois un rectangle et un losange", ["seulement un rectangle", "seulement un losange", "ni l'un ni l'autre"], "Quatre angles droits et quatre côtés égaux."),
    ("Les diagonales d'un rectangle sont…", "de même longueur", ["perpendiculaires toujours", "parallèles", "de longueurs différentes"], "Propriété du rectangle."),
    ("Les diagonales d'un losange sont…", "perpendiculaires", ["parallèles", "de même longueur toujours", "égales aux côtés"], "Propriété du losange."),
    ("Une corde du cercle est…", "un segment joignant deux points du cercle", ["un segment joignant le centre à un point", "une droite sans point commun", "le périmètre du cercle"], "Définition de la corde."),
    ("Le plus long segment qu'on peut tracer dans un cercle est…", "un diamètre", ["un rayon", "une corde quelconque", "la moitié du rayon"], "Le diamètre est la plus grande corde."),
    ("Que vaut $\\pi$ approximativement ?", "$3{,}14$", ["$2{,}71$", "$1{,}41$", "$3{,}41$"], "$\\pi \\approx 3{,}14159$."),
    ("Un cercle de centre O et de rayon $r$ est l'ensemble des points…", "situés à la distance $r$ de O", ["situés à moins de $r$ de O", "alignés avec O", "situés à $2r$ de O"], "Définition du cercle."),
]
reg(S6, "Cercle et parallélogramme", [
    ("Rayon, diamètre, périmètre", paliers(ce_rd), grille(list(range(6)), 4)),
    ("Parallélogramme et ses cas particuliers", paliers(pa_per), grille(list(range(8)), 3)),
    ("Connaissances", lambda r, q: T(r, *q), CP_STAT),
])


# =============================================================== ENTIERS RELATIFS ET DÉCIMAUX RELATIFS
def rel_s(x):
    return ("(%s)" % x) if x < 0 else str(x)


def rel_op(r, p):
    m = 6 + 5 * r.fd
    a, b = ri(r, -m, m), ri(r, -m, m)
    if a == 0:
        a = 3
    if b == 0:
        b = -2
    if p == 0:
        return Nn(r, "Calcule $%s + %s$." % (rel_s(a), rel_s(b)), a + b, "Règle des signes pour l'addition : $%d$." % (a + b))
    if p == 1:
        return Nn(r, "Calcule $%s - %s$." % (rel_s(a), rel_s(b)), a - b, "Soustraire, c'est ajouter l'opposé : $%s + %s = %d$." % (rel_s(a), rel_s(-b), a - b))
    if p == 2:
        return Nn(r, "Calcule $%s \\times %s$." % (rel_s(a), rel_s(b)), a * b, "Signes identiques : $+$ ; différents : $-$. $|%d|\\times|%d|=%d$." % (a, b, abs(a * b)))
    if p == 3:
        return Nn(r, "Quel est l'opposé de $%d$ ?" % a, -a, "L'opposé change le signe.")
    if p == 4:
        c = ri(r, 2, 9)
        return Nn(r, "Calcule $%d \\div %s$." % (a * c, rel_s(c if r.random() < .5 else -c)), None, "") if False else \
            (lambda d: Nn(r, "Calcule $%d \\div %s$." % (a * d, rel_s(d)), a, "Règle des signes pour la division : $%d$." % a))(r.choice([c, -c]))
    if p == 5:
        return Nn(r, "Quelle est la distance à zéro (valeur absolue) de $%d$ ?" % a, abs(a), "Une distance est toujours positive.")
    if p == 6:
        c = ri(r, -m, m) or 4
        return Nn(r, "Calcule $%s + %s + %s$." % (rel_s(a), rel_s(b), rel_s(c)), a + b + c, "On additionne de gauche à droite : $%d$." % (a + b + c))
    return T(r, "Quel est le plus petit : $%d$ ou $%d$ ?" % (a, b), M(min(a, b)), [M(max(a, b)), "ils sont égaux"], "Sur la droite graduée, le plus petit est le plus à gauche.") if a != b else \
        Nn(r, "Calcule $%s - %s$." % (rel_s(a), rel_s(a)), 0, "Un nombre moins lui-même vaut $0$.")


def rel_temp(r, p):
    t, d = ri(r, -15, 15), ri(r, 3, 20)
    if p == 0:
        return Nn(r, "Il fait $%d\\ ^\\circ\\text{C}$. La température baisse de $%d\\ ^\\circ\\text{C}$. Quelle est la nouvelle température ?" % (t, d), t - d, "$%d - %d$." % (t, d), "°C")
    if p == 1:
        return Nn(r, "Il fait $%d\\ ^\\circ\\text{C}$. La température monte de $%d\\ ^\\circ\\text{C}$. Quelle est la nouvelle température ?" % (t, d), t + d, "$%s + %d$." % (rel_s(t), d), "°C")
    if p == 2:
        return Nn(r, "Un plongeur est à $%d$ m d'altitude (sous le niveau de la mer : $-%d$). Il remonte de $%d$ m. Quelle est sa nouvelle altitude ?" % (-d, d, d + t if t > 0 else 5), -d + (d + t if t > 0 else 5), "On additionne l'altitude et la remontée.", "m")
    return Nn(r, "Un compte est à $%d$ F. On retire $%d$ F. Quel est le nouveau solde ?" % (t * 100, d * 100), (t - d) * 100, "$%d - %d$ centaines.", "F") if False else Nn(r, "Un compte est à $%d$ F. On retire $%d$ F. Quel est le nouveau solde ?" % (t * 100, d * 100), (t - d) * 100, "$%d - %d$." % (t * 100, d * 100), "F")


def rel_ordre(r, p):
    xs = r.sample(range(-9 * r.fd, 9 * r.fd + 1), 4)
    if p == 0:
        s = sorted(xs)
        txt = " ; ".join(map(str, s))
        faux = [" ; ".join(map(str, sorted(xs, reverse=True))), " ; ".join(map(str, sorted(xs, key=abs))), " ; ".join(map(str, xs))]
        return T(r, "Range dans l'ordre croissant : $%s$." % " ; ".join(map(str, xs)), M(txt), [M(f) for f in faux if f != txt], "Croissant = du plus petit au plus grand (les négatifs d'abord).")
    if p == 1:
        return Nn(r, "Quel est le plus grand de ces nombres : $%s$ ?" % " ; ".join(map(str, xs)), max(xs), "Le plus grand est le plus à droite sur la droite graduée.")
    if p == 2:
        return Nn(r, "Quel est le plus petit de ces nombres : $%s$ ?" % " ; ".join(map(str, xs)), min(xs), "Le plus petit est le plus à gauche sur la droite graduée.")
    a, b = xs[0], xs[1]
    return Nn(r, "Quelle est la distance entre les points d'abscisses $%d$ et $%d$ ?" % (a, b), abs(a - b), "Distance $= |%d - %s|$." % (a, rel_s(b)))


reg(S6, "Entier relatifs et nombres décimaux relatifs", [
    ("Opérations sur les relatifs", paliers(rel_op), grille(list(range(8)), 4)),
    ("Problèmes (température, altitude)", paliers(rel_temp), grille([0, 1, 2, 3], 3)),
    ("Ordre et distance", paliers(rel_ordre), grille([0, 1, 2, 3], 3)),
])


# =============================================================== SYMÉTRIES CENTRALE ET AXIALE
SYM_AXES = [("un carré", 4), ("un rectangle (non carré)", 2), ("un losange (non carré)", 2), ("un triangle équilatéral", 3), ("un triangle isocèle (non équilatéral)", 1),
            ("un parallélogramme quelconque", 0), ("un cercle", None), ("un pentagone régulier", 5), ("un hexagone régulier", 6), ("la lettre A", 1), ("la lettre H", 2), ("la lettre Z", 0)]


def sy_axes(r, p):
    nom, n = SYM_AXES[p]
    if n is None:
        return T(r, "Combien d'axes de symétrie possède %s ?" % nom, "une infinité", ["1", "2", "4"], "Toute droite passant par le centre est un axe.")
    return N(r, "Combien d'axes de symétrie possède %s ?" % nom, n, "On compte les droites qui plient la figure en deux parties superposables.")


def sy_pt(r, p):
    o, x = ri(r, -9 * r.fd, 9 * r.fd), ri(r, -9 * r.fd, 9 * r.fd)
    if p == 0:
        return Nn(r, "Sur une droite graduée, quel est le symétrique du point d'abscisse $%d$ par rapport au point d'abscisse $%d$ ?" % (x, o), 2 * o - x, "Le centre est le milieu : $2\\times%s - %s$." % (rel_s(o), rel_s(x)))
    if p == 1:
        return Nn(r, "O est le milieu de $[AA']$ et $OA = %d$ cm. Combien mesure $AA'$ ?" % abs(x or 3), 2 * abs(x or 3), "$AA' = 2\\times OA$.", "cm")
    if p == 2:
        return Nn(r, "Le point B est le symétrique de A par rapport à la droite $(d)$ verticale d'abscisse $%d$. A a pour abscisse $%d$. Quelle est l'abscisse de B ?" % (o, x), 2 * o - x, "Le milieu de $[AB]$ est sur l'axe : $2\\times%s - %s$." % (rel_s(o), rel_s(x)))
    if p == 3:
        return Nn(r, "A' est le symétrique de A par rapport à une droite $(d)$ et A est à $%d$ cm de $(d)$. À quelle distance de $(d)$ est A' ?" % abs(x or 5), abs(x or 5), "Deux points symétriques sont à la même distance de l'axe.", "cm")
    if p == 4:
        return Nn(r, "Un segment $[AB]$ de $%d$ cm a pour symétrique $[A'B']$. Combien mesure $[A'B']$ ?" % abs(x or 7), abs(x or 7), "La symétrie conserve les longueurs.", "cm")
    return Nn(r, "Un angle de $%d^\\circ$ a pour symétrique un angle de combien de degrés ?" % (abs(x) * 5 + 10), abs(x) * 5 + 10, "La symétrie conserve les mesures d'angles.", "°")


SY_STAT = [
    ("La symétrie centrale conserve…", "les longueurs et les angles", ["seulement les longueurs", "seulement les angles", "rien"], "Les figures sont superposables."),
    ("Le symétrique d'une droite par rapport à un point est…", "une droite parallèle", ["une droite perpendiculaire", "un segment", "un cercle"], "Image parallèle à la droite."),
    ("Le symétrique d'un cercle de rayon $r$ est…", "un cercle de rayon $r$", ["un cercle de rayon $2r$", "une ellipse", "un segment"], "Longueurs conservées."),
    ("L'axe de symétrie d'un segment $[AB]$ est…", "sa médiatrice", ["sa bissectrice", "le segment lui-même seulement", "sa médiane"], "Médiatrice = perpendiculaire au milieu."),
    ("Un parallélogramme a un centre de symétrie :", "l'intersection de ses diagonales", ["un sommet", "le milieu d'un côté", "aucun"], "Les diagonales se coupent en leur milieu."),
    ("Un point appartenant à l'axe a pour symétrique…", "lui-même", ["un point différent", "le milieu d'un segment", "aucun point"], "Un point de l'axe est invariant."),
    ("Le symétrique d'un point O par rapport à O est…", "O lui-même", ["un point à droite", "un point à gauche", "n'existe pas"], "Le centre est invariant."),
    ("La figure symétrique d'un triangle est…", "un triangle superposable", ["un quadrilatère", "un triangle plus grand", "un cercle"], "Isométrie."),
]
reg(S6, "Symétrie centrale et axiale", [
    ("Axes de symétrie", sy_axes, list(range(len(SYM_AXES)))),
    ("Symétrique d'un point (calcul)", paliers(sy_pt), grille(list(range(6)), 3)),
    ("Connaissances", lambda r, q: T(r, *q), SY_STAT),
    ("Axes de symétrie (variantes de lettres)", lambda r, c: N(r, "Combien d'axes de symétrie a la lettre %s (en majuscule d'imprimerie) ?" % c[0], c[1], "On cherche les pliages qui superposent la lettre."),
     [("B", 1), ("C", 1), ("D", 1), ("E", 1), ("H", 2), ("I", 2), ("M", 1), ("O", 2), ("T", 1), ("X", 2), ("F", 0), ("G", 0)]),
])


# =============================================================== INITIATION AUX CALCULS LITTÉRAUX
def li_val(r, p):
    a, b, x = ri(r, 2, 9 * r.fd), ri(r, 1, 12 * r.fd), ri(r, 1, 9)
    if p == 0:
        return N(r, "Calcule $%dx + %d$ pour $x = %d$." % (a, b, x), a * x + b, "On remplace $x$ par $%d$ : $%d \\times %d + %d$." % (x, a, x, b))
    if p == 1:
        return N(r, "Calcule $%dx - %d$ pour $x = %d$." % (a, b, x + 4), a * (x + 4) - b, "$%d \\times %d - %d$." % (a, x + 4, b))
    if p == 2:
        return N(r, "Calcule $x^2 + %d$ pour $x = %d$." % (b, x), x * x + b, "$%d^2 + %d$." % (x, b))
    if p == 3:
        return N(r, "Calcule $%d(x + %d)$ pour $x = %d$." % (a, b, x), a * (x + b), "$%d \\times (%d + %d)$." % (a, x, b))
    if p == 4:
        return N(r, "Calcule $%da + %db$ pour $a = %d$ et $b = %d$." % (a, b, x, x + 1), a * x + b * (x + 1), "On remplace $a$ et $b$.")
    if p == 5:
        return N(r, "Calcule $%dxy$ pour $x = %d$ et $y = %d$." % (a, x, 2), a * x * 2, "$%d \\times %d \\times 2$." % (a, x))
    return N(r, "Calcule $x + x + x$ pour $x = %d$." % x, 3 * x, "$x + x + x = 3x = 3 \\times %d$." % x)


def li_trad(r, p):
    T_ = [("Le double d'un nombre $x$", "$2x$", ["$x + 2$", "$x^2$", "$x \\div 2$"], "Doubler, c'est multiplier par $2$."),
          ("Le triple de $x$ augmenté de $5$", "$3x + 5$", ["$3(x + 5)$", "$x + 15$", "$3x - 5$"], "$3 \\times x$ puis $+ 5$."),
          ("La moitié de $x$", "$\\frac{x}{2}$", ["$2x$", "$x - 2$", "$x^2$"], "Moitié $=\\div 2$."),
          ("Le carré de $x$", "$x^2$", ["$2x$", "$x + x$", "$\\frac{x}{2}$"], "$x \\times x = x^2$."),
          ("Le périmètre d'un carré de côté $a$", "$4a$", ["$a^2$", "$2a$", "$a + 4$"], "4 côtés égaux."),
          ("L'aire d'un carré de côté $a$", "$a^2$", ["$4a$", "$2a$", "$a + a$"], "$a \\times a$."),
          ("L'aire d'un rectangle de longueur $L$ et largeur $l$", "$L \\times l$", ["$L + l$", "$2(L + l)$", "$L^2$"], "Aire $=L \\times l$."),
          ("Le périmètre d'un rectangle de longueur $L$ et largeur $l$", "$2(L + l)$", ["$L \\times l$", "$L + l$", "$2Ll$"], "$2\\times(L+l)$."),
          ("Un nombre $n$ diminué de $7$", "$n - 7$", ["$7 - n$", "$7n$", "$n + 7$"], "Diminuer = soustraire."),
          ("Le successeur de l'entier $n$", "$n + 1$", ["$n - 1$", "$2n$", "$n^2$"], "Successeur : le suivant."),
          ("Un entier pair s'écrit", "$2n$", ["$2n + 1$", "$n + 2$", "$n^2$"], "Multiple de $2$."),
          ("Un entier impair s'écrit", "$2n + 1$", ["$2n$", "$n + 1$", "$3n$"], "Pair plus un.")]
    return T(r, "Traduis par une expression : %s." % T_[p][0], T_[p][1], T_[p][2], T_[p][3])


def li_simpl(r, p):
    a, b = ri(r, 2, 9 * r.fd), ri(r, 2, 9 * r.fd)
    if p == 0:
        return T(r, "Simplifie $%dx + %dx$." % (a, b), M("%dx" % (a + b)), [M("%dx^2" % (a + b)), M("%dx" % (a * b)), M("%dx" % abs(a - b + 1))], "On additionne les coefficients de $x$.")
    if p == 1:
        a, b = max(a, b) + 1, min(a, b)
        return T(r, "Simplifie $%dx - %dx$." % (a, b), M("%dx" % (a - b)), [M("%dx^2" % (a - b)), M("%dx" % (a + b)), M("%dx" % (a * b))], "On soustrait les coefficients.")
    if p == 2:
        return T(r, "Simplifie $%d \\times x$." % a, M("%dx" % a), [M("%d + x" % a), M("x^%d" % a), M("%dx^2" % a)], "On omet le signe $\\times$ devant une lettre.")
    if p == 3:
        return T(r, "Simplifie $x \\times x$.", M("x^2"), [M("2x"), M("x"), M("x + x")], "$x\\times x = x^2$.")
    if p == 4:
        return T(r, "Simplifie $%dx + %d + %dx + %d$." % (a, b, b, a), M("%dx + %d" % (a + b, a + b)), [M("%dx" % (2 * (a + b))), M("%dx^2 + %d" % (a + b, a + b)), M("%d" % (2 * (a + b)))], "On regroupe les $x$ et les nombres.")
    return N(r, "Développe $%d(x + %d)$ et donne le coefficient de $x$.", a, "") if False else \
        T(r, "Développe $%d(x + %d)$." % (a, b), M("%dx + %d" % (a, a * b)), [M("%dx + %d" % (a, b)), M("%dx + %d" % (a + 1, a * b)), M("%d + x + %d" % (a, b))], "$%d\\times x + %d\\times %d$." % (a, a, b))


reg(S6, "Initiation aux calculs littéraux", [
    ("Valeur d'une expression", paliers(li_val), grille(list(range(7)), 3)),
    ("Traduire par une expression", li_trad, list(range(12))),
    ("Réduire / développer", paliers(li_simpl), grille(list(range(6)), 3)),
])


# =============================================================== PROPORTIONNALITÉ
def pr_prix(r, p):
    pu, n = ri(r, 2, 20 * r.fd) * 25, ri(r, 2, 12)
    if p == 0:
        return N(r, "$1$ cahier coûte $%d$ F. Combien coûtent $%d$ cahiers ?" % (pu, n), pu * n, "Prix proportionnel au nombre : $%d \\times %d$." % (pu, n), "F")
    if p == 1:
        return N(r, "$%d$ stylos coûtent $%d$ F. Combien coûte $1$ stylo ?" % (n, pu * n), pu, "$%d \\div %d$." % (pu * n, n), "F")
    if p == 2:
        k = ri(r, 2, 9)
        return N(r, "$%d$ kg de riz coûtent $%d$ F. Combien coûtent $%d$ kg ?" % (n, pu * n, n * k), pu * n * k, "$%d$ kg est $%d$ fois plus : prix $\\times %d$." % (n * k, k, k), "F")
    if p == 3:
        return N(r, "Une voiture roule à vitesse constante et parcourt $%d$ km en $1$ h. Quelle distance en $%d$ h ?" % (pu // 5, n), pu // 5 * n, "Distance proportionnelle au temps.", "km")
    if p == 4:
        return N(r, "Un robinet débite $%d$ L par minute. Quel volume en $%d$ min ?" % (n + 2, n * 3), (n + 2) * n * 3, "$%d \\times %d$." % (n + 2, n * 3), "L")
    return N(r, "Une recette pour $4$ personnes demande $%d$ g de farine. Combien pour $%d$ personnes ?" % (pu, 4 * n), pu * n, "On multiplie par $%d$." % n, "g")


def pr_tab(r, p):
    k = ri(r, 2, 9)
    a, b = ri(r, 1, 9), ri(r, 10, 20)
    if p == 0:
        return N(r, "Dans un tableau de proportionnalité, $%d \\to %d$. Quel est le coefficient ?" % (a, a * k), k, "Coefficient $= %d \\div %d$." % (a * k, a))
    if p == 1:
        return N(r, "Tableau de proportionnalité de coefficient $%d$. Que devient $%d$ ?" % (k, b), k * b, "$%d \\times %d$." % (b, k))
    if p == 2:
        return N(r, "Tableau de proportionnalité de coefficient $%d$. Quel nombre devient $%d$ ?" % (k, k * b), b, "$%d \\div %d$." % (k * b, k))
    if p == 3:
        ok = r.random() < .5
        u = [a, a + 3, a + 7]
        v = [a * k, (a + 3) * k, (a + 7) * k] if ok else [a * k, (a + 3) * k + 1, (a + 7) * k]
        return YN(r, "Le tableau $%s \\to %s$ est-il un tableau de proportionnalité ?" % (", ".join(map(str, u)), ", ".join(map(str, v))), ok, "Les quotients doivent tous être égaux.")
    c, d = ri(r, 2, 8), ri(r, 2, 8)
    return N(r, "$%d$ objets coûtent $%d$ F et $%d$ objets coûtent $%d$ F. Quel est le prix de $%d$ objets ?" % (c, c * 100, d, d * 100, c + d), (c + d) * 100, "Le prix est proportionnel : on additionne les prix.", "F")


reg(S6, "Proportionnalité", [
    ("Problèmes de proportionnalité", paliers(pr_prix), grille(list(range(6)), 4)),
    ("Tableaux de proportionnalité", paliers(pr_tab), grille(list(range(5)), 4)),
    ("Quatrième proportionnelle", lambda r, p: (lambda a, b, c: N(r, "$%d \\to %d$. Combien pour $%d$ ?" % (a, a * b, c * a), c * a * b, "Coefficient $%d$ : $%d \\times %d$." % (b, c * a, b)))(ri(r, 2, 9), ri(r, 2, 9), ri(r, 2, 9)), list(range(14))),
])


# =============================================================== CUBE – PAVÉ DROIT – CYLINDRE
def so_vol(r, p):
    a, b, c = ri(r, 2, 8 * r.fd), ri(r, 2, 8 * r.fd), ri(r, 2, 8 * r.fd)
    if p == 0:
        return N(r, "Quel est le volume d'un cube d'arête $%d$ cm ?" % a, a ** 3, "$V = a^3 = %d^3$." % a, "cm³")
    if p == 1:
        return N(r, "Quel est le volume d'un pavé droit de $%d$ cm, $%d$ cm et $%d$ cm ?" % (a, b, c), a * b * c, "$V = L \\times l \\times h$.", "cm³")
    if p == 2:
        return N(r, "Quelle est l'aire totale d'un cube d'arête $%d$ cm ?" % a, 6 * a * a, "6 faces carrées : $6 \\times %d^2$." % a, "cm²")
    if p == 3:
        return N(r, "Quelle est l'aire totale d'un pavé de $%d$, $%d$ et $%d$ cm ?" % (a, b, c), 2 * (a * b + b * c + a * c), "$2(Ll + lh + Lh)$.", "cm²")
    if p == 4:
        return N(r, "Quel est le volume d'un cylindre de rayon $%d$ cm et de hauteur $%d$ cm ? ($\\pi \\approx 3{,}14$)" % (a, b), round(PI * a * a * b, 2), "$V = \\pi r^2 h = 3{,}14 \\times %d^2 \\times %d$." % (a, b), "cm³")
    if p == 5:
        return N(r, "Quelle est l'aire latérale d'un cylindre de rayon $%d$ cm et de hauteur $%d$ cm ? ($\\pi \\approx 3{,}14$)" % (a, b), round(2 * PI * a * b, 2), "$A = 2\\pi r h$.", "cm²")
    return N(r, "Combien d'arêtes mesurent $%d$ cm au total pour un cube d'arête $%d$ cm (longueur totale des arêtes) ?" % (a, a), 12 * a, "Un cube a $12$ arêtes égales.", "cm")


def so_conv(r, p):
    n = ri(r, 2, 50)
    if p == 0:
        return N(r, "Convertis $%d$ dm³ en litres." % n, n, "$1\\ \\text{dm}^3 = 1\\ \\text{L}$.", "L")
    if p == 1:
        return N(r, "Convertis $%d$ L en cm³." % n, n * 1000, "$1\\ \\text{L} = 1000\\ \\text{cm}^3$.", "cm³")
    if p == 2:
        return N(r, "Convertis $%d$ m³ en dm³." % n, n * 1000, "$1\\ \\text{m}^3 = 1000\\ \\text{dm}^3$.", "dm³")
    if p == 3:
        return N(r, "Convertis $%d$ cL en mL." % n, n * 10, "$1\\ \\text{cL} = 10\\ \\text{mL}$.", "mL")
    if p == 4:
        return N(r, "Convertis $%d$ mL en L." % (n * 100), n / 10, "Diviser par $1000$.", "L")
    return N(r, "Convertis $%d$ cm³ en mL." % n, n, "$1\\ \\text{cm}^3 = 1\\ \\text{mL}$.", "mL")


SO_STAT = [
    ("Combien de faces a un pavé droit ?", "6", ["4", "8", "12"], "6 faces rectangulaires."),
    ("Combien de sommets a un pavé droit ?", "8", ["6", "12", "4"], "8 sommets."),
    ("Combien d'arêtes a un cube ?", "12", ["6", "8", "10"], "12 arêtes."),
    ("Un cylindre a combien de bases ?", "2", ["1", "0", "3"], "Deux disques parallèles."),
    ("Les faces d'un cube sont…", "des carrés", ["des rectangles non carrés", "des triangles", "des cercles"], "6 carrés égaux."),
    ("Le patron d'un cylindre comprend…", "un rectangle et deux disques", ["trois rectangles", "deux rectangles et un disque", "quatre triangles"], "Rectangle = surface latérale."),
]
reg(S6, "Cube – Pavé droit – Cylindre", [
    ("Volumes et aires", paliers(so_vol), grille(list(range(7)), 4)),
    ("Conversions de volumes", paliers(so_conv), grille(list(range(6)), 3)),
    ("Connaissances", lambda r, q: T(r, *q), SO_STAT),
])


# =============================================================== POURCENTAGE ET ÉCHELLE
def po_pct(r, p):
    pc = r.choice([5, 10, 15, 20, 25, 30, 40, 50, 60, 75])
    n = r.choice([20, 40, 60, 80, 100, 120, 200, 400, 500, 800]) * r.fd
    if p == 0:
        return N(r, "Calcule $%d\\,\\%%$ de $%d$." % (pc, n), n * pc / 100, "$%d \\times \\frac{%d}{100}$." % (n, pc))
    if p == 1:
        return N(r, "Un article coûte $%d$ F et on offre une remise de $%d\\,\\%%$. Quel est le montant de la remise ?" % (n, pc), n * pc / 100, "$%d\\,\\%%$ de $%d$." % (pc, n), "F")
    if p == 2:
        return N(r, "Un article coûte $%d$ F, remise de $%d\\,\\%%$. Quel est le nouveau prix ?" % (n, pc), n - n * pc / 100, "Prix $=%d - %s$." % (n, fmt(n * pc / 100)), "F")
    if p == 3:
        return N(r, "Dans une classe de $%d$ élèves, $%d\\,\\%%$ sont des filles. Combien de filles ?" % (n // 4 * 4 if n >= 4 else 20, pc), (n // 4 * 4 if n >= 4 else 20) * pc / 100, "$%d\\,\\%%$ de l'effectif." % pc)
    if p == 4:
        return N(r, "Exprime $\\frac{1}{4}$ en pourcentage.", 25, "$\\frac14 = 0{,}25 = 25\\,\\%$.", "%") if False else T(r, "Exprime $\\frac{1}{4}$ en pourcentage.", M("25\\,\\%"), [M("14\\,\\%"), M("40\\,\\%"), M("4\\,\\%")], "$\\frac14=0{,}25=25\\,\\%$.")
    a = r.choice([10, 20, 25, 40, 50])
    b = 100 // a if 100 % a == 0 else 4
    return N(r, "Sur $%d$ élèves, $%d$ aiment le football. Quel pourcentage est-ce ?" % (a * b, a), a * 100 / (a * b), "$\\frac{%d}{%d} \\times 100$." % (a, a * b), "%")


def po_ech(r, p):
    e = r.choice([100, 200, 500, 1000, 2000, 5000, 10000])
    c = ri(r, 2, 15 * r.fd)
    if p == 0:
        return N(r, "Sur un plan à l'échelle $\\frac{1}{%d}$, une longueur mesure $%d$ cm. Quelle est la longueur réelle en cm ?" % (e, c), c * e, "Réel $=$ plan $\\times %d$." % e, "cm")
    if p == 1:
        return N(r, "Sur un plan à l'échelle $\\frac{1}{%d}$, une longueur mesure $%d$ cm. Quelle est la longueur réelle en m ?" % (e, c), c * e / 100, "$%d \\times %d = %d$ cm, puis on divise par $100$." % (c, e, c * e), "m")
    if p == 2:
        return N(r, "À l'échelle $\\frac{1}{%d}$, une distance réelle de $%d$ m est représentée par combien de cm ?" % (e, c * e // 100 if e >= 100 else c), c, "$%d\\ \\text{m} = %d\\ \\text{cm}$ puis $\\div %d$." % (c * e // 100, c * e, e), "cm")
    if p == 3:
        return N(r, "Sur une carte, $%d$ cm représentent $%d$ km. Combien de km représentent $%d$ cm ?" % (c, c * 5, c * 3), c * 15, "Proportionnalité : $%d\\times5\\times3$." % c, "km")
    if p == 4:
        return T(r, "Une échelle $\\frac{1}{%d}$ signifie que…" % e, "$1$ cm sur le plan représente $%d$ cm dans la réalité" % e, ["$1$ cm dans la réalité est $%d$ cm sur le plan" % e, "le plan est $%d$ fois plus grand" % e, "la réalité mesure $%d$ cm" % e], "Échelle = plan / réel.")
    return N(r, "Une maquette est à l'échelle $\\frac{1}{%d}$. Un objet réel mesure $%d$ cm. Combien mesure-t-il sur la maquette (en cm) ?" % (c * 2 + 3, (c * 2 + 3) * c), c, "Maquette $=$ réel $\\div %d$." % (c * 2 + 3), "cm")


reg(S6, "Pourcentage et échelle", [
    ("Pourcentages", paliers(po_pct), grille(list(range(6)), 5)),
    ("Échelles", paliers(po_ech), grille(list(range(6)), 5)),
])
