# -*- coding: utf-8 -*-
"""
defis_classes.py — « Niveaux d'Activités » et « Sujets Casse-Tête » SPÉCIFIQUES À CHAQUE CLASSE RÉELLE
=====================================================================================================
La classe réelle est celle du profil (CP … 3ème année). Sans classe enregistrée, les deux modules sont bloqués.

  * Chaque classe a SA liste d'activités, dans l'ordre de déblocage : l'activité n° k se débloque au rang RANGS_REQUIS[k]
    (Bronze I, Bronze III, Argent I … jusqu'à Leadership pour la 12e).
  * Chaque classe a ses 3 sujets casse-tête (sujets et difficulté propres à la classe).
  * Toutes les questions ont le format de modules_defis (4 choix, démonstration, rendu LaTeX).

    classe = normaliser_classe("6ème")                   # -> "6ème"  (None si inconnue / vide)
    activites_de(classe)  -> [dict(cle, nom, ic, desc, rang)]
    casse_tetes_de(classe) -> [dict(cle, nom, ic, desc)]
    q = generer_activite_classe(classe, cle, difficulte)
    q = generer_casse_tete_classe(classe, cle)
"""
import math
import random
import re
import unicodedata
from fractions import Fraction

import modules_defis as M
from modules_defis import _construire, _n, _num_q, _sans_erreur

NIVEAUX = ["CP", "CE1", "CE2", "CM1", "CM2", "6ème", "5ème", "4ème", "3ème", "2nde", "1ère", "Terminale",
           "1ère année", "2ème année", "3ème année"]
# indices dans la liste LISTE_RANGS de l'application : Bronze I, Bronze III, Argent I, Argent IV, Or III, Platine II,
# Diamant I, Héroïque I, Maître I, Grand Maître II, Master III, Leadership
RANGS_REQUIS = [0, 2, 5, 8, 12, 16, 20, 25, 30, 36, 42, 50]


def normaliser_classe(texte):
    """'6eme', '6ème', '1ere année', 'terminale' … -> libellé canonique de NIVEAUX ; None si la classe n'est pas reconnue."""
    t = unicodedata.normalize("NFD", str(texte or "")).encode("ascii", "ignore").decode().lower().strip()
    t = re.sub(r"\s+", " ", t)
    if not t:
        return None
    if "annee" in t or "annee" in t.replace("é", "e"):
        m = re.match(r"([123])", t)
        return {"1": "1ère année", "2": "2ème année", "3": "3ème année"}.get(m.group(1)) if m else None
    if t in ("cp", "ce1", "ce2", "cm1", "cm2"):
        return t.upper()
    if t.startswith("term"):
        return "Terminale"
    if t.startswith("2nd"):
        return "2nde"
    m = re.match(r"([1-6])\s*(e|er|ere|eme|re)?$", t)
    if m:
        return {"6": "6ème", "5": "5ème", "4": "4ème", "3": "3ème", "1": "1ère"}.get(m.group(1))
    return None


# ----------------------------------------------------------------------------------------------
# Utilitaires : bornes selon la classe (c = indice dans NIVEAUX)
# ----------------------------------------------------------------------------------------------
def _borne(c, d):
    """Taille des nombres : CP < 20 … CM2 ≈ 100 000, augmente un peu avec la difficulté."""
    base = [18, 80, 600, 5000, 40000][min(c, 4)]
    return int(base * (1 + 0.25 * (d - 1)))


def _mil(n):
    return M._mil(n)


# ----------------------------------------------------------------------------------------------
# GÉNÉRATEURS — PRIMAIRE (CP à CM2)
# ----------------------------------------------------------------------------------------------
def p_addsub(d, c):
    B = _borne(c, d)
    a, b = random.randint(2, B), random.randint(2, B)
    if random.random() < 0.5:
        return _num_q(f"Calcule : ${_mil(a)} + {_mil(b)}$.", a + b, f"${_mil(a)} + {_mil(b)} = {_mil(a + b)}$.", "Addition")
    a, b = max(a, b), min(a, b)
    return _num_q(f"Calcule : ${_mil(a)} - {_mil(b)}$.", a - b, f"${_mil(a)} - {_mil(b)} = {_mil(a - b)}$.", "Soustraction")


def p_tables(d, c):
    pool = {0: [2, 5, 10], 1: [2, 3, 4, 5, 10], 2: list(range(2, 10)), 3: list(range(2, 10)), 4: list(range(2, 13))}[min(c, 4)]
    a = random.choice(pool)
    b = random.randint(2, 10 if c < 3 else 12)
    if c >= 3 and random.random() < 0.5:
        x = random.randint(11, 9 * d + 40)
        return _num_q(f"Calcule : ${x} \\times {a}$.", x * a, f"${x} \\times {a} = {x * a}$.", "Multiplication")
    return _num_q(f"Combien font ${a} \\times {b}$ ?", a * b, f"${a} \\times {b} = {a * b}$ (table de {a}).", "Tables")


def p_division(d, c):
    q, b = random.randint(2, 9 + 3 * d), random.randint(2, 9)
    if random.random() < 0.5 or c < 4:
        return _num_q(f"Combien font ${q * b} \\div {b}$ ?", q, f"${q * b} \\div {b} = {q}$ car ${b} \\times {q} = {q * b}$.", "Division")
    r = random.randint(1, b - 1)
    return _num_q(f"Dans la division de ${q * b + r}$ par ${b}$, quel est le reste ?", r,
                  f"${q * b + r} = {b} \\times {q} + {r}$ avec $0 \\leq {r} < {b}$.", "Division")


def p_position(d, c):
    n = random.randint(10 ** (1 + min(c, 3)), 10 ** (2 + min(c, 3)) - 1)
    s = str(n)
    noms = ["unités", "dizaines", "centaines", "milliers", "dizaines de milliers"]
    k = random.randint(0, min(len(s) - 1, 4))
    return _num_q(f"Quel est le chiffre des {noms[k]} dans ${_mil(n)}$ ?", int(s[-1 - k]),
                  f"En lisant ${_mil(n)}$ de droite à gauche, le chiffre des {noms[k]} est ${s[-1 - k]}$.", "Numération")


