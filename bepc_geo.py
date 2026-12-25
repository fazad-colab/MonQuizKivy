# -*- coding: utf-8 -*-
"""
bepc_geo.py — correcteur BEPC, STATISTIQUES et ACTIVITÉ GÉOMÉTRIQUE : séries (discrètes, par classes, qualitatives, données brutes),
Pythagore, Thalès, trigonométrie, repère (distance, milieu, vecteurs, droites, médiatrice, centre de gravité, translation, symétrie…),
nature d'un triangle, solides (pyramide, cône, cylindre, tronc), relation de Chasles.
"""
import math
import re
from fractions import Fraction as F

from bepc_alg import MOINS, Num, Poly, comme_intervalle, dec, eval_num, eval_poly, fr, lin_txt, parse, pgcd, poly_txt, sans_carre, sup, txt, txt_facteur
from bepc_num import Sol


def pct(q):
    return (dec(q * 100, 4) or "%.4g" % float(q * 100)) + " %"


def nombre(q):
    q = F(q)
    return fr(q) if q.denominator == 1 else (dec(q, 6) or fr(q))


def sqrt_frac(q):
    """√q pour un rationnel positif q, sous forme de Num."""
    q = F(q)
    if q < 0:
        raise ValueError("racine d'un négatif")
    return Num.racine(q.numerator * q.denominator) / Num.rat(q.denominator) if q.denominator != 1 else Num.racine(int(q))


# ======================================================================================== STATISTIQUES
def tableau_txt(xs, ns, nom_x="xi", nom_n="ni"):
    w = max(len(str(x)) for x in list(xs) + [nom_x]) + 1
    l1 = (nom_x.ljust(6)) + " | " + " | ".join(str(x).rjust(w) for x in xs)
    l2 = (nom_n.ljust(6)) + " | " + " | ".join(str(n).rjust(w) for n in ns)
    return [l1, l2]