def p_comparer(d, c):
    B = _borne(c, d)
    nombres = random.sample(range(1, B + 1), 4)
    plus = max(nombres)
    return _construire("Quel est le plus grand de ces nombres ?\n$" + " ;\\; ".join(_mil(x) for x in nombres) + "$", _mil(plus),
                       [_mil(x) for x in nombres if x != plus], f"On compare les chiffres de gauche à droite : ${_mil(plus)}$ est le plus grand.", "Comparer")


def p_mesures(d, c):
    t = random.choice(["m", "kg", "L", "h"] if c >= 2 else ["m", "h"])
    k = random.randint(2, 9)
    if t == "m":
        return _num_q(f"${k}$ m = … cm", k * 100, f"$1\\,\\text{{m}} = 100\\,\\text{{cm}}$ donc ${k}\\,\\text{{m}} = {k * 100}\\,\\text{{cm}}$.", "Mesures", "cm")
    if t == "kg":
        return _num_q(f"${k}$ kg = … g", k * 1000, f"$1\\,\\text{{kg}} = 1000\\,\\text{{g}}$ donc ${k}\\,\\text{{kg}} = {k * 1000}\\,\\text{{g}}$.", "Mesures", "g")
    if t == "L":
        return _num_q(f"${k}$ L = … mL", k * 1000, f"$1\\,\\text{{L}} = 1000\\,\\text{{mL}}$ donc ${k}\\,\\text{{L}} = {k * 1000}\\,\\text{{mL}}$.", "Mesures", "mL")
    return _num_q(f"${k}$ heures = … minutes", k * 60, f"$1\\,\\text{{h}} = 60\\,\\text{{min}}$ donc ${k}\\,\\text{{h}} = {k * 60}\\,\\text{{min}}$.", "Mesures", "min")


def p_monnaie(d, c):
    obj = random.choice(["un cahier", "un stylo", "un pain", "une règle", "un jus"])
    pa, pb = random.choice([50, 75, 100, 125, 150, 200, 250]), random.choice([25, 50, 75, 100, 300])
    payer = random.choice([500, 1000])
    if random.random() < 0.5:
        return _num_q(f"Tu achètes {obj} à ${pa}$ francs et une gomme à ${pb}$ francs. Combien dois-tu payer en tout ?", pa + pb,
                      f"${pa} + {pb} = {pa + pb}$ francs.", "Problèmes", "francs")
    return _num_q(f"Tu donnes ${payer}$ francs pour {obj} à ${pa}$ francs. Combien le vendeur te rend-il ?", payer - pa,
                  f"${payer} - {pa} = {payer - pa}$ francs.", "Problèmes", "francs")


def p_geometrie(d, c):
    a, b = random.randint(2, 6 + 2 * d), random.randint(2, 6 + 2 * d)
    t = random.choice(["perim", "carre", "cotes"]) if c >= 2 else random.choice(["cotes", "carre"])
    if t == "perim":
        return _num_q(f"Quel est le périmètre d'un rectangle de longueur ${a + b}$ cm et de largeur ${b}$ cm ?", 2 * (a + 2 * b),
                      f"$P = 2 \\times (L + l) = 2 \\times ({a + b} + {b}) = {2 * (a + 2 * b)}$ cm.", "Géométrie", "cm")
    if t == "carre":
        return _num_q(f"Un carré a un côté de ${a}$ cm. Quel est son périmètre ?", 4 * a, f"$4 \\times {a} = {4 * a}$ cm.", "Géométrie", "cm")
    n, nom = random.choice([(3, "un triangle"), (4, "un carré"), (5, "un pentagone"), (6, "un hexagone")])
    return _num_q(f"Combien de côtés possède {nom} ?", n, f"{nom.capitalize()} a ${n}$ côtés.", "Géométrie")


def p_fraction(d, c):
    den = random.choice([2, 3, 4, 5, 10])
    tot = den * random.randint(2, 4 + 2 * d)
    return _num_q(f"Combien font $\\dfrac{{1}}{{{den}}}$ de ${tot}$ ?", tot // den,
                  f"Prendre $\\dfrac{{1}}{{{den}}}$ de ${tot}$, c'est diviser par ${den}$ : ${tot} \\div {den} = {tot // den}$.", "Fractions")


def p_probleme(d, c):
    a, b = random.randint(3, 8 + 4 * d), random.randint(2, 6)
    t = random.choice(["sacs", "partage"])
    if t == "sacs":
        return _num_q(f"Il y a ${b}$ sacs de ${a}$ mangues chacun. Combien de mangues y a-t-il en tout ?", a * b,
                      f"${b} \\times {a} = {a * b}$ mangues.", "Problèmes")
    return _num_q(f"${a * b}$ élèves se répartissent en groupes de ${b}$. Combien y a-t-il de groupes ?", a,
                  f"${a * b} \\div {b} = {a}$ groupes.", "Problèmes")


def p_decimaux(d, c):
    a, b = random.randint(11, 99) / 10, random.randint(11, 99) / 10
    return _num_q(f"Calcule : ${_n(a)} + {_n(b)}$.", round(a + b, 1), f"${_n(a)} + {_n(b)} = {_n(round(a + b, 1))}$ (on aligne les virgules).", "Décimaux")


# ----------------------------------------------------------------------------------------------
# GÉNÉRATEURS — COLLÈGE
# ----------------------------------------------------------------------------------------------
def c_relatifs(d, c):
    a, b = random.randint(-9 - 3 * d, 9 + 3 * d), random.randint(-9 - 3 * d, 9 + 3 * d)
    if random.random() < 0.5:
        return _num_q(f"Calcule : $({a}) + ({b})$.", a + b, f"${a} + ({b}) = {a + b}$.", "Nombres relatifs")
    return _num_q(f"Calcule : $({a}) \\times ({b})$.", a * b, f"Règle des signes : ${a} \\times ({b}) = {a * b}$.", "Nombres relatifs")


def c_priorites(d, c):
    a, b, e = random.randint(2, 9), random.randint(2, 9), random.randint(2, 9)
    return _num_q(f"Calcule : ${a} + {b} \\times {e}$.", a + b * e, f"La multiplication est prioritaire : ${a} + {b * e} = {a + b * e}$.", "Priorités")


def c_proportion(d, c):
    k, n = random.randint(2, 9), random.randint(2, 6)
    p = random.choice([10, 20, 25, 50])
    t = random.choice(["prop", "pct"])
    if t == "prop":
        return _num_q(f"${k}$ cahiers coûtent ${k * 150}$ francs. Combien coûtent ${k + n}$ cahiers ?", (k + n) * 150,
                      f"Un cahier coûte $150$ francs : ${k + n} \\times 150 = {(k + n) * 150}$ francs.", "Proportionnalité", "francs")
    v = random.choice([200, 400, 800, 1000])
    return _num_q(f"Un article coûte ${v}$ francs. Il baisse de ${p}\\,\\%$. Quel est le nouveau prix ?", v - v * p // 100,
                  f"Réduction : ${v} \\times \\dfrac{{{p}}}{{100}} = {v * p // 100}$ ; nouveau prix ${v - v * p // 100}$ francs.", "Pourcentages", "francs")


def c_aires(d, c):
    t = random.choice(["rect", "tri", "disque", "peri_disque"])
    a, b = random.randint(3, 12), random.randint(3, 12)
    if t == "rect":
        return _num_q(f"Quelle est l'aire d'un rectangle de ${a}$ cm sur ${b}$ cm ?", a * b, f"$\\mathcal A = L \\times l = {a} \\times {b} = {a * b}$ cm$^2$.", "Aires", "cm^2")
    if t == "tri":
        return _num_q(f"Quelle est l'aire d'un triangle de base ${2 * a}$ cm et de hauteur ${b}$ cm ?", a * b,
                      f"$\\mathcal A = \\dfrac{{b \\times h}}{{2}} = \\dfrac{{{2 * a} \\times {b}}}{{2}} = {a * b}$ cm$^2$.", "Aires", "cm^2")
    r = random.randint(2, 9)
    if t == "disque":
        return _construire(f"Quelle est l'aire d'un disque de rayon ${r}$ cm (en fonction de $\\pi$) ?", f"{r * r}\\pi",
                           [f"{2 * r}\\pi", f"{r}\\pi", f"{r * r * 2}\\pi"], f"$\\mathcal A = \\pi r^2 = {r * r}\\pi$ cm$^2$.", "Aires")
    return _construire(f"Quel est le périmètre d'un cercle de rayon ${r}$ cm (en fonction de $\\pi$) ?", f"{2 * r}\\pi",
                       [f"{r * r}\\pi", f"{r}\\pi", f"{4 * r}\\pi"], f"$P = 2\\pi r = {2 * r}\\pi$ cm.", "Périmètres")


def c_pythagore(d, c):
    a, b, h = random.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (7, 24, 25), (20, 21, 29)])
    if random.random() < 0.5:
        return _num_q(f"Un triangle est rectangle avec des côtés de l'angle droit de ${a}$ cm et ${b}$ cm. Quelle est la longueur de l'hypoténuse ?", h,
                      f"Pythagore : $h^2 = {a}^2 + {b}^2 = {a * a + b * b}$ donc $h = {h}$ cm.", "Pythagore", "cm")
    return _num_q(f"Un triangle rectangle a une hypoténuse de ${h}$ cm et un côté de ${a}$ cm. Quelle est la longueur de l'autre côté ?", b,
                  f"$b^2 = {h}^2 - {a}^2 = {h * h - a * a}$ donc $b = {b}$ cm.", "Pythagore", "cm")


def c_thales(d, c):
    k = random.randint(2, 4)
    a, b = random.randint(2, 6), random.randint(3, 8)
    return _num_q(f"Dans un triangle $ABC$, $M\\in[AB]$ et $N\\in[AC]$ avec $(MN)\\parallel(BC)$. $AM = {a}$, $AB = {a * k}$, $MN = {b}$. Que vaut $BC$ ?", b * k,
                  f"Thalès : $\\dfrac{{AM}}{{AB}} = \\dfrac{{MN}}{{BC}}$ donc $BC = {b} \\times \\dfrac{{{a * k}}}{{{a}}} = {b * k}$.", "Thalès")


def c_stats(d, c):
    n = random.randint(4, 6)
    liste = [random.randint(4, 18) for _ in range(n)]
    t = random.choice(["moy", "med", "etendue"])
    if t == "moy":
        liste[-1] += (-sum(liste)) % n
        m = sum(liste) // n
        return _num_q("Quelle est la moyenne de la série : $" + " ;\\; ".join(map(str, liste)) + "$ ?", m, f"Somme : ${sum(liste)}$, divisée par ${n}$ : ${m}$.", "Statistiques")
    if t == "med":
        liste = liste[:5] if len(liste) >= 5 else liste + [random.randint(4, 18)]
        liste = liste[:5]
        s = sorted(liste)
        return _num_q("Quelle est la médiane de la série : $" + " ;\\; ".join(map(str, liste)) + "$ ?", s[2],
                      "On range : $" + " ;\\; ".join(map(str, s)) + f"$, la valeur centrale est ${s[2]}$.", "Statistiques")
    return _num_q("Quelle est l'étendue de la série : $" + " ;\\; ".join(map(str, liste)) + "$ ?", max(liste) - min(liste),
                  f"$\\text{{étendue}} = {max(liste)} - {min(liste)} = {max(liste) - min(liste)}$.", "Statistiques")


def c_proba(d, c):
    r, b, v = random.randint(2, 6), random.randint(2, 6), random.randint(1, 5)
    n = r + b + v
    f = Fraction(r, n)
    return _construire(f"Un sac contient ${r}$ boules rouges, ${b}$ bleues et ${v}$ vertes. On tire une boule au hasard. Quelle est la probabilité qu'elle soit rouge ?",
                       _n(f), [_n(Fraction(b, n)), _n(Fraction(v, n)), _n(Fraction(r, r + b)), _n(Fraction(n - r, n))],
                       f"$P = \\dfrac{{\\text{{cas favorables}}}}{{\\text{{cas possibles}}}} = \\dfrac{{{r}}}{{{n}}}$.", "Probabilités")