def stat_discrete(xs, ns, caractere="note", questions=("total", "mode", "moyenne", "mediane", "etendue"), seuil=None, individu="élève"):
    """Série statistique discrète (valeurs xi, effectifs ni). questions : total, mode, moyenne, mediane, etendue, frequences, cumul, pct_ge, pct_le, freq:<valeur>."""
    xs = [F(str(x).replace(",", ".")) if not isinstance(x, F) else x for x in xs]
    ns = [int(n) for n in ns]
    s = Sol("Série statistique : %s" % caractere, repr((xs, ns)))
    N = sum(ns)
    lx = lambda q: nombre(q)
    for l in tableau_txt([lx(x) for x in xs], ns):
        s.m(l)
    out = {}
    if "total" in questions:
        s.h("Effectif total")
        s.p("L'effectif total est la somme de tous les effectifs.")
        s.m("N = %s = %d" % (" + ".join(str(n) for n in ns), N))
        out["N"] = N
    if "mode" in questions:
        s.h("Mode")
        m = max(ns)
        modes = [lx(x) for x, n in zip(xs, ns) if n == m]
        s.p("Le mode est la valeur du caractère qui a le plus grand effectif. Ici l'effectif maximal est %d, atteint pour %s." % (m, " et ".join(modes)))
        s.fin("mode = %s" % " et ".join(modes)) if False else s.m("mode = %s" % " et ".join(modes))
        out["mode"] = modes
    if "etendue" in questions:
        s.h("Étendue")
        s.p("L'étendue est l'écart entre la plus grande et la plus petite valeur.")
        s.m("étendue = %s − %s = %s" % (lx(max(xs)), lx(min(xs)), lx(max(xs) - min(xs))))
        out["etendue"] = max(xs) - min(xs)
    if "moyenne" in questions:
        s.h("Moyenne")
        s.p("Pour la moyenne d'une série à effectifs, on multiplie chaque valeur par son effectif, on additionne, et on divise par l'effectif total (chaque valeur « compte » autant de fois qu'elle apparaît).")
        prod = " + ".join("%s×%d" % (lx(x) if x >= 0 else "(" + lx(x) + ")", n) for x, n in zip(xs, ns))
        tot = sum(x * n for x, n in zip(xs, ns))
        s.m("moyenne = (%s)/%d" % (prod, N), "         = %s/%d = %s" % (lx(tot), N, lx(tot / N) if (tot / N).denominator == 1 or dec(tot / N, 8) else "%.4f" % float(tot / N)))
        moy = tot / N
        if not dec(moy, 8) and moy.denominator != 1:
            s.m("         ≈ %.2f (valeur approchée au centième)" % float(moy))
        out["moyenne"] = moy
    if "mediane" in questions:
        s.h("Médiane")
        liste = []
        for x, n in zip(xs, ns):
            liste += [x] * n
        s.p("La médiane partage la série ordonnée en deux groupes de même effectif. L'effectif total est %d, %s" % (N, "il est pair : la médiane est la moyenne des valeurs de rang %d et %d." % (N // 2, N // 2 + 1) if N % 2 == 0 else "il est impair : c'est la valeur de rang %d." % ((N + 1) // 2)))
        cum = 0
        cumuls = []
        for x, n in zip(xs, ns):
            cum += n
            cumuls.append(cum)
        s.m("effectifs cumulés croissants : " + " ; ".join("%s → %d" % (lx(x), c) for x, c in zip(xs, cumuls)))
        med = (liste[N // 2 - 1] + liste[N // 2]) / 2 if N % 2 == 0 else liste[N // 2]
        s.m("médiane = %s" % lx(med))
        out["mediane"] = med
    if "cumul" in questions and "mediane" not in questions:
        cum = 0
        cc = []
        for n in ns:
            cum += n
            cc.append(cum)
        s.h("Effectifs cumulés croissants")
        s.m(*tableau_txt([lx(x) for x in xs], cc, "xi", "E.C."))
        out["cumul"] = cc
    if "frequences" in questions:
        s.h("Fréquences")
        s.p("La fréquence d'une valeur est son effectif divisé par l'effectif total ; en pourcentage, on multiplie par 100. Leur somme doit faire 100 %.")
        fr_ = [F(n, N) for n in ns]
        s.m(*tableau_txt([lx(x) for x in xs], [pct(f) for f in fr_], "xi", "fi"))
        out["freq"] = fr_
    for q in questions:
        if q.startswith("freq:"):
            v = F(q[5:].replace(",", "."))
            n = ns[xs.index(v)]
            s.h("Fréquence de %s" % lx(v))
            s.m("f = %d/%d = %s" % (n, N, pct(F(n, N))))
            out["f_" + q[5:]] = F(n, N)
    if "pct_ge" in questions and seuil is not None:
        k = sum(n for x, n in zip(xs, ns) if x >= F(str(seuil)))
        s.h("Pourcentage des %ss ayant au moins %s" % (individu, seuil))
        s.p("On compte l'effectif de ceux qui remplissent la condition, puis on le rapporte à l'effectif total.")
        s.m("effectif = %s = %d" % (" + ".join(str(n) for x, n in zip(xs, ns) if x >= F(str(seuil))), k), "pourcentage = %d/%d × 100 = %s" % (k, N, pct(F(k, N))))
        out["pct"] = F(k, N)
    s.reponse = _rep_stat(out)
    s.valeurs = out
    return s


def _rep_stat(out):
    noms = {"N": "effectif total", "mode": "mode", "etendue": "étendue", "moyenne": "moyenne", "mediane": "médiane", "pct": "pourcentage", "classe_modale": "classe modale"}
    parts = []
    for k, v in out.items():
        if k not in noms:
            continue
        if k == "pct":
            parts.append("%s = %s" % (noms[k], pct(v)))
        elif isinstance(v, list):
            parts.append("%s = %s" % (noms[k], " et ".join(v)))
        else:
            vv = v if not isinstance(v, F) or v.denominator == 1 or dec(v, 8) else None
            parts.append("%s = %s" % (noms[k], nombre(v) if vv is not None else "%s ≈ %.2f" % (fr(v), float(v))))
    return " ; ".join(parts)


def stat_brutes(donnees, caractere="notes", **kw):
    """Liste brute -> tableau des effectifs puis mêmes questions que stat_discrete."""
    xs = sorted(set(F(str(d).replace(",", ".")) for d in donnees))
    ns = [sum(1 for d in donnees if F(str(d).replace(",", ".")) == x) for x in xs]
    s = stat_discrete(xs, ns, caractere, **kw)
    s.blocs.insert(0, ("p", "Je commence par dépouiller les données : je compte combien de fois apparaît chaque valeur, ce qui donne le tableau des effectifs (le total doit valoir %d)." % len(donnees)))
    return s


def stat_classes(bornes, ns, caractere="quantité", questions=("total", "classe_modale", "moyenne", "frequences", "cumul"), seuil=None):
    """bornes : [(a0,a1), (a1,a2) …] ; ns : effectifs."""
    bornes = [(F(str(a).replace(",", ".")), F(str(b).replace(",", "."))) for a, b in bornes]
    ns = [F(n) for n in ns]
    N = sum(ns)
    s = Sol("Série statistique par classes : %s" % caractere, repr((bornes, ns)))
    cl = ["[%s ; %s[" % (nombre(a), nombre(b)) for a, b in bornes]
    s.m(*tableau_txt(cl, [int(n) if n.denominator == 1 else fr(n) for n in ns], "classe", "ni"))
    out = {}
    if "total" in questions:
        s.h("Effectif total")
        s.m("N = %s = %s" % (" + ".join(nombre(n) for n in ns), nombre(N)))
        out["N"] = N
    if "classe_modale" in questions:
        m = max(ns)
        cm = [c for c, n in zip(cl, ns) if n == m]
        s.h("Classe modale")
        s.p("La classe modale est la classe qui a le plus grand effectif (quand les classes ont la même amplitude) : ici %s, avec %s." % (" et ".join(cm), nombre(m)))
        out["classe_modale"] = cm
    if "moyenne" in questions:
        s.h("Moyenne (avec les centres des classes)")
        s.p("On ne connaît pas les valeurs exactes dans chaque classe : on les remplace par le centre de la classe, (borne inférieure + borne supérieure)/2.")
        cs = [(a + b) / 2 for a, b in bornes]
        s.m("centres : " + " ; ".join("%s" % nombre(c) for c in cs))
        tot = sum(c * n for c, n in zip(cs, ns))
        s.m("moyenne = (%s)/%s" % (" + ".join("%s×%s" % (nombre(c), nombre(n)) for c, n in zip(cs, ns)), nombre(N)), "         = %s/%s = %s" % (nombre(tot), nombre(N), nombre(tot / N)))
        out["moyenne"] = tot / N
    if "frequences" in questions:
        s.h("Fréquences en pourcentage")
        fr_ = [n / N for n in ns]
        s.m(*tableau_txt(cl, [pct(f) for f in fr_], "classe", "fi"))
        out["freq"] = fr_
    if "cumul" in questions:
        cum, cc = F(0), []
        for n in ns:
            cum += n
            cc.append(cum)
        s.h("Effectifs cumulés croissants")
        s.m(*tableau_txt(["< %s" % nombre(b) for a, b in bornes], [nombre(c) for c in cc], "valeur", "E.C.C."))
        out["cumul"] = cc
    if seuil is not None and "pct_ge" in questions:
        k = sum(n for (a, b), n in zip(bornes, ns) if a >= F(str(seuil)))
        s.h("Pourcentage à partir de %s" % seuil)
        s.m("effectif = %s ; %s/%s × 100 = %s" % (nombre(k), nombre(k), nombre(N), pct(k / N)))
        out["pct"] = k / N
    s.reponse = _rep_stat(out)
    s.valeurs = out
    return s


def stat_qualitatif(modalites, ns, caractere="marque", individu="élément"):
    N = sum(ns)
    s = Sol("Série qualitative : %s" % caractere, repr((modalites, ns)))
    s.m(*tableau_txt(modalites, ns, "modalité", "ni"))
    s.p("Le caractère « %s » n'est pas un nombre : c'est un caractère qualitatif, ses modalités sont %s." % (caractere, ", ".join(modalites)))
    s.m("effectif total = %s = %d" % (" + ".join(str(n) for n in ns), N))
    m = max(ns)
    mode = [c for c, n in zip(modalites, ns) if n == m]
    s.p("Le mode est la modalité d'effectif maximal : %s (%d)." % (" et ".join(mode), m))
    s.h("Fréquences et diagramme circulaire")
    s.p("Pour un diagramme circulaire, l'angle de chaque secteur est proportionnel à l'effectif : angle = (effectif/total) × 360°.")
    for c, n in zip(modalites, ns):
        s.m("%s : %d/%d = %s → angle = %s°" % (c, n, N, pct(F(n, N)), nombre(F(n * 360, N))))
    s.fin("effectif total = %d ; mode = %s" % (N, " et ".join(mode)), N=N, mode=mode)
    return s


def stat_inconnue(modalites, effectifs, total):
    """Effectifs écrits avec une inconnue a (ex. a, 12, 3a, 8, 4, 2) et un total connu : on détermine a."""
    s = Sol("Trouver l'effectif inconnu", repr(effectifs))
    polys = [eval_poly(parse(str(e).replace("a", "x"), "x")) for e in effectifs]
    S = sum((p for p in polys), Poly())
    s.p("L'effectif total est la somme de tous les effectifs : on traduit cette phrase par une équation d'inconnue a.")
    s.m(" + ".join(str(e) for e in effectifs) + " = %d" % total, "%s = %d" % (poly_txt(S, "a"), total))
    a = (F(total) - S.c[0]) / S.c[1]
    s.m("a = %s" % nombre(a))
    s.verif("les effectifs deviennent %s, de somme %s ✔" % (", ".join(nombre(p(a)) for p in polys), nombre(sum(p(a) for p in polys))))
    s.fin("a = %s" % nombre(a), a=a, effectifs=[p(a) for p in polys])
    return s


# ======================================================================================== GÉOMÉTRIE : Pythagore, Thalès, trigonométrie
def pythagore_hypotenuse(a, b, noms=("AB", "AC", "BC"), droit="A"):
    a, b = F(a), F(b)
    s = Sol("Pythagore : calculer %s" % noms[2], "pyh%s%s" % (a, b))
    s.p("Le triangle est rectangle en %s : on peut appliquer la propriété directe de Pythagore. Le carré de l'hypoténuse (le côté en face de l'angle droit, ici %s) est égal à la somme des carrés des deux autres côtés." % (droit, noms[2]))
    s.m("%s² = %s² + %s²" % (noms[2], noms[0], noms[1]), "%s² = %s² + %s² = %s + %s = %s" % (noms[2], nombre(a), nombre(b), nombre(a * a), nombre(b * b), nombre(a * a + b * b)))
    v = sqrt_frac(a * a + b * b)
    s.p("Comme une longueur est positive, %s = √%s = %s." % (noms[2], nombre(a * a + b * b), txt(v)))
    s.fin("%s = %s" % (noms[2], txt(v)) + (" cm ≈ %.2f" % float(v) if not v.est_rationnel() else ""), valeur=v)
    return s


def pythagore_cote(hyp, c, noms=("AB", "AC", "BC"), cherche="AC"):
    hyp, c = F(hyp), F(c)
    s = Sol("Pythagore : calculer %s" % cherche, "pyc%s%s" % (hyp, c))
    s.p("Dans un triangle rectangle on connaît l'hypoténuse %s = %s et un côté de l'angle droit. La relation %s² = %s² + %s² permet de retrouver l'autre côté, en soustrayant." % (noms[2], nombre(hyp), noms[2], noms[0], noms[1]))
    s.m("%s² = %s² − %s² = %s − %s = %s" % (cherche, nombre(hyp), nombre(c), nombre(hyp * hyp), nombre(c * c), nombre(hyp * hyp - c * c)))
    v = sqrt_frac(hyp * hyp - c * c)
    s.fin("%s = %s" % (cherche, txt(v)) + (" ≈ %.2f" % float(v) if not v.est_rationnel() else ""), valeur=v)
    return s


def pythagore_reciproque(a, b, c, noms=("AB", "AC", "BC")):
    L = sorted([(F(a), noms[0]), (F(b), noms[1]), (F(c), noms[2])])
    s = Sol("Réciproque de Pythagore", "pyr%s%s%s" % (a, b, c))
    (p, np_), (q, nq), (g, ng) = L
    s.p("Pour savoir si un triangle est rectangle sans avoir d'angle, on compare le carré du plus grand côté (%s = %s) à la somme des carrés des deux autres. Si l'égalité est vraie, la réciproque de Pythagore dit que le triangle est rectangle ; sinon il ne l'est pas." % (ng, nombre(g)))
    s.m("%s² = %s² = %s" % (ng, nombre(g), nombre(g * g)), "%s² + %s² = %s + %s = %s" % (np_, nq, nombre(p * p), nombre(q * q), nombre(p * p + q * q)))
    ok = g * g == p * p + q * q
    # sommet de l'angle droit = lettre commune aux deux petits côtés
    commun = set(np_) & set(nq)
    sommet = "".join(commun)
    s.fin(("%s² = %s² + %s² : le triangle est rectangle en %s." % (ng, np_, nq, sommet)) if ok else "%s² ≠ %s² + %s² : le triangle n'est pas rectangle." % (ng, np_, nq), rectangle=ok, sommet=sommet)
    return s


def hauteur_triangle_rectangle(a, b, c, nom_h="BH", sommet="B"):
    """Triangle rectangle en `sommet` de côtés a, b (côtés de l'angle droit) et c (hypoténuse) : BH = a×b/c (deux façons d'écrire l'aire)."""
    a, b, c = F(a), F(b), F(c)
    s = Sol("Hauteur issue de l'angle droit : %s" % nom_h, "h%s%s%s" % (a, b, c))
    s.p("Il y a une astuce très efficace : l'aire du triangle peut s'écrire de deux façons. Avec les côtés de l'angle droit : (%s × %s)/2. Avec l'hypoténuse et la hauteur : (%s × %s)/2. Ces deux aires sont égales." % (nombre(a), nombre(b), nombre(c), nom_h))
    s.m("(%s × %s)/2 = (%s × %s)/2" % (nombre(a), nombre(b), nombre(c), nom_h), "%s = (%s × %s)/%s = %s" % (nom_h, nombre(a), nombre(b), nombre(c), nombre(a * b / c)))
    s.fin("%s = %s" % (nom_h, nombre(a * b / c)) + (" cm" if True else ""), valeur=a * b / c)
    return s


def thales(AM=None, AB=None, AN=None, AC=None, MN=None, BC=None, cherche="MN"):
    """(MN) // (BC), M ∈ (AB), N ∈ (AC) : AM/AB = AN/AC = MN/BC. Un seul des 6 est inconnu (None)."""
    vals = dict(AM=AM, AB=AB, AN=AN, AC=AC, MN=MN, BC=BC)
    vals = {k: (F(str(v)) if v is not None else None) for k, v in vals.items()}
    s = Sol("Théorème de Thalès : %s" % cherche, repr(vals))
    s.p("Les droites (MN) et (BC) sont parallèles et les points M, N sont sur les droites (AB) et (AC) : on peut appliquer la propriété directe de Thalès. Les trois rapports suivants sont égaux (on les écrit en mettant les longueurs du petit triangle AMN au numérateur) :")
    s.m("AM/AB = AN/AC = MN/BC")
    conn = {k: v for k, v in vals.items() if v is not None}
    s.m("%s" % " = ".join("%s/%s" % (nombre(vals[n]) if vals[n] is not None else n, nombre(vals[d]) if vals[d] is not None else d) for n, d in (("AM", "AB"), ("AN", "AC"), ("MN", "BC"))))
    paires = (("AM", "AB"), ("AN", "AC"), ("MN", "BC"))
    # rapport connu
    k = None
    for n, d in paires:
        if vals[n] is not None and vals[d] is not None:
            k = vals[n] / vals[d]
            ref = (n, d)
            break
    for n, d in paires:
        if cherche in (n, d):
            autre = d if cherche == n else n
            if vals[autre] is None:
                raise ValueError("il manque une longueur")
            res = k * vals[autre] if cherche == n else vals[autre] / k
            s.p("Le rapport connu est %s/%s = %s. On utilise le produit en croix avec la ligne qui contient %s." % (ref[0], ref[1], nombre(k), cherche))
            s.m("%s = %s × %s = %s" % (cherche, nombre(k), nombre(vals[autre]), nombre(res)) if cherche == n else "%s = %s ÷ %s = %s" % (cherche, nombre(vals[autre]), nombre(k), nombre(res)))
            s.fin("%s = %s" % (cherche, nombre(res)), valeur=res, rapport=k)
            return s
    raise ValueError("rien à calculer")


def thales_reciproque(AM, AB, AN, AC):
    AM, AB, AN, AC = (F(str(x)) for x in (AM, AB, AN, AC))
    s = Sol("Réciproque de Thalès", "tr%s%s%s%s" % (AM, AB, AN, AC))
    s.p("Pour prouver que (MN) et (BC) sont parallèles, on compare les rapports AM/AB et AN/AC (avec M sur [AB) et N sur [AC) dans le même ordre que A, M, B et A, N, C). S'ils sont égaux, la réciproque de Thalès permet de conclure.")
    s.m("AM/AB = %s/%s = %s" % (nombre(AM), nombre(AB), nombre(AM / AB)), "AN/AC = %s/%s = %s" % (nombre(AN), nombre(AC), nombre(AN / AC)))
    ok = AM / AB == AN / AC
    s.fin("Les rapports sont %s : les droites (MN) et (BC) %s parallèles." % ("égaux" if ok else "différents", "sont" if ok else "ne sont pas"), parallele=ok, rapport=AM / AB)
    return s


def trigo_angle(cote1, cote2, fonction="cos", angle_nom="ACB", rapport_txt=None):
    """cos = adjacent/hypoténuse ; sin = opposé/hypoténuse ; tan = opposé/adjacent : donne le rapport puis l'angle en degrés."""
    q = F(cote1) / F(cote2)
    s = Sol("%s de l'angle %s" % (fonction, angle_nom), "tg%s%s%s" % (fonction, cote1, cote2))
    nom = {"cos": ("côté adjacent", "hypoténuse"), "sin": ("côté opposé", "hypoténuse"), "tan": ("côté opposé", "côté adjacent")}[fonction]
    s.p("Dans un triangle rectangle, %s(angle) = %s / %s. Je repère les deux côtés concernés pour l'angle %s." % (fonction, nom[0], nom[1], angle_nom))
    s.m("%s(%s) = %s/%s = %s" % (fonction, angle_nom, nombre(cote1), nombre(cote2), nombre(q)))
    f = {"cos": math.acos, "sin": math.asin, "tan": math.atan}[fonction]
    ang = math.degrees(f(float(q)))
    s.p("Pour retrouver l'angle à partir de sa valeur, on utilise la touche réciproque de la calculatrice (%s⁻¹, notée arc%s)." % (fonction, fonction))
    s.m("angle %s = %s⁻¹(%s) ≈ %.1f°" % (angle_nom, fonction, nombre(q), ang))
    s.fin("%s(%s) = %s ; angle ≈ %.0f°" % (fonction, angle_nom, nombre(q), ang), valeur=q, angle=ang)
    return s


EXACT = {30: (F(1, 2), None, "√3/3", "1/2", "√3/2"), 45: None, 60: None}


def trigo_cote(angle, longueur, donne="hypotenuse", cherche="oppose", noms=("AC", "BC")):
    """Triangle rectangle : angle connu (30°, 45°, 60°), une longueur connue -> autre côté (valeurs exactes du tableau de trigonométrie)."""
    sin = {30: (F(1, 2), "1/2"), 45: (None, "√2/2"), 60: (None, "√3/2")}
    ex = {30: dict(cos=Num({3: F(1, 2)}), sin=Num.rat(F(1, 2)), tan=Num({3: F(1, 3)})),
          45: dict(cos=Num({2: F(1, 2)}), sin=Num({2: F(1, 2)}), tan=Num.rat(1)),
          60: dict(cos=Num.rat(F(1, 2)), sin=Num({3: F(1, 2)}), tan=Num({3: F(1)}))}
    a = int(angle)
    L = F(str(longueur))
    fn = {("hypotenuse", "oppose"): "sin", ("hypotenuse", "adjacent"): "cos", ("adjacent", "oppose"): "tan", ("oppose", "adjacent"): "tan",
          ("oppose", "hypotenuse"): "sin", ("adjacent", "hypotenuse"): "cos"}[(donne, cherche)]
    s = Sol("Trigonométrie : calculer le côté %s" % cherche, "tc%s%s%s" % (angle, longueur, donne))
    s.p("L'angle de %d° fait partie des angles « remarquables » dont on connaît les valeurs exactes par cœur (tableau de trigonométrie) : %s(%d°) = %s." % (a, fn, a, txt(ex[a][fn])))
    s.p("Je relie le côté connu (%s) et le côté cherché (%s) par la bonne ligne trigonométrique : %s(angle) = côté %s / côté %s." % (donne, cherche, fn, {"sin": "opposé", "cos": "adjacent", "tan": "opposé"}[fn], {"sin": "hypoténuse", "cos": "hypoténuse", "tan": "adjacent"}[fn]))
    if (donne, cherche) in (("hypotenuse", "oppose"), ("hypotenuse", "adjacent"), ("adjacent", "oppose")):
        v = ex[a][fn] * L
        s.m("côté %s = %s × %s = %s" % (cherche, nombre(L), txt_facteur(ex[a][fn]), txt(v)))
    else:
        v = L / ex[a][fn]
        s.m("côté %s = %s ÷ %s = %s" % (cherche, nombre(L), txt_facteur(ex[a][fn]), txt(v)))
    s.fin("côté %s = %s ≈ %.2f" % (cherche, txt(v), float(v)), valeur=v)
    return s


# ======================================================================================== REPÈRE
def cart_txt(a, b, c):
    """ax + by + c = 0 à coefficients entiers premiers entre eux, a > 0 : « 2x + 4y − 11 = 0 »."""
    a, b, c = F(a), F(b), F(c)
    den = 1
    for q in (a, b, c):
        den = den * q.denominator // pgcd(den, q.denominator)
    a, b, c = int(a * den), int(b * den), int(c * den)
    g = pgcd(pgcd(abs(a), abs(b)), abs(c)) or 1
    a, b, c = a // g, b // g, c // g
    if a < 0 or (a == 0 and b < 0):
        a, b, c = -a, -b, -c
    parts = []
    if a:
        parts.append(("" if a == 1 else (MOINS if a == -1 else str(a).replace("-", MOINS))) + "x")
    if b:
        parts.append(("+ " if parts and b > 0 else ("− " if b < 0 else "")) + ("" if abs(b) == 1 else str(abs(b))) + "y")
    if c:
        parts.append(("+ " if c > 0 else "− ") + str(abs(c)))
    return " ".join(parts) + " = 0", (a, b, c)


def pt(x, y):
    return (F(str(x).replace(",", ".")), F(str(y).replace(",", ".")))


def pttxt(P, nom=None):
    return "%s(%s ; %s)" % (nom or "", fr(P[0]), fr(P[1])) if nom else "(%s ; %s)" % (fr(P[0]), fr(P[1]))


def vec_decomp(P, nom="A"):
    s = Sol("Écrire le vecteur O%s en fonction de i et j" % nom, "oa%s%s" % P)
    s.p("Les coordonnées d'un point dans le repère (O, i, j) sont celles du vecteur O%s : l'abscisse multiplie i et l'ordonnée multiplie j." % nom)
    a, b = P
    t = ("%s i" % fr(a) if a != 0 else "") + ((" + " if b > 0 else " − ") + (fr(abs(b)) + " j") if (a != 0 and b != 0) else ((fr(b) + " j") if b != 0 else ""))
    s.fin("O%s = %s" % (nom, t.replace(" 1 i", " i").replace("1 j", "j") if t else "0"), vec=P)
    return s


def vecteur(A, B, nomA="A", nomB="B"):
    s = Sol("Coordonnées du vecteur %s%s" % (nomA, nomB), "v%s%s%s%s" % (A + B))
    s.p("Les coordonnées d'un vecteur s'obtiennent en faisant « arrivée − départ » : (x_%s − x_%s ; y_%s − y_%s)." % (nomB, nomA, nomB, nomA))
    v = (B[0] - A[0], B[1] - A[1])
    s.m("%s%s (%s − %s ; %s − %s) = %s" % (nomA, nomB, fr(B[0], True), fr(A[0], True), fr(B[1], True), fr(A[1], True), pttxt(v)))
    s.fin("%s%s%s" % (nomA, nomB, pttxt(v)), vec=v)
    return s


def distance(A, B, nomA="A", nomB="B", attendu=None):
    s = Sol("Distance %s%s" % (nomA, nomB), "d%s%s%s%s" % (A + B))
    dx, dy = B[0] - A[0], B[1] - A[1]
    s.p("Dans un repère orthonormé, la distance entre deux points se calcule avec la formule qui vient de Pythagore : AB = √((x_B − x_A)² + (y_B − y_A)²).")
    s.m("%s%s = √((%s − %s)² + (%s − %s)²)" % (nomA, nomB, fr(B[0], True), fr(A[0], True), fr(B[1], True), fr(A[1], True)),
        "   = √(%s² + %s²) = √(%s + %s) = √%s" % (fr(dx, True), fr(dy, True), nombre(dx * dx), nombre(dy * dy), nombre(dx * dx + dy * dy)))
    v = sqrt_frac(dx * dx + dy * dy)
    if not v.est_rationnel():
        k, m = sans_carre(int(dx * dx + dy * dy)) if (dx * dx + dy * dy).denominator == 1 else (1, 0)
        if k > 1:
            s.m("   = √(%d × %d) = %s" % (k * k, m, txt(v)))
    if attendu is not None:
        s.verif("on retrouve bien %s%s = %s ✔" % (nomA, nomB, attendu) if txt(v).replace(" ", "") == str(attendu).replace(" ", "") else "attention : on obtient %s et non %s." % (txt(v), attendu))
    s.fin("%s%s = %s" % (nomA, nomB, txt(v)) + (" ≈ %.2f cm" % float(v) if not v.est_rationnel() else " cm"), valeur=v, carre=dx * dx + dy * dy)
    return s


def milieu(A, B, nomA="A", nomB="B", nomM="K"):
    s = Sol("Milieu du segment [%s%s]" % (nomA, nomB), "m%s%s%s%s" % (A + B))
    s.p("Les coordonnées du milieu sont les moyennes des coordonnées des extrémités.")
    M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    s.m("x_%s = (%s + %s)/2 = %s" % (nomM, fr(A[0], True), fr(B[0], True), fr(M[0])), "y_%s = (%s + %s)/2 = %s" % (nomM, fr(A[1], True), fr(B[1], True), fr(M[1])))
    s.fin("%s%s" % (nomM, pttxt(M)), point=M)
    return s


def centre_gravite(A, B, C, nom="G"):
    s = Sol("Centre de gravité du triangle ABC", "g%s%s%s%s%s%s" % (A + B + C))
    s.p("Le centre de gravité est le point de rencontre des médianes ; ses coordonnées sont les moyennes des coordonnées des trois sommets.")
    G = ((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3)
    s.m("x_%s = (%s + %s + %s)/3 = %s" % (nom, fr(A[0], True), fr(B[0], True), fr(C[0], True), fr(G[0])), "y_%s = (%s + %s + %s)/3 = %s" % (nom, fr(A[1], True), fr(B[1], True), fr(C[1], True), fr(G[1])))
    s.fin("%s%s" % (nom, pttxt(G)), point=G)
    return s


def translation(C, v, nom="D", nomv="AB", nomC="C"):
    s = Sol("Image de %s par la translation de vecteur %s" % (nomC, nomv), "t%s%s%s%s" % (C + v))
    s.p("%s est l'image de %s par la translation de vecteur %s si et seulement si le vecteur %s%s est égal à %s. En coordonnées : (x_%s − x_%s ; y_%s − y_%s) = (%s ; %s)." % (nom, nomC, nomv, nomC, nom, nomv, nom, nomC, nom, nomC, fr(v[0]), fr(v[1])))
    D = (C[0] + v[0], C[1] + v[1])
    s.m("x_%s = %s + %s = %s" % (nom, fr(C[0], True), fr(v[0], True), fr(D[0])), "y_%s = %s + %s = %s" % (nom, fr(C[1], True), fr(v[1], True), fr(D[1])))
    s.fin("%s%s" % (nom, pttxt(D)), point=D)
    return s


def symetrie_centrale(B, A, nom="B'", nomB="B", nomA="A"):
    s = Sol("Symétrique de %s par rapport à %s" % (nomB, nomA), "sc%s%s%s%s" % (B + A))
    s.p("Le symétrique de %s par rapport à %s est le point %s tel que %s est le milieu de [%s%s]. On inverse la formule du milieu : x_%s = 2x_%s − x_%s." % (nomB, nomA, nom, nomA, nomB, nom, nom, nomA, nomB))
    P = (2 * A[0] - B[0], 2 * A[1] - B[1])
    s.m("x = 2×%s − %s = %s" % (fr(A[0], True), fr(B[0], True), fr(P[0])), "y = 2×%s − %s = %s" % (fr(A[1], True), fr(B[1], True), fr(P[1])))
    s.fin("%s%s" % (nom, pttxt(P)), point=P)
    return s


def parallelogramme(A, B, C, nom="M", ordre="ABMC"):
    """Quatrième sommet d'un parallélogramme. ordre : ABMC (AB = CM), ABCM (AB = MC), ABDC (AB = CD)."""
    s = Sol("Parallélogramme %s : trouver %s" % (ordre, nom), "pa%s%s%s%s%s%s%s" % (A + B + C + (ordre,)))
    s.p("Un quadrilatère est un parallélogramme quand deux côtés opposés sont représentés par le même vecteur. Pour %s, cela donne une égalité de vecteurs que l'on traduit en coordonnées." % ordre)
    if ordre in ("ABMC", "ABDC"):       # AB = CM
        eq = "AB = C%s" % nom
        P = (C[0] + B[0] - A[0], C[1] + B[1] - A[1])
        s.m("%s → (%s − %s ; %s − %s) = (x − %s ; y − %s)" % (eq, fr(B[0], True), fr(A[0], True), fr(B[1], True), fr(A[1], True), fr(C[0], True), fr(C[1], True)))
    else:                                # AB = MC
        eq = "AB = %sC" % nom
        P = (C[0] - B[0] + A[0], C[1] - B[1] + A[1])
        s.m("%s → (%s − %s ; %s − %s) = (%s − x ; %s − y)" % (eq, fr(B[0], True), fr(A[0], True), fr(B[1], True), fr(A[1], True), fr(C[0], True), fr(C[1], True)))
    s.m("x = %s ; y = %s" % (fr(P[0]), fr(P[1])))
    s.fin("%s%s" % (nom, pttxt(P)), point=P)
    return s


def orthogonaux(A, B, C, nomv1="AB", nomv2="AC"):
    u = (B[0] - A[0], B[1] - A[1])
    v = (C[0] - A[0], C[1] - A[1])
    s = Sol("Les vecteurs %s et %s sont-ils orthogonaux ?" % (nomv1, nomv2), "or%s%s%s%s%s%s" % (A + B + C))
    s.p("Deux vecteurs (x ; y) et (x' ; y') sont orthogonaux si et seulement si leur produit scalaire x×x' + y×y' est nul.")
    s.m("%s%s ; %s%s" % (nomv1, pttxt(u), nomv2, pttxt(v)), "%s × %s + %s × %s = %s + %s = %s" % (fr(u[0], True), fr(v[0], True), fr(u[1], True), fr(v[1], True), nombre(u[0] * v[0]), nombre(u[1] * v[1]), nombre(u[0] * v[0] + u[1] * v[1])))
    ok = u[0] * v[0] + u[1] * v[1] == 0
    s.fin("Le produit scalaire vaut %s : les vecteurs %s orthogonaux (angle droit en %s)." % (nombre(u[0] * v[0] + u[1] * v[1]), "sont" if ok else "ne sont pas", nomv1[0]) , orthogonaux=ok)
    return s


def nature_triangle(A, B, C, noms="ABC"):
    a, b, c = noms
    d = {a + b: (A, B), a + c: (A, C), b + c: (B, C)}
    carre = {k: (P[0][0] - P[1][0]) ** 2 + (P[0][1] - P[1][1]) ** 2 for k, P in d.items()}
    s = Sol("Nature du triangle %s" % noms, "nt%s%s%s%s%s%s" % (A + B + C))
    s.p("Pour déterminer la nature d'un triangle dont on connaît les coordonnées des sommets, on calcule les trois longueurs (ou leurs carrés) puis on regarde : deux côtés égaux → isocèle ; trois côtés égaux → équilatéral ; et on teste la réciproque de Pythagore pour l'angle droit.")
    for k, v in carre.items():
        s.m("%s² = %s → %s = %s" % (k, nombre(v), k, txt(sqrt_frac(v))))
    vals = sorted(carre.items(), key=lambda kv: kv[1])
    egaux = [k for k in carre if list(carre.values()).count(carre[k]) > 1]
    rect = vals[0][1] + vals[1][1] == vals[2][1]
    iso = len(set(carre.values())) < 3
    equi = len(set(carre.values())) == 1
    if rect:
        sommet = "".join(set(vals[0][0]) & set(vals[1][0]))
        s.p("Le plus grand carré est %s² = %s et %s² + %s² = %s + %s = %s : par la réciproque de Pythagore, le triangle est rectangle en %s." % (vals[2][0], nombre(vals[2][1]), vals[0][0], vals[1][0], nombre(vals[0][1]), nombre(vals[1][1]), nombre(vals[0][1] + vals[1][1]), sommet))
    nat = "équilatéral" if equi else (("isocèle rectangle en %s" % sommet) if rect and iso else ("rectangle en %s" % sommet if rect else ("isocèle" if iso else "quelconque")))
    if iso and not equi and not rect:
        nat = "isocèle en %s" % "".join(set(egaux[0]) & set(egaux[1]))
    s.fin("Le triangle %s est %s." % (noms, nat), nature=nat, rectangle=rect, isocele=iso)
    return s


def droite_equation(A, B, nomA="A", nomB="B", forme="reduite", nom_droite=None):
    """Équation de la droite (AB) : réduite y = mx + p ou cartésienne ax + by + c = 0."""
    nom_droite = nom_droite or "(%s%s)" % (nomA, nomB)
    s = Sol("Équation %s de la droite %s" % ("réduite" if forme == "reduite" else "cartésienne", nom_droite), "de%s%s%s%s%s" % (A + B + (forme,)))
    if A[0] == B[0]:
        s.p("Les deux points ont la même abscisse : la droite est verticale, son équation est x = %s." % fr(A[0]))
        s.fin("%s : x = %s" % (nom_droite, fr(A[0])), a=1, b=0, c=-A[0])
        return s
    m = (B[1] - A[1]) / (B[0] - A[0])
    p = A[1] - m * A[0]
    s.p("Une droite non verticale a une équation réduite y = mx + p. Le coefficient directeur m se calcule avec les deux points : m = (y_B − y_A)/(x_B − x_A).")
    s.m("m = (%s − %s)/(%s − %s) = %s" % (fr(B[1], True), fr(A[1], True), fr(B[0], True), fr(A[0], True), fr(m)))
    s.p("Pour l'ordonnée à l'origine p, on écrit que le point %s appartient à la droite : y_%s = m x_%s + p." % (nomA, nomA, nomA))
    s.m("%s = %s × %s + p  ⇒  p = %s" % (fr(A[1]), fr(m, True), fr(A[0], True), fr(p)))
    red = "y = " + (lin_txt(m, p) if True else "")
    s.verif("le point %s(%s ; %s) : %s × %s + %s = %s ✔" % (nomB, fr(B[0]), fr(B[1]), fr(m, True), fr(B[0], True), fr(p, True), fr(m * B[0] + p)))
    if forme == "reduite":
        s.fin("%s : %s" % (nom_droite, red), m=m, p=p)
    else:
        s.p("Pour la forme cartésienne ax + by + c = 0, on passe tous les termes dans un seul membre et on supprime les dénominateurs (en multipliant toute l'équation).")
        eq, (ca, cb, cc) = cart_txt(-m, 1, -p)
        s.fin("%s : %s" % (nom_droite, eq), a=ca, b=cb, c=cc, m=m, p=p)
    return s


def perpendiculaire(P, A, B, nomP="B", nomA="A", nomB="B", forme="cartesienne", titre=None):
    """Droite passant par P et perpendiculaire à (AB)."""
    u = (B[0] - A[0], B[1] - A[1])
    s = Sol(titre or "Droite passant par %s et perpendiculaire à (%s%s)" % (nomP, nomA, nomB), "pp%s%s%s%s%s%s" % (P + A + B))
    s.p("Une droite perpendiculaire à (%s%s) admet le vecteur %s%s%s comme vecteur normal : son équation s'écrit a x + b y + c = 0 avec (a ; b) = (%s ; %s)." % (nomA, nomB, nomA, nomB, pttxt(u), fr(u[0]), fr(u[1])))
    a, b = u
    c = -(a * P[0] + b * P[1])
    s.m("%s x + %s y + c = 0" % (fr(a, True), fr(b, True)), "le point %s(%s ; %s) est sur la droite : %s×%s + %s×%s + c = 0  ⇒  c = %s" % (nomP, fr(P[0]), fr(P[1]), fr(a, True), fr(P[0], True), fr(b, True), fr(P[1], True), fr(c)))
    eq, (ca, cb, cc) = cart_txt(a, b, c)
    s.fin(eq, a=a, b=b, c=c)
    return s


def mediatrice(A, B, nomA="A", nomB="B"):
    M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    s = Sol("Médiatrice du segment [%s%s]" % (nomA, nomB), "me%s%s%s%s" % (A + B))
    s.p("La médiatrice de [%s%s] est la droite perpendiculaire à (%s%s) qui passe par son milieu. On calcule donc d'abord le milieu, puis on écrit l'équation de la perpendiculaire passant par ce point." % (nomA, nomB, nomA, nomB))
    s.m("milieu K%s" % pttxt(M))
    r = perpendiculaire(M, A, B, "K", nomA, nomB)
    for k, t_ in r.blocs:
        if k == "m":
            s.m(t_)
    a, b, c = r.valeurs["a"], r.valeurs["b"], r.valeurs["c"]
    if b != 0:
        m, p = -a / b, -c / b
        s.p("On peut aussi l'écrire sous forme réduite en isolant y.")
        s.m("y = %s" % lin_txt(m, p))
        s.fin("médiatrice : %s   soit   y = %s" % (cart_txt(a, b, c)[0], lin_txt(m, p)), a=a, b=b, c=c, m=m, p=p)
    else:
        s.fin("médiatrice : x = %s" % fr(-c / a), a=a, b=b, c=c)
    return s


def mediane(A, B, C, nom_m="K"):
    """Médiane issue de A dans ABC : droite (AK) où K est le milieu de [BC]."""
    K = ((B[0] + C[0]) / 2, (B[1] + C[1]) / 2)
    s = Sol("Médiane issue de A dans le triangle ABC", "md%s%s%s%s%s%s" % (A + B + C))
    s.p("La médiane issue de A est la droite qui joint A au milieu du côté opposé [BC]. On calcule le milieu, puis l'équation de la droite passant par A et ce milieu.")
    s.m("milieu de [BC] : G%s" % pttxt(K))
    r = droite_equation(A, K, "A", "G", "cartesienne", "(AG)")
    for k, t_ in r.blocs:
        if k == "m":
            s.m(t_)
    s.fin(r.reponse, **r.valeurs)
    return s


def hauteur_issue(A, B, C):
    """Hauteur issue de A : perpendiculaire à (BC) passant par A."""
    s = perpendiculaire(A, B, C, "A", "B", "C", titre="Hauteur issue de A dans le triangle ABC")
    return s


def centre_circonscrit_rectangle(A, B, C, droit="A"):
    """Triangle rectangle : le centre du cercle circonscrit est le milieu de l'hypoténuse."""
    s = Sol("Centre du cercle circonscrit à ABC", "cc%s%s%s%s%s%s" % (A + B + C))
    s.p("Le triangle est rectangle en %s : son cercle circonscrit a pour diamètre l'hypoténuse. Son centre est donc le milieu de l'hypoténuse." % droit)
    pts = {"A": A, "B": B, "C": C}
    h = [k for k in "ABC" if k != droit]
    M = ((pts[h[0]][0] + pts[h[1]][0]) / 2, (pts[h[0]][1] + pts[h[1]][1]) / 2)
    s.m("milieu de [%s%s] : M%s" % (h[0], h[1], pttxt(M)))
    s.fin("M%s" % pttxt(M), point=M)
    return s


def colineaires_ordonnee(OB, A, abscisse_C):
    """OB et AC colinéaires avec C d'abscisse donnée : on trouve l'ordonnée de C (déterminant nul)."""
    s = Sol("Trouver l'ordonnée de C pour que OB et AC soient colinéaires", "col%s%s%s%s%s" % (OB + A + (abscisse_C,)))
    s.p("Deux vecteurs (x ; y) et (x' ; y') sont colinéaires si et seulement si x y' − y x' = 0 (leur déterminant est nul).")
    u = OB
    xc = F(abscisse_C)
    # AC = (xc − xA ; yC − yA)
    ax, ay = xc - A[0], None
    yC = A[1] + u[1] * ax / u[0]
    s.m("OB%s ; AC(%s − %s ; y − %s) = (%s ; y − %s)" % (pttxt(u), fr(xc), fr(A[0], True), fr(A[1], True), fr(ax), fr(A[1], True)),
        "%s × (y − %s) − %s × %s = 0  ⇒  y = %s" % (fr(u[0], True), fr(A[1], True), fr(u[1], True), fr(ax, True), fr(yC)))
    s.fin("C(%s ; %s)" % (fr(xc), fr(yC)), y=yC)
    return s


def appartient_droite(P, m, p, nom="E"):
    s = Sol("Le point %s appartient-il à la droite ?" % nom, "ap%s%s%s%s" % (P + (m, p)))
    s.p("Un point appartient à une droite quand ses coordonnées vérifient l'équation : on remplace x et y par les coordonnées du point.")
    val = m * P[0] + p
    s.m("%s × %s + %s = %s" % (fr(m, True), fr(P[0], True), fr(p, True), fr(val)))
    ok = val == P[1]
    s.fin("%s %s %s : le point %s %s à la droite." % (fr(val), "=" if ok else "≠", fr(P[1]), nom, "appartient" if ok else "n'appartient pas"), ok=ok)
    return s


def droite_parallele(P, m, nom="L"):
    s = Sol("Droite parallèle passant par un point", "dp%s%s%s" % (P + (m,)))
    s.p("Deux droites parallèles ont le même coefficient directeur. Sans calcul compliqué : la droite (L) a la même pente que (d), soit m = %s, et passe par E." % fr(m))
    p = P[1] - m * P[0]
    s.m("%s = %s × %s + p  ⇒  p = %s" % (fr(P[1]), fr(m, True), fr(P[0], True), fr(p)))
    s.fin("(%s) : y = %s" % (nom, lin_txt(m, p)), m=m, p=p)
    return s


# ======================================================================================== SOLIDES
def _pi(pi):
    return ("π", math.pi) if pi in (None, "pi", "π") else ("%s" % str(pi).replace(".", ","), float(str(pi)))


def pyramide(c, h=None, arete=None, apotheme=None, V=None, aire_totale=False, pyr="SABCD"):
    """Pyramide régulière à base carrée de côté c, hauteur h, arête latérale `arete`. Calcule ce qui manque et le volume, l'aire totale…"""
    c = F(str(c))
    s = Sol("Pyramide régulière à base carrée de côté %s" % nombre(c), "py%s%s%s%s" % (c, h, arete, V))
    base = c * c
    s.p("La base est un carré de côté %s : son aire est c² = %s." % (nombre(c), nombre(base)))
    s.m("A_base = %s² = %s" % (nombre(c), nombre(base)))
    out = {"base": base}
    H = None
    if h is not None:
        H = F(str(h))
    elif V is not None:
        V = F(str(V))
        H = 3 * V / base
        s.p("Le volume d'une pyramide est V = (1/3) × A_base × h. Ici V est connu, on en déduit h en inversant la formule : h = 3V / A_base.")
        s.m("h = 3 × %s / %s = %s" % (nombre(V), nombre(base), nombre(H)))
        out["h"] = H
        s.fin("h = %s cm" % nombre(H), **out)
        return s
    if arete is not None and H is None:
        a = F(str(arete))
        s.h("Hauteur à partir de l'arête latérale")
        s.p("Le pied H de la hauteur est le centre du carré : la demi-diagonale HA vaut (c√2)/2. Le triangle SHA est rectangle en H, on applique Pythagore.")
        demi_diag2 = c * c / 2
        s.m("HA² = (%s × √2 / 2)² = %s" % (nombre(c), nombre(demi_diag2)), "SH² = SA² − HA² = %s − %s = %s" % (nombre(a * a), nombre(demi_diag2), nombre(a * a - demi_diag2)))
        Hn = sqrt_frac(a * a - demi_diag2)
        s.m("SH = %s ≈ %.2f" % (txt(Hn), float(Hn)))
        out["h_exact"] = Hn
        Hf = a * a - demi_diag2
        H = None
        out["h2"] = Hf
        # apothème à partir de l'arête : SM² = SA² − (c/2)²
        ap2 = a * a - (c / 2) ** 2
        s.h("Apothème")
        s.p("L'apothème SM est la hauteur d'une face triangulaire, issue de S ; M est le milieu du côté [AB]. Le triangle SMA est rectangle en M.")
        s.m("SM² = SA² − AM² = %s − %s = %s" % (nombre(a * a), nombre((c / 2) ** 2), nombre(ap2)), "SM = %s" % txt(sqrt_frac(ap2)))
        out["apotheme"] = sqrt_frac(ap2)
        s.h("Volume")
        s.p("V = (1/3) × A_base × h.")
        Vv = Hn * Num.rat(base / 3)
        s.m("V = (1/3) × %s × %s = %s ≈ %.2f cm³" % (nombre(base), txt_facteur(Hn), txt(Vv), float(Vv)))
        out["V"] = Vv
        if aire_totale:
            lat = 4 * (c * sqrt_frac(ap2) / 2)
            s.h("Aire totale")
            s.p("L'aire totale = aire de la base + 4 faces triangulaires de base %s et de hauteur l'apothème." % nombre(c))
            tot = Num.rat(base) + Num.rat(4 * c / 2) * sqrt_frac(ap2)
            s.m("A = %s + 4 × (%s × %s)/2 = %s ≈ %.2f cm²" % (nombre(base), nombre(c), txt_facteur(sqrt_frac(ap2)), txt(tot), float(tot)))
            out["aire_totale"] = tot
        s.fin("hauteur ≈ %.2f ; apothème = %s ; volume ≈ %.2f cm³" % (float(Hn), txt(sqrt_frac(ap2)), float(Vv)), **out)
        return s
    if H is not None:
        s.h("Volume")
        s.p("Le volume d'une pyramide vaut le tiers de l'aire de la base multipliée par la hauteur : V = (1/3) × A_base × h.")
        Vv = base * H / 3
        s.m("V = (1/3) × %s × %s = %s cm³" % (nombre(base), nombre(H), nombre(Vv)))
        out.update(V=Vv, h=H)
        if aire_totale or apotheme is not None:
            ap2 = H * H + (c / 2) ** 2
            s.h("Apothème et aire totale")
            s.p("L'apothème SM relie le sommet au milieu M d'un côté de la base : dans le triangle SHM rectangle en H, SM² = SH² + HM² avec HM = c/2.")
            s.m("SM² = %s² + %s² = %s" % (nombre(H), nombre(c / 2), nombre(ap2)), "SM = %s" % txt(sqrt_frac(ap2)))
            tot = Num.rat(base) + Num.rat(2 * c) * sqrt_frac(ap2)
            s.m("A_totale = %s + 4×(%s×SM)/2 = %s ≈ %.2f cm²" % (nombre(base), nombre(c), txt(tot), float(tot)))
            out.update(apotheme=sqrt_frac(ap2), aire_totale=tot)
        s.fin("V = %s cm³" % nombre(Vv) + ("" if "aire_totale" not in out else " ; aire totale = %s cm²" % txt(out["aire_totale"])), **out)
    return s


def filtrer_parties(sol, veut):
    """Ne garde que les parties demandées (« apotheme », « hauteur », « volume », « aire ») : l'exercice pose une question à la fois."""
    if not veut:
        return sol
    def cle_(h):
        h = h.lower()
        out = set()
        if h.startswith("hauteur"):
            out.add("hauteur")
        if h.startswith("apoth"):
            out.add("apotheme")
        if "aire" in h:
            out.add("aire")
        if h.startswith("volume"):
            out.add("volume")
        return out
    blocs, garde, vu_titre = [], True, False
    for k, tx in sol.blocs:
        if k == "h":
            vu_titre = True
            garde = bool(cle_(tx) & set(veut))
            if garde:
                blocs.append((k, tx))
        elif k == "rep":
            continue
        elif garde or not vu_titre:
            blocs.append((k, tx))
    v = sol.valeurs
    morceaux = []
    if "apotheme" in veut and v.get("apotheme") is not None:
        morceaux.append("apothème = %s" % (txt(v["apotheme"]) if isinstance(v["apotheme"], Num) else nombre(v["apotheme"])))
    if "hauteur" in veut:
        hv = v.get("h") if v.get("h") is not None else v.get("h_exact")
        if hv is not None:
            morceaux.append("hauteur = %s" % (txt(hv) if isinstance(hv, Num) else nombre(hv)))
    if "volume" in veut and v.get("V") is not None:
        VV = v["V"]
        morceaux.append("V = %s cm³" % (txt(VV) if isinstance(VV, Num) else nombre(VV)))
    if "aire" in veut and v.get("aire_totale") is not None:
        at = v["aire_totale"]
        morceaux.append("aire totale = %s cm²" % (txt(at) if isinstance(at, Num) else "%.2f" % at))
    sol.blocs = blocs + [("rep", " ; ".join(morceaux) or sol.reponse)]
    sol.reponse = " ; ".join(morceaux) or sol.reponse
    return sol


def pyramide_hauteur_depuis_volume(c, V):
    return pyramide(c, V=V)


def cone(r, h=None, l=None, V=None, pi=3, aire_totale=False):
    """Cône de révolution de rayon r. Données : (h) ou (l apothème) ou (V)."""
    r = F(str(r))
    ps, pf = _pi(pi)
    s = Sol("Cône de révolution de rayon %s" % nombre(r), "co%s%s%s%s" % (r, h, l, V))
    out = {}
    if h is not None:
        h = F(str(h))
        l2 = r * r + h * h
        s.h("Apothème")
        s.p("Dans un cône, la hauteur, le rayon de la base et l'apothème (la génératrice) forment un triangle rectangle : l² = r² + h².")
        s.m("l² = %s² + %s² = %s" % (nombre(r), nombre(h), nombre(l2)), "l = %s" % txt(sqrt_frac(l2)))
        out["apotheme"] = sqrt_frac(l2)
    elif l is not None:
        l = F(str(l))
        h2 = l * l - r * r
        s.h("Hauteur")
        s.p("Le triangle formé par la hauteur, le rayon et l'apothème est rectangle (l'apothème est l'hypoténuse) : h² = l² − r².")
        s.m("h² = %s² − %s² = %s" % (nombre(l), nombre(r), nombre(h2)), "h = %s" % txt(sqrt_frac(h2)))
        hn = sqrt_frac(h2)
        out["h"] = hn
        h = hn
    elif V is not None:
        V = F(str(V))
        h = 3 * V / (F(str(pi)) * r * r) if pi not in (None, "π") else None
        s.h("Hauteur")
        s.p("Le volume d'un cône est V = (1/3) × π r² × h. On connaît V : on isole h = 3V/(π r²).")
        s.m("h = 3 × %s / (%s × %s) = %s" % (nombre(V), ps, nombre(r * r), nombre(h)))
        out["h"] = h
    if h is not None:
        hq = h if isinstance(h, F) else None
        s.h("Volume")
        s.p("V = (1/3) × (aire de la base) × hauteur = (1/3) × π × r² × h" + (" ; on prend π = %s comme l'énoncé le demande." % ps if ps != "π" else "."))
        if hq is not None and ps != "π":
            Vv = F(str(pi)) * r * r * hq / 3
            s.m("V = (1/3) × %s × %s × %s = %s cm³" % (ps, nombre(r * r), nombre(hq), nombre(Vv)))
        elif hq is not None:
            Vv = r * r * hq / 3
            s.m("V = (1/3) × π × %s × %s = %sπ cm³ ≈ %.2f cm³" % (nombre(r * r), nombre(hq), nombre(Vv), float(Vv) * math.pi))
        else:
            Vv = None
            s.m("V = (1/3) × π × %s × %s ≈ %.2f cm³" % (nombre(r * r), txt(h), float(r * r) * float(h) * pf / 3))
        out["V"] = Vv
    if aire_totale and "apotheme" in out or (aire_totale and l is not None):
        L = out.get("apotheme") or Num.rat(l)
        s.h("Aire totale")
        s.p("L'aire latérale d'un cône est π × r × l (le patron est un secteur de disque), et la base ajoute π r². Donc A_totale = π r (l + r).")
        Lf = float(L)
        tot = pf * float(r) * (Lf + float(r))
        s.m("A_totale = %s × %s × (%s + %s) ≈ %.2f cm²" % (ps, nombre(r), txt(L), nombre(r), tot))
        out["aire_totale"] = tot
    s.fin(" ; ".join(x for x in (("apothème = %s" % txt(out["apotheme"])) if "apotheme" in out else "", ("hauteur = %s" % txt(to_num(out["h"]) if not isinstance(out["h"], Num) else out["h"])) if "h" in out and out["h"] is not None else "",
                                    ("V = %s cm³" % (nombre(out["V"]) if isinstance(out["V"], F) else "")) if out.get("V") is not None else "", ("aire totale ≈ %.2f cm²" % out["aire_totale"]) if "aire_totale" in out else "") if x), **out)
    return s


def to_num(x):
    return x if isinstance(x, Num) else Num.rat(x)


def cylindre(r, h, pi=3):
    r, h = F(str(r)), F(str(h))
    ps, pf = _pi(pi)
    s = Sol("Cylindre de rayon %s et de hauteur %s" % (nombre(r), nombre(h)), "cy%s%s" % (r, h))
    s.p("La surface latérale d'un cylindre est un rectangle qui, une fois déroulé, a pour longueur le périmètre de la base (2πr) et pour largeur la hauteur h.")
    lat = 2 * r * h
    s.m("A_latérale = 2 × π × r × h = 2 × π × %s × %s = %sπ cm²" % (nombre(r), nombre(h), nombre(lat)))
    V = r * r * h
    s.p("Le volume est l'aire de la base multipliée par la hauteur : V = π r² h.")
    s.m("V = π × %s² × %s = %sπ cm³" % (nombre(r), nombre(h), nombre(V)))
    s.fin("A_latérale = %sπ ≈ %.2f cm² ; V = %sπ ≈ %.2f cm³" % (nombre(lat), float(lat) * math.pi, nombre(V), float(V) * math.pi), lat=lat, V=V)
    return s


def tronc(volume_solide, k, nom="pyramide"):
    """Solide coupé par un plan parallèle à la base : le petit solide est une réduction de rapport k, son volume est k³ × V ; tronc = V − k³V."""
    V = F(str(volume_solide))
    k = F(str(k)) if not isinstance(k, F) else k
    s = Sol("Volume du tronc de %s" % nom, "tr%s%s" % (V, k))
    s.p("Le plan parallèle à la base découpe un petit solide qui est une RÉDUCTION du solide initial, de rapport k = %s. Dans une réduction de rapport k, les longueurs sont multipliées par k, les aires par k² et les volumes par k³." % fr(k))
    v2 = V * k ** 3
    s.m("V_petit = k³ × V = (%s)³ × %s = %s × %s = %s" % (fr(k), nombre(V), fr(k ** 3), nombre(V), nombre(v2)))
    s.p("Le tronc est ce qui reste quand on retire le petit solide du grand.")
    s.m("V_tronc = V − V_petit = %s − %s = %s" % (nombre(V), nombre(v2), nombre(V - v2)))
    s.piege("on multiplie les volumes par k³ (et non par k) : k = 1/4 donne 1/64 du volume, pas 1/4.")
    s.fin("V_tronc = %s cm³" % (fr(V - v2) + (" ≈ %s" % nombre(V - v2) if dec(V - v2, 6) else "")), V_petit=v2, V_tronc=V - v2)
    return s


# ======================================================================================== CHASLES
def chasles(texte):
    """Réduit une somme de vecteurs  AB − CB + EA + CD − ED + AC  avec la relation de Chasles."""
    t = texte.replace(MOINS, "-").replace("→", "").replace(" ", "")
    termes = re.findall(r"([+-]?)([A-Z])([A-Z])", t)
    s = Sol("Relation de Chasles : %s" % texte.strip(), texte)
    s.p("La relation de Chasles dit que pour trois points quelconques, AB + BC = AC. L'astuce : transformer chaque vecteur « soustrait » en vecteur « ajouté » en inversant ses extrémités (−CB = BC), puis enchaîner les vecteurs « bout à bout ».")
    norm = []
    for sg, a, b in termes:
        if sg == "-":
            s.m("−%s%s = %s%s" % (a, b, b, a))
            norm.append((b, a))
        else:
            norm.append((a, b))
    s.m(" + ".join("%s%s" % ab for ab in norm))
    # chaîner : coefficient de chaque point (arrivée − départ)
    coef = {}
    for a, b in norm:
        coef[b] = coef.get(b, 0) + 1
        coef[a] = coef.get(a, 0) - 1
    reste = {p: c for p, c in coef.items() if c}
    if not reste:
        s.p("En regroupant les vecteurs de façon à ce que l'arrivée de l'un soit le départ du suivant, tout s'enchaîne et se « referme » : le point de départ est aussi le point d'arrivée.")
        s.fin("La somme vaut le vecteur nul : 0", valeur="0")
    else:
        dep = [p for p, c in reste.items() if c < 0]
        arr = [p for p, c in reste.items() if c > 0]
        res = "%s%s" % (dep[0], arr[0]) if len(dep) == 1 and len(arr) == 1 and abs(reste[dep[0]]) == 1 else None
        s.p("On regroupe : les points intermédiaires s'annulent (chaque point apparaît une fois comme arrivée et une fois comme départ) ; il ne reste que le premier départ et la dernière arrivée.")
        s.fin("La somme vaut %s" % (res or "une combinaison de vecteurs non réductible à un seul"), valeur=res)
    return s


# ======================================================================================== divers géométrie
def aire_triangle_rapport(k):
    s = Sol("Rapport des aires de deux triangles semblables", "ra%s" % k)
    s.p("Si deux triangles sont semblables avec un rapport de similitude k pour les longueurs, le rapport de leurs aires est k².")
    s.fin("rapport des aires = k² = %s" % nombre(F(k) ** 2), valeur=F(k) ** 2)
    return s


def cercle_angles(angle_au_centre):
    s = Sol("Angle inscrit et angle au centre", "ca%s" % angle_au_centre)
    s.p("Dans un cercle, un angle inscrit mesure la moitié de l'angle au centre qui intercepte le même arc.")
    a = F(str(angle_au_centre))
    s.fin("angle inscrit = %s ÷ 2 = %s°" % (nombre(a), nombre(a / 2)), valeur=a / 2)
    return s


def arc_longueur(r, angle, pi=3):
    r, a = F(str(r)), F(str(angle))
    ps, pf = _pi(pi)
    s = Sol("Longueur d'un arc de cercle", "al%s%s" % (r, angle))
    s.p("La longueur d'un arc est proportionnelle à son angle : L = (angle/360) × 2πr.")
    L = a / 360 * 2 * F(str(pi)) * r if ps != "π" else a / 360 * 2 * r
    s.m("L = (%s/360) × 2 × %s × %s = %s%s" % (nombre(a), ps, nombre(r), nombre(L), "π" if ps == "π" else ""))
    s.fin("L = %s%s" % (nombre(L), "π cm" if ps == "π" else " cm"), valeur=L)
    return s