def c_trigo(d, c):
    a, b, h = random.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)])
    t, num, den = random.choice([("cos", b, h), ("sin", a, h), ("tan", a, b)])
    nom = {"cos": "\\dfrac{\\text{adjacent}}{\\text{hypoténuse}}", "sin": "\\dfrac{\\text{opposé}}{\\text{hypoténuse}}", "tan": "\\dfrac{\\text{opposé}}{\\text{adjacent}}"}[t]
    f = Fraction(num, den)
    return _construire(f"Dans un triangle rectangle, l'angle $\\alpha$ a pour côté opposé ${a}$, côté adjacent ${b}$ et hypoténuse ${h}$. Que vaut $\\{t}\\alpha$ ?",
                       _n(f), [_n(Fraction(a, h)), _n(Fraction(b, h)), _n(Fraction(a, b)), _n(Fraction(b, a))],
                       f"$\\{t}\\alpha = {nom} = \\dfrac{{{num}}}{{{den}}}$.", "Trigonométrie")


def c_fonctions(d, c):
    a, b, x = random.randint(2, 6), random.randint(-8, 8), random.randint(-4, 6)
    return _num_q(f"Soit $f(x) = {a}x {'+' if b >= 0 else '-'} {abs(b)}$. Calcule $f({x})$.", a * x + b,
                  f"$f({x}) = {a} \\times ({x}) {'+' if b >= 0 else '-'} {abs(b)} = {a * x + b}$.", "Fonctions")


def c_volumes(d, c):
    a, b, h = random.randint(2, 9), random.randint(2, 9), random.randint(2, 9)
    t = random.choice(["pave", "cube", "cyl"])
    if t == "pave":
        return _num_q(f"Quel est le volume d'un pavé droit de ${a}$ cm sur ${b}$ cm sur ${h}$ cm ?", a * b * h, f"$V = {a} \\times {b} \\times {h} = {a * b * h}$ cm$^3$.", "Volumes", "cm^3")
    if t == "cube":
        return _num_q(f"Quel est le volume d'un cube d'arête ${a}$ cm ?", a ** 3, f"$V = {a}^3 = {a ** 3}$ cm$^3$.", "Volumes", "cm^3")
    return _construire(f"Quel est le volume d'un cylindre de rayon ${a}$ cm et de hauteur ${h}$ cm (en fonction de $\\pi$) ?", f"{a * a * h}\\pi",
                       [f"{2 * a * h}\\pi", f"{a * h}\\pi", f"{a * a * h * 2}\\pi"], f"$V = \\pi r^2 h = {a * a * h}\\pi$ cm$^3$.", "Volumes")


def c_inequation(d, c):
    a, b, x = random.randint(2, 6), random.randint(1, 12), random.randint(2, 9)
    c2 = a * x + b
    return _construire(f"Résous : ${a}x + {b} < {c2}$.", f"x < {x}", [f"x > {x}", f"x < {x + b}", f"x < {c2 - b + a}"],
                       f"${a}x < {c2} - {b} = {c2 - b}$ donc $x < {x}$ (on divise par ${a} > 0$).", "Inéquations")


def c_developpement(d, c):
    a, b = random.randint(2, 7), random.randint(1, 9)
    return _construire(f"Développe : $({a}x + {b})^2$.", f"{a * a}x^2 + {2 * a * b}x + {b * b}",
                       [f"{a * a}x^2 + {b * b}", f"{a}x^2 + {2 * a * b}x + {b * b}", f"{a * a}x^2 + {a * b}x + {b * b}"],
                       f"$(a+b)^2 = a^2 + 2ab + b^2$ avec $a = {a}x$ et $b = {b}$.", "Identités remarquables")


# ----------------------------------------------------------------------------------------------
# GÉNÉRATEURS — LYCÉE
# ----------------------------------------------------------------------------------------------
def l_second_degre(d, c):
    x1, x2 = random.sample(range(-6, 8), 2)
    S, P = x1 + x2, x1 * x2
    t = random.choice(["somme", "disc", "racines"])
    b, cc = -S, P
    eq = "x^2" + ("" if b == 0 else (f" {'+' if b > 0 else '-'} {'' if abs(b) == 1 else abs(b)}x")) + ("" if cc == 0 else f" {'+' if cc > 0 else '-'} {abs(cc)}")
    if t == "disc":
        return _num_q(f"Calcule le discriminant de ${eq} = 0$.", b * b - 4 * cc, f"$\\Delta = b^2 - 4ac = {b * b} - {4 * cc} = {b * b - 4 * cc}$.", "Second degré")
    if t == "somme":
        return _num_q(f"Quelle est la somme des racines de ${eq} = 0$ ?", S, f"$x_1 + x_2 = -\\dfrac{{b}}{{a}} = {S}$.", "Second degré")
    lo, hi = sorted((x1, x2))
    return _construire(f"Résous ${eq} = 0$.", f"\\{{{lo} ; {hi}\\}}", [f"\\{{{-lo} ; {-hi}\\}}", f"\\{{{lo} ; {-hi}\\}}", f"\\{{{lo + 1} ; {hi + 1}\\}}"],
                       f"$\\Delta = {b * b - 4 * cc} = {(x1 - x2) ** 2}$ : les racines sont ${lo}$ et ${hi}$.", "Second degré")


def l_suites(d, c):
    u0, r = random.randint(-3, 9), random.randint(2, 6)
    n = random.randint(5, 12)
    if random.random() < 0.5:
        return _num_q(f"$(u_n)$ est arithmétique de premier terme $u_0 = {u0}$ et de raison ${r}$. Calcule $u_{{{n}}}$.", u0 + n * r,
                      f"$u_n = u_0 + nr$ donc $u_{{{n}}} = {u0} + {n} \\times {r} = {u0 + n * r}$.", "Suites")
    q = random.choice([2, 3])
    n = random.randint(3, 6)
    return _num_q(f"$(v_n)$ est géométrique de premier terme $v_0 = 2$ et de raison ${q}$. Calcule $v_{{{n}}}$.", 2 * q ** n,
                  f"$v_n = v_0 q^n$ donc $v_{{{n}}} = 2 \\times {q}^{{{n}}} = {2 * q ** n}$.", "Suites")


def l_exp_ln(d, c):
    k = random.randint(2, 9)
    t = random.choice(["ln", "exp", "der"])
    if t == "ln":
        return _construire(f"Simplifie : $\\ln(e^{{{k}}})$.", f"{k}", [f"e^{{{k}}}", f"{k}e", f"{k + 1}"], f"$\\ln(e^x) = x$ donc $\\ln(e^{{{k}}}) = {k}$.", "Logarithme")
    if t == "exp":
        return _construire(f"Simplifie : $e^{{{k}}} \\times e^{{-{k - 1}}}$.", "e", [f"e^{{{2 * k - 1}}}", "1", f"e^{{{k}}}"], f"$e^a e^b = e^{{a+b}}$ : $e^{{{k} - {k - 1}}} = e$.", "Exponentielle")
    return _construire(f"Dérive $f(x) = e^{{{k}x}}$.", f"{k}e^{{{k}x}}", [f"e^{{{k}x}}", f"{k}xe^{{{k}x}}", f"e^{{{k - 1}x}}"],
                       f"$(e^{{u}})' = u'e^{{u}}$ avec $u = {k}x$.", "Exponentielle")


def l_trigo(d, c):
    t = random.choice([("\\cos\\dfrac{\\pi}{3}", "\\dfrac{1}{2}", ["\\dfrac{\\sqrt3}{2}", "\\dfrac{\\sqrt2}{2}", "1"]),
                       ("\\sin\\dfrac{\\pi}{6}", "\\dfrac{1}{2}", ["\\dfrac{\\sqrt3}{2}", "\\dfrac{\\sqrt2}{2}", "0"]),
                       ("\\cos\\dfrac{\\pi}{6}", "\\dfrac{\\sqrt3}{2}", ["\\dfrac{1}{2}", "\\dfrac{\\sqrt2}{2}", "1"]),
                       ("\\sin\\dfrac{\\pi}{4}", "\\dfrac{\\sqrt2}{2}", ["\\dfrac{1}{2}", "\\dfrac{\\sqrt3}{2}", "1"]),
                       ("\\cos\\pi", "-1", ["0", "1", "\\dfrac{1}{2}"]), ("\\sin\\dfrac{\\pi}{2}", "1", ["0", "-1", "\\dfrac{1}{2}"])])
    return _construire(f"Que vaut ${t[0]}$ ?", t[1], t[2], "Valeurs remarquables du cercle trigonométrique.", "Trigonométrie")


def l_denombrement(d, c):
    n, k = random.randint(5, 9), random.randint(2, 3)
    v = math.comb(n, k)
    return _num_q(f"De combien de façons peut-on choisir ${k}$ élèves parmi ${n}$ (sans tenir compte de l'ordre) ?", v,
                  f"$\\dbinom{{{n}}}{{{k}}} = {v}$.", "Dénombrement", classe="Activité")


def l_vecteurs(d, c):
    ux, uy, vx, vy = (random.randint(-5, 6) for _ in range(4))
    t = random.choice(["scal", "norme"])
    if t == "scal":
        return _num_q(f"Calcule le produit scalaire $\\vec u\\cdot\\vec v$ avec $\\vec u({ux};{uy})$ et $\\vec v({vx};{vy})$.", ux * vx + uy * vy,
                      f"$\\vec u\\cdot\\vec v = xx' + yy' = {ux * vx} + {uy * vy} = {ux * vx + uy * vy}$.", "Vecteurs")
    a, b = random.choice([(3, 4), (5, 12), (6, 8), (8, 15)])
    return _num_q(f"Quelle est la norme du vecteur $\\vec w({a};{b})$ ?", int(math.hypot(a, b)),
                  f"$\\|\\vec w\\| = \\sqrt{{{a}^2 + {b}^2}} = \\sqrt{{{a * a + b * b}}} = {int(math.hypot(a, b))}$.", "Vecteurs")


def l_probas_cond(d, c):
    pa, pb = random.choice([(0.4, 0.5), (0.6, 0.5), (0.3, 0.2), (0.5, 0.4)])
    return _construire(f"$A$ et $B$ sont indépendants avec $P(A) = {_n(pa)}$ et $P(B) = {_n(pb)}$. Que vaut $P(A\\cap B)$ ?", _n(round(pa * pb, 2)),
                       [_n(round(pa + pb, 2)), _n(round(pa * pb * 2, 2)), _n(round(abs(pa - pb), 2))], "Si $A$ et $B$ sont indépendants : $P(A\\cap B) = P(A)\\,P(B)$.", "Probabilités")


# ----------------------------------------------------------------------------------------------
# GÉNÉRATEURS — UNIVERSITÉ (MPC)
# ----------------------------------------------------------------------------------------------
def u_matrice(d, c):
    a, b, e, f = (random.randint(-4, 6) for _ in range(4))
    return _num_q(f"Calcule le déterminant de $\\begin{{pmatrix}} {a} & {b} \\\\ {e} & {f} \\end{{pmatrix}}$.", a * f - b * e,
                  f"$\\det = ad - bc = {a}\\times({f}) - ({b})\\times({e}) = {a * f - b * e}$.", "Algèbre linéaire")


def u_edo(d, c):
    k = random.randint(2, 6)
    return _construire(f"Quelles sont les solutions de $y' = {k}y$ ?", f"y = Ce^{{{k}x}}", [f"y = Ce^{{-{k}x}}", f"y = {k}x + C", f"y = Ce^{{x/{k}}}"],
                       f"Équation linéaire d'ordre 1 : $y' = ay \\Rightarrow y = Ce^{{ax}}$ avec $a = {k}$.", "Équations différentielles")


def u_series(d, c):
    n = random.randint(4, 9)
    return _num_q(f"Calcule $\\displaystyle\\sum_{{k=1}}^{{{n}}} k$.", n * (n + 1) // 2, f"$\\dfrac{{n(n+1)}}{{2}} = \\dfrac{{{n} \\times {n + 1}}}{{2}} = {n * (n + 1) // 2}$.", "Séries")


# ----------------------------------------------------------------------------------------------
# CATALOGUE DES ACTIVITÉS : cle -> (nom, icône, description, générateur(d, c))
# Les générateurs de modules_defis sont réutilisés tels quels pour les activités avancées.
# ----------------------------------------------------------------------------------------------
def _m(fct):
    return lambda d, c: fct(d)


CATALOGUE = {
    # primaire
    "p_calcul": ("Calcul Mental Éclair", "⚡", "Calcule vite, sans calculatrice : chaque seconde compte.", lambda d, c: M.a_calcul_mental(max(1, min(d, 2 if c < 3 else 3)))
                 if c >= 3 else random.choice([p_addsub, p_tables])(d, c)),
    "p_addsub": ("Additions & Soustractions", "➕", "Calculer juste avec des nombres de ta classe.", p_addsub),
    "p_tables": ("Tables de Multiplication", "✖️", "Les tables, jusqu'à les connaître par cœur.", p_tables),
    "p_division": ("Divisions", "➗", "Partager équitablement, avec ou sans reste.", p_division),
    "p_position": ("Numération", "🔢", "Unités, dizaines, centaines : où est chaque chiffre ?", p_position),
    "p_comparer": ("Comparer & Ranger", "↕️", "Quel est le plus grand ? Le plus petit ?", p_comparer),
    "p_mesures": ("Mesures & Durées", "📏", "Mètres, grammes, litres, heures : convertir sans se tromper.", p_mesures),
    "p_monnaie": ("Problèmes de la Vie", "🛒", "Acheter, rendre la monnaie, partager en francs comoriens.", p_monnaie),
    "p_geo": ("Figures & Périmètres", "📐", "Côtés, carrés et rectangles.", p_geometrie),
    "p_fraction": ("Fractions Simples", "🍰", "Moitié, tiers, quart : prendre une part.", p_fraction),
    "p_probleme": ("Mangues & Groupes", "🥭", "Des problèmes à une opération.", p_probleme),
    "p_decimaux": ("Nombres Décimaux", "🔹", "Additionner avec des virgules.", p_decimaux),
    # collège
    "c_calcul": ("Calcul Mental Éclair", "⚡", "Calcule vite, sans calculatrice : chaque seconde compte.", _m(M.a_calcul_mental)),
    "c_prio": ("Priorités de Calcul", "🧮", "Parenthèses, puissances, ×, ÷ puis + et −.", c_priorites),
    "c_rel": ("Nombres Relatifs", "±", "Additions et produits avec les signes.", c_relatifs),
    "c_frac": ("Fractions & Proportions", "🍰", "Fractions, pourcentages, proportionnalité.", lambda d, c: random.choice([M.a_fractions(d), c_proportion(d, c)])),
    "c_prop": ("Pourcentages & Prix", "🏷️", "Réductions, hausses et règle de trois.", c_proportion),
    "c_eq": ("Équations du 1er Degré", "⚖️", "Isoler l'inconnue et résoudre.", _m(M.a_equation)),
    "c_ineq": ("Inéquations", "📉", "Résoudre et lire le sens de l'inégalité.", c_inequation),
    "c_puiss": ("Puissances & Racines", "√", "Exposants, racines carrées et règles de calcul.", _m(M.a_puissances)),
    "c_dev": ("Développer & Factoriser", "✳️", "Identités remarquables et double distributivité.", c_developpement),
    "c_aires": ("Aires & Périmètres", "📐", "Rectangle, triangle, disque.", c_aires),
    "c_pyth": ("Théorème de Pythagore", "📏", "Calculer une longueur dans un triangle rectangle.", c_pythagore),
    "c_thales": ("Théorème de Thalès", "🔺", "Droites parallèles et proportions.", c_thales),
    "c_stats": ("Statistiques", "📊", "Moyenne, médiane, étendue.", c_stats),
    "c_proba": ("Probabilités", "🎲", "Cas favorables sur cas possibles.", c_proba),
    "c_trigo": ("Trigonométrie", "📐", "Cosinus, sinus, tangente dans le triangle rectangle.", c_trigo),
    "c_fonc": ("Fonctions", "📈", "Images, antécédents, fonctions affines.", c_fonctions),
    "c_vol": ("Volumes", "🧊", "Cube, pavé, cylindre.", c_volumes),
    "c_syst": ("Systèmes Linéaires", "🔗", "Plusieurs équations, plusieurs inconnues.", _m(M.a_systemes)),
    # lycée
    "l_sd": ("Second Degré", "∪", "Discriminant, racines, somme et produit.", l_second_degre),
    "l_suites": ("Suites", "🪜", "Arithmétiques et géométriques.", l_suites),
    "l_der": ("Dérivation & Limites", "📈", "Pentes, variations et comportements limites.", _m(M.a_derivation)),
    "l_expln": ("Exponentielle & Logarithme", "ℯ", "Règles de calcul et dérivées.", l_exp_ln),
    "l_trigo": ("Trigonométrie du Cercle", "🎯", "Valeurs remarquables et angles.", l_trigo),
    "l_vec": ("Vecteurs & Produit Scalaire", "🧭", "Coordonnées, normes, orthogonalité.", l_vecteurs),
    "l_denom": ("Dénombrement", "🧩", "Combinaisons et arrangements.", l_denombrement),
    "l_proba": ("Probabilités Avancées", "🎲", "Indépendance et probabilités conditionnelles.", l_probas_cond),
    "l_comp": ("Nombres Complexes", "🌀", "Le plan complexe et ses calculs.", _m(M.a_complexes)),
    "l_int": ("Calcul Intégral", "∫", "Primitives, aires et intégrales.", _m(M.a_integrale)),
    "l_meca": ("Mécanique du Point", "🎯", "Forces, mouvements et énergie.", _m(M.a_mecanique)),
    "l_elec": ("Électrostatique", "⚡", "Charges, champs et potentiels.", _m(M.a_electro)),
    # université
    "u_mat": ("Algèbre Linéaire", "▦", "Déterminants et matrices.", u_matrice),
    "u_edo": ("Équations Différentielles", "〰️", "Résoudre y' = ay et plus.", u_edo),
    "u_ser": ("Sommes & Séries", "Σ", "Sommes finies et formules classiques.", u_series),
    "u_thermo": ("Thermodynamique Appliquée", "🔥", "Chaleur, travail et rendement.", _m(M.a_thermo)),
    "u_optique": ("Optique Géométrique", "🔭", "Lentilles, miroirs et rayons.", _m(M.a_optique)),
    "u_vect": ("Théorèmes Vectoriels", "🧭", "Circulation, flux, divergence.", _m(M.a_vectoriel)),
    "u_quant": ("Physique Quantique 101", "⚛️", "Les bases du monde quantique.", _m(M.a_quantique)),
}

# Liste des activités PROPRE À CHAQUE CLASSE, dans l'ordre de déblocage
ACTIVITES_CLASSE = {
    "CP": ["p_addsub", "p_comparer", "p_position", "p_mesures", "p_geo", "p_monnaie", "p_tables", "p_fraction"],
    "CE1": ["p_addsub", "p_tables", "p_comparer", "p_position", "p_monnaie", "p_mesures", "p_geo", "p_division", "p_fraction"],
    "CE2": ["p_calcul", "p_addsub", "p_tables", "p_division", "p_position", "p_mesures", "p_monnaie", "p_geo", "p_fraction", "p_probleme"],
    "CM1": ["p_calcul", "p_tables", "p_division", "p_position", "p_decimaux", "p_fraction", "p_mesures", "p_geo", "p_probleme", "p_monnaie"],
    "CM2": ["p_calcul", "p_tables", "p_division", "p_decimaux", "p_fraction", "p_mesures", "p_geo", "p_probleme", "c_rel", "c_prio", "c_prop"],
    "6ème": ["c_calcul", "c_prio", "c_frac", "c_prop", "c_aires", "c_eq", "c_stats", "c_vol", "c_fonc", "c_proba"],
    "5ème": ["c_calcul", "c_rel", "c_prio", "c_frac", "c_eq", "c_aires", "c_stats", "c_prop", "c_vol", "c_proba"],
    "4ème": ["c_calcul", "c_rel", "c_eq", "c_puiss", "c_pyth", "c_thales", "c_fonc", "c_stats", "c_proba", "c_vol"],
    "3ème": ["c_calcul", "c_eq", "c_ineq", "c_dev", "c_puiss", "c_pyth", "c_thales", "c_trigo", "c_syst", "c_fonc", "c_proba", "c_vol"],
    "2nde": ["c_calcul", "c_eq", "c_ineq", "c_dev", "l_sd", "c_fonc", "l_vec", "c_proba", "c_stats", "c_syst"],
    "1ère": ["l_sd", "l_suites", "l_der", "l_trigo", "l_vec", "l_proba", "l_denom", "l_expln", "c_syst", "l_meca"],
    "Terminale": ["l_der", "l_suites", "l_expln", "l_int", "l_comp", "l_denom", "l_proba", "l_trigo", "l_meca", "l_elec", "u_mat"],
    "1ère année": ["l_der", "l_int", "l_comp", "u_mat", "u_edo", "u_ser", "l_meca", "l_elec", "u_thermo", "u_optique"],
    "2ème année": ["l_int", "l_comp", "u_mat", "u_edo", "u_ser", "u_thermo", "u_optique", "l_elec", "u_vect", "u_quant"],
    "3ème année": ["u_mat", "u_edo", "u_ser", "u_thermo", "u_optique", "u_vect", "u_quant", "l_comp", "l_int", "l_elec", "l_meca", "l_der"],
}


# ----------------------------------------------------------------------------------------------
# CASSE-TÊTE : 3 sujets par classe
# ----------------------------------------------------------------------------------------------
def ct_suite(d, c):
    pas, dep = random.randint(2, 4 + c + d), random.randint(1, 9)
    termes = [dep + i * pas for i in range(5)]
    manque = random.randint(1, 3)
    aff = ["?" if i == manque else str(t) for i, t in enumerate(termes)]
    return _num_q("Quel nombre remplace le « ? » dans la suite : $" + " ,\\; ".join(aff) + "$ ?", termes[manque],
                  f"On ajoute ${pas}$ à chaque fois : le terme manquant est ${termes[manque]}$.", "Suites logiques", classe="Casse-tête")


def ct_suite2(d, c):
    a = random.randint(1, 4)
    termes = [(n * (n + a)) for n in range(1, 6)]
    return _num_q("Quel est le terme suivant : $" + ",\\; ".join(map(str, termes)) + ",\\; \\ldots$ ?", 6 * (6 + a),
                  f"Le terme de rang $n$ vaut $n(n+{a})$ : pour $n = 6$, on obtient ${6 * (6 + a)}$.", "Suites logiques", classe="Casse-tête")


def ct_devinette(d, c):
    n, k = random.randint(3, 12 + 4 * c), random.randint(2, 9)
    t = random.choice(["plus", "double", "moitie"])
    if t == "plus":
        return _num_q(f"Je pense à un nombre. Je lui ajoute ${k}$ et j'obtiens ${n + k}$. Quel est mon nombre ?", n, f"${n + k} - {k} = {n}$.", "Devinettes", classe="Casse-tête")
    if t == "double":
        return _num_q(f"Je pense à un nombre. Je le double et j'ajoute ${k}$ : j'obtiens ${2 * n + k}$. Quel est mon nombre ?", n,
                      f"${2 * n + k} - {k} = {2 * n}$, puis ${2 * n} \\div 2 = {n}$.", "Devinettes", classe="Casse-tête")
    return _num_q(f"Je pense à un nombre. J'en prends la moitié, puis j'ajoute ${k}$ : j'obtiens ${n + k}$. Quel est mon nombre ?", 2 * n,
                  f"${n + k} - {k} = {n}$ est la moitié de mon nombre, donc c'est ${2 * n}$.", "Devinettes", classe="Casse-tête")


def ct_comptage(d, c):
    t = random.choice(["poignees", "carres", "tenues", "pattes"])
    if t == "poignees":
        n = random.randint(3, 6 + d)
        return _num_q(f"${n}$ amis se serrent tous la main une fois. Combien de poignées de main y a-t-il ?", n * (n - 1) // 2,
                      f"Chacun serre ${n - 1}$ mains, mais chaque poignée est comptée deux fois : $\\dfrac{{{n}\\times{n - 1}}}{{2}} = {n * (n - 1) // 2}$.", "Comptage", classe="Casse-tête")
    if t == "carres":
        n = random.randint(2, 4)
        return _num_q(f"Combien de carrés (de toutes tailles) y a-t-il dans une grille de ${n}\\times{n}$ ?", sum(k * k for k in range(1, n + 1)),
                      "On additionne les carrés de chaque taille : $" + " + ".join(f"{k}^2" for k in range(1, n + 1)) + f" = {sum(k * k for k in range(1, n + 1))}$.", "Comptage", classe="Casse-tête")
    if t == "tenues":
        a, b = random.randint(2, 5), random.randint(2, 5)
        return _num_q(f"Tu as ${a}$ tee-shirts et ${b}$ pantalons. Combien de tenues différentes peux-tu composer ?", a * b, f"${a} \\times {b} = {a * b}$ tenues.", "Comptage", classe="Casse-tête")
    p, o = random.randint(2, 6), random.randint(2, 6)
    return _num_q(f"Dans un enclos, il y a ${p}$ chèvres et ${o}$ poules. Combien de pattes y a-t-il en tout ?", 4 * p + 2 * o,
                  f"${p} \\times 4 + {o} \\times 2 = {4 * p + 2 * o}$ pattes.", "Comptage", classe="Casse-tête")


def ct_logique_ages(d, c):
    k = random.choice([2, 3, 4, 5, 6])
    f = random.randint(4, 12)
    return _num_q(f"Le grand frère a ${k}$ ans de plus que sa sœur. Elle a ${f}$ ans. Quel âge aura-t-il dans ${k}$ ans ?", f + 2 * k,
                  f"Âge du frère : ${f} + {k} = {f + k}$ ; dans ${k}$ ans : ${f + 2 * k}$.", "Logique", classe="Casse-tête")


SUJETS_CT = {
    # cle: (nom, icône, description, générateur(d, c))
    "suite": ("Suites logiques", "🔢", "Trouve le nombre qui manque.", ct_suite),
    "suite2": ("Suites mystérieuses", "🌀", "Devine la règle cachée derrière la suite.", ct_suite2),
    "devinette": ("Devinettes de nombres", "🎩", "Remonte le calcul pour retrouver le nombre.", ct_devinette),
    "comptage": ("Défis de comptage", "🧩", "Poignées de main, carrés, tenues : compte malin.", ct_comptage),
    "ages": ("Problèmes de logique", "🧠", "Âges, partages et déductions.", ct_logique_ages),
    "enigme": ("Énigmes algébriques", "🔮", "Trouve l'inconnue cachée derrière l'énigme.", lambda d, c: M._enigme()),
    "paradoxe": ("Paradoxes mathématiques", "🌀", "Des affirmations qui semblent fausses… et pourtant.", lambda d, c: M._casse_tete_paradoxe()),
    "geo": ("Défis géométriques", "📐", "Figures, angles et raisonnements.", lambda d, c: M._geometrie()),
}

CASSE_TETE_CLASSE = {
    "CP": ["suite", "devinette", "comptage"],
    "CE1": ["suite", "devinette", "comptage"],
    "CE2": ["suite", "devinette", "comptage"],
    "CM1": ["suite", "devinette", "ages"],
    "CM2": ["suite2", "devinette", "comptage"],
    "6ème": ["suite2", "ages", "comptage"],
    "5ème": ["suite2", "enigme", "comptage"],
    "4ème": ["enigme", "geo", "comptage"],
    "3ème": ["enigme", "geo", "paradoxe"],
    "2nde": ["enigme", "geo", "paradoxe"],
    "1ère": ["enigme", "paradoxe", "geo"],
    "Terminale": ["enigme", "paradoxe", "geo"],
    "1ère année": ["paradoxe", "enigme", "geo"],
    "2ème année": ["paradoxe", "enigme", "geo"],
    "3ème année": ["paradoxe", "enigme", "geo"],
}


# ----------------------------------------------------------------------------------------------
# API publique
# ----------------------------------------------------------------------------------------------
def activites_de(classe):
    """Liste ordonnée des activités de la classe, avec l'indice de rang requis pour chacune."""
    classe = normaliser_classe(classe)
    if not classe:
        return []
    cles = ACTIVITES_CLASSE[classe]
    return [dict(cle=k, nom=CATALOGUE[k][0], ic=CATALOGUE[k][1], desc=CATALOGUE[k][2], rang=RANGS_REQUIS[i]) for i, k in enumerate(cles)]


def casse_tetes_de(classe):
    classe = normaliser_classe(classe)
    if not classe:
        return []
    return [dict(cle=k, nom=SUJETS_CT[k][0], ic=SUJETS_CT[k][1], desc=SUJETS_CT[k][2]) for k in CASSE_TETE_CLASSE[classe]]


def _finir(q, chapitre=None):
    q = dict(q)
    if chapitre:
        q["chapitre"] = chapitre
    q.setdefault("classe", "Activité")
    return q


def generer_activite_classe(classe, cle, difficulte=1):
    classe = normaliser_classe(classe)
    if not classe or cle not in CATALOGUE or cle not in ACTIVITES_CLASSE[classe]:
        raise ValueError("activité inconnue pour cette classe")
    c = NIVEAUX.index(classe)
    d = max(1, min(5, int(difficulte)))
    nom, _ic, _desc, gen = CATALOGUE[cle]
    return _finir(_sans_erreur(gen, d, c), nom)


def generer_casse_tete_classe(classe, cle):
    classe = normaliser_classe(classe)
    if not classe or cle not in SUJETS_CT or cle not in CASSE_TETE_CLASSE[classe]:
        raise ValueError("casse-tête inconnu pour cette classe")
    c = NIVEAUX.index(classe)
    nom, _ic, _desc, gen = SUJETS_CT[cle]
    return _finir(_sans_erreur(gen, 1 + c // 4, c), nom)


def nom_activite(classe, cle):
    return CATALOGUE[cle][0] if cle in CATALOGUE else str(cle)


def nom_casse_tete(cle):
    return SUJETS_CT[cle][0] if cle in SUJETS_CT else str(cle)
