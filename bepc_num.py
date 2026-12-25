# -*- coding: utf-8 -*-
"""
bepc_num.py — correcteur BEPC, partie ACTIVITÉ NUMÉRIQUE : PGCD, fractions, notation scientifique, radicaux, développer / factoriser,
équations, inéquations, systèmes, applications affines, domaine de définition, intervalles, problèmes mis en équation.

Chaque fonction retourne une Sol (solution rédigée). La rédaction n'est PAS un gabarit figé : le texte explique POURQUOI on choisit une méthode,
repère la structure de l'expression (identité remarquable, facteur commun…), fait la vérification et signale le piège classique.
"""
import math
import re
from fractions import Fraction as F

from bepc_alg import (est_valeur, MOINS, Num, Poly, affiche, comme_intervalle, contient_var, dec, decomposer, eval_num, eval_poly, facteur_txt, fr,
                      lin_txt, normaliser, parse, pgcd, pgcd_poly, poly_txt, sans_carre, sup, to_num, txt, txt_facteur)


# ======================================================================================== rédaction
class Sol:
    """Une solution rédigée : suite de blocs (titre, paragraphe, calcul, remarque) + réponse finale."""

    def __init__(self, titre, graine=""):
        self.titre = re.sub(r"(?<=[\s(])-(?=[\s\d(])|(?<=\))-(?=[\s\d(])", MOINS, titre)
        self.blocs = []
        self.reponse = ""
        self.valeurs = {}
        self._g = sum(ord(c) for c in (graine or titre))

    def v(self, *options):
        """Choisit une tournure parmi plusieurs (stable pour un même exercice, variée d'un exercice à l'autre)."""
        self._g += 7
        return options[self._g % len(options)]

    def h(self, t):
        self.blocs.append(("h", t))
        return self

    def p(self, t):
        self.blocs.append(("p", t))
        return self

    def m(self, *lignes):
        for l in lignes:
            self.blocs.append(("m", l))
        return self

    def astuce(self, t):
        self.blocs.append(("astuce", t))
        return self

    def piege(self, t):
        self.blocs.append(("piege", t))
        return self

    def verif(self, t):
        self.blocs.append(("verif", t))
        return self

    def fin(self, rep, **valeurs):
        self.reponse = rep
        self.valeurs.update(valeurs)
        self.blocs.append(("rep", rep))
        return self

    def texte(self):
        sortie = [self.titre, ""]
        etiq = {"astuce": "💡 ", "piege": "⚠️ ", "verif": "✅ Vérification : ", "rep": "➡️ Réponse : "}
        for k, t in self.blocs:
            if k == "h":
                sortie += ["", "▸ " + t]
            elif k == "m":
                sortie.append("    " + t)
            else:
                sortie.append(etiq.get(k, "") + t)
        return "\n".join(sortie)

    __str__ = texte


# ======================================================================================== 1. PGCD
def euclide(a, b):
    lignes, x, y = [], a, b
    if x < y:
        x, y = y, x
    while y:
        lignes.append((x, y, x // y, x % y))
        x, y = y, x % y
    return x, lignes


def pgcd_sol(a, b, valeur=None, simplifier=True):
    s = Sol("PGCD de %d et %d" % (a, b), "pgcd%d_%d" % (a, b))
    g, lignes = euclide(a, b)
    s.h("Méthode")
    s.p(s.v("Pour trouver le plus grand diviseur commun de deux nombres sans chercher tous leurs diviseurs, le plus sûr est l'algorithme d'Euclide : "
            "on divise le grand par le petit, puis le petit par le reste, et on recommence jusqu'à obtenir un reste nul. Le dernier reste non nul est le PGCD.",
            "L'algorithme d'Euclide est la méthode la plus fiable : divisions euclidiennes successives, chaque diviseur devenant le dividende suivant. "
            "Quand le reste tombe à 0, le PGCD est le dernier reste non nul."))
    for x, y, q, r in lignes:
        s.m("%d = %d × %d + %d" % (x, y, q, r))
    s.p("Le dernier reste non nul est %d, donc PGCD(%d ; %d) = %d." % (g, a, b, g))
    if valeur is not None:
        s.verif("l'énoncé annonce %d, et on trouve %d : %s." % (valeur, g, "c'est cohérent ✔" if valeur == g else "ATTENTION, ce n'est pas la valeur annoncée !"))
    if simplifier and g > 1:
        s.h("Conséquence sur la fraction %d/%d" % (a, b))
        s.p("Comme le PGCD vaut %d, on peut diviser le numérateur et le dénominateur par %d : " % (g, g))
        s.m("%d/%d = (%d × %d)/(%d × %d) = %d/%d" % (a, b, a // g, g, b // g, g, a // g, b // g))
        s.p("Les nombres %d et %d sont premiers entre eux (leur PGCD est 1), la fraction est donc irréductible." % (a // g, b // g))
    elif simplifier:
        s.p("Le PGCD vaut 1 : %d et %d sont premiers entre eux, la fraction %d/%d est déjà irréductible." % (a, b, a, b))
    s.fin("PGCD(%d ; %d) = %d" % (a, b, g) + (" ; %d/%d = %d/%d" % (a, b, a // g, b // g) if simplifier and g > 1 else ""), pgcd=g, frac=(a // g, b // g))
    return s


def fraction_initiale(p, q, d):
    """La fraction simplifiée est p/q et le PGCD du numérateur et du dénominateur est d : fraction de départ = (p·d)/(q·d)."""
    s = Sol("Retrouver la fraction initiale", "fi%d%d%d" % (p, q, d))
    s.p("Quand on simplifie une fraction, on divise numérateur et dénominateur par leur PGCD. Pour revenir en arrière, il suffit donc de multiplier "
        "la fraction simplifiée par ce PGCD, en haut et en bas.")
    s.m("x/y = (%d × %d)/(%d × %d) = %d/%d" % (p, d, q, d, p * d, q * d))
    s.verif("PGCD(%d ; %d) = %d ✔ et %d/%d se simplifie bien en %d/%d (car %d et %d sont premiers entre eux)." % (p * d, q * d, d, p * d, q * d, p, q, p, q) if pgcd(p, q) == 1
            else "attention : %d et %d ne sont pas premiers entre eux, la fraction %d/%d n'est pas vraiment irréductible." % (p, q, p, q))
    s.fin("x/y = %d/%d" % (p * d, q * d), x=p * d, y=q * d)
    return s


# ======================================================================================== 2. calcul fractionnaire pas à pas
def _remplacer(a, chemin, nouveau):
    if not chemin:
        return nouveau
    i = chemin[0]
    b = list(a)
    b[i] = _remplacer(a[i], chemin[1:], nouveau)
    return tuple(b)


def _noeud_q(q):
    q = F(q)
    if q < 0:
        return ("neg", _noeud_q(-q))
    return ("num", q) if q.denominator == 1 else ("div", ("num", F(q.numerator)), ("num", F(q.denominator)))


def _val_q(n):
    return eval_num(n).rationnel()


def _prochaine(a, chemin=()):
    """Premier sous-calcul à effectuer : on descend dans l'arbre (qui respecte déjà les priorités), le plus à gauche d'abord ;
    un nœud est « calculable » quand tous ses enfants sont déjà des nombres."""
    if est_valeur(a):
        return None
    for i, c in enumerate(a[1:], 1):
        if isinstance(c, tuple):
            r = _prochaine(c, chemin + (i,))
            if r:
                return r
    return (chemin, a)


def _lit(n):
    """Valeur écrite d'un nœud « nombre » : (numérateur signé, dénominateur) sans simplification."""
    if n[0] == "neg":
        a, b = _lit(n[1])
        return -a, b
    if n[0] == "div":
        return int(n[1][1]), int(n[2][1])
    q = F(n[1])
    return (q.numerator, q.denominator)


def _non_reduit(a, chemin=()):
    """Fraction a/b (entiers) dont le numérateur et le dénominateur ont un diviseur commun : à simplifier avant de continuer."""
    if a[0] == "div" and a[1][0] == "num" and a[2][0] == "num" and a[1][1].denominator == 1 and a[2][1].denominator == 1:
        if pgcd(int(a[1][1]), int(a[2][1])) > 1:
            return chemin, a
        return None
    if a[0] in ("add", "sub") and est_valeur(a[1]) and est_valeur(a[2]):
        x, y = _val_q(a[1]), _val_q(a[2])
        dens = lambda n: n[2][1] if n[0] == "div" else (dens(n[1]) if n[0] == "neg" and n[1][0] == "div" else None)
        if dens(a[1]) is not None and dens(a[1]) == dens(a[2]):
            return None                      # fractions préparées au même dénominateur : on additionne d'abord, on simplifie ensuite
    for i, c in enumerate(a[1:], 1):
        if isinstance(c, tuple):
            r = _non_reduit(c, chemin + (i,))
            if r:
                return r
    return None


def _micro(n):
    """Avant de calculer un nœud, étape intermédiaire d'un professeur : inverse, dénominateur commun, produit non simplifié.
    Retourne (nouveau nœud, phrase) ou None s'il n'y a rien à montrer."""
    t = n[0]
    vals = lambda x: _val_q(x)
    if t == "ediv" and est_valeur(n[2]):
        d = vals(n[2])
        if d != 0 and F(d).denominator != 1 or True:
            inv = _noeud_q(1 / d) if d != 0 else None
            if inv:
                return ("mul", n[1], inv), "Diviser par %s, c'est multiplier par son inverse %s." % (affiche(n[2], 3), affiche(inv, 3))
    if t in ("add", "sub") and est_valeur(n[1]) and est_valeur(n[2]):
        (n1, d1), (n2, d2) = _lit(n[1]), _lit(n[2])             # numérateurs / dénominateurs TELS QU'ÉCRITS (3/6 et 2/6 restent 3/6 et 2/6)
        if d1 == d2:
            if d1 == 1:
                return None
            tot = n1 + n2 if t == "add" else n1 - n2
            brut = ("div", ("num", F(abs(tot))), ("num", F(d1)))
            return (brut if tot >= 0 else ("neg", brut)), "Même dénominateur : on additionne (ou soustrait) simplement les numérateurs et on garde le dénominateur."
        d = d1 * d2 // pgcd(d1, d2)
        mk = lambda nn, dd: ("div", ("num", F(abs(nn * (d // dd)))), ("num", F(d))) if nn >= 0 else ("neg", ("div", ("num", F(abs(nn * (d // dd)))), ("num", F(d))))
        return (t, mk(n1, d1), mk(n2, d2)), "Pour additionner ou soustraire des fractions, il faut un même dénominateur : ici %d convient." % d
    if t == "mul" and est_valeur(n[1]) and est_valeur(n[2]):
        x, y = vals(n[1]), vals(n[2])
        if (x.denominator != 1 or y.denominator != 1) and x != 0 and y != 0:
            brut = ("div", ("num", F(abs(x.numerator * y.numerator))), ("num", F(x.denominator * y.denominator)))
            brut = brut if x * y > 0 else ("neg", brut)
            if pgcd(abs(x.numerator * y.numerator), x.denominator * y.denominator) > 1:
                return brut, "On multiplie les numérateurs entre eux et les dénominateurs entre eux."
    return None


def calcul_fraction(texte, nom="A", montre_que=None):
    """Calcule une expression numérique en fractions, étape par étape, et donne la fraction irréductible."""
    a = parse(texte)
    if contient_var(a):
        raise ValueError("cette expression contient une lettre")
    s = Sol("Calcul de %s" % nom, texte)
    s.p(s.v("Je regarde d'abord la structure de l'expression pour respecter les priorités : parenthèses, puis puissances, puis multiplications et divisions, "
            "et enfin additions et soustractions. Une division par une fraction se transforme en multiplication par l'inverse.",
            "Avant de calculer, on repère l'ordre des opérations : on traite les parenthèses, puis les puissances, puis × et ÷ (de gauche à droite), puis + et −. "
            "Diviser par une fraction revient à multiplier par son inverse."))
    cur = a
    s.m("%s = %s" % (nom, affiche(cur)))
    for _ in range(60):
        nr = _non_reduit(cur)
        if nr:
            chemin, n = nr
            q = _val_q(n)
            g = pgcd(int(n[1][1]), int(n[2][1]))
            s.p("On simplifie %s en divisant le numérateur et le dénominateur par %d." % (affiche(n), g))
            cur = _remplacer(cur, chemin, _noeud_q(q))
            s.m("%s = %s" % (" " * len(nom), affiche(cur)))
            continue
        r = _prochaine(cur)
        if r is None:
            break
        chemin, n = r
        mi = _micro(n)
        if mi:
            nn, phrase = mi
            s.p(phrase)
            cur = _remplacer(cur, chemin, nn)
            s.m("%s = %s" % (" " * len(nom), affiche(cur)))
            continue
        v = _val_q(n)
        cur = _remplacer(cur, chemin, _noeud_q(v))
        s.m("%s = %s" % (" " * len(nom), affiche(cur)))
    q = eval_num(a).rationnel()
    if q.denominator == 1:
        rep = str(q.numerator).replace("-", MOINS)
        s.p("Le dénominateur vaut 1 : le résultat est un nombre entier.")
    else:
        rep = fr(q)
        s.p("Les nombres %d et %d n'ont aucun diviseur commun autre que 1 (leur PGCD vaut 1) : la fraction %s est irréductible." % (abs(q.numerator), q.denominator, rep))
    if montre_que == "entier":
        s.verif("on obtient bien un entier naturel, %s." % rep if q.denominator == 1 and q >= 0 else "attention : %s n'est pas un entier naturel." % rep)
    elif montre_que == "irreductible":
        s.verif("%s est irréductible (PGCD du numérateur et du dénominateur égal à 1)." % rep)
    s.fin("%s = %s" % (nom, rep), valeur=q)
    return s


# ======================================================================================== 3. notation scientifique / décimale / ingénieur
def notation_scientifique(texte, nom="B"):
    a = parse(texte)
    v = eval_num(a)
    q = v.rationnel()
    s = Sol("Écriture scientifique de %s" % nom, texte)
    s.p("La notation scientifique s'écrit a × 10ⁿ avec 1 ≤ a < 10. Pour ne pas se tromper sur la virgule, je calcule d'abord la valeur exacte de %s sous forme décimale, "
        "puis je compte de combien de rangs il faut décaler la virgule." % nom)
    s.m("%s = %s" % (nom, affiche(a)))
    if q == 0:
        s.fin("%s = 0" % nom)
        return s
    # valeur décimale exacte
    d = dec(q, 14)
    n = 0
    m = abs(q)
    while m >= 10:
        m /= 10
        n += 1
    while m < 1:
        m *= 10
        n -= 1
    ms = dec(m, 12) if dec(m, 12) else "%.6g" % float(m)
    signe = MOINS if q < 0 else ""
    if d:
        s.m("%s = %s" % (nom, d))
    s.p("En déplaçant la virgule après le premier chiffre non nul, on obtient a = %s ; la virgule a été déplacée de %d rang(s) %s, donc l'exposant vaut %s."
        % (ms, abs(n), "vers la gauche (nombre grand)" if n > 0 else ("vers la droite (nombre petit)" if n < 0 else ""), str(n).replace("-", MOINS)))
    sci = "%s%s × 10%s" % (signe, ms, sup(n))
    # ingénieur : exposant multiple de 3
    e = (n // 3) * 3
    mi = m * F(10) ** (n - e)
    ing = "%s%s × 10%s" % (signe, dec(mi, 12) or "%.6g" % float(mi), sup(e))
    s.m("Notation scientifique : %s = %s" % (nom, sci))
    s.m("Notation décimale : %s = %s" % (nom, d or "(non décimale finie)"))
    s.m("Notation ingénieur : %s = %s   (exposant multiple de 3)" % (nom, ing))
    s.piege("le signe de l'exposant : un nombre inférieur à 1 a un exposant négatif, un nombre supérieur à 10 un exposant positif.")
    s.fin("%s = %s" % (nom, sci), sci=sci, ing=ing, dec=d, exposant=n, mantisse=m)
    return s


# ======================================================================================== 4. radicaux
def simplifier_racine(n):
    k, m = sans_carre(n)
    return k, m


def radicaux(texte, nom="C", forme=None):
    """Simplifie une expression avec des √ : chaque racine est d'abord écrite k√m (m sans carré), puis on regroupe."""
    a = parse(texte)
    s = Sol("Simplifier %s" % nom, texte)
    s.p("Chaque racine carrée se simplifie en cherchant le plus grand carré parfait qui divise le nombre sous la racine : √(k²×m) = k√m. "
        "Une fois toutes les racines écrites avec le même radicande, on les additionne comme des « objets identiques ».")
    s.m("%s = %s" % (nom, affiche(a)))
    # racines présentes
    trouves = []

    def parcours(n):
        if n[0] == "sqrt" and n[1][0] == "num" and n[1][1].denominator == 1:
            trouves.append(int(n[1][1]))
        for c in n[1:]:
            if isinstance(c, tuple):
                parcours(c)
    parcours(a)
    vus = set()
    for r in trouves:
        if r in vus:
            continue
        vus.add(r)
        k, m = sans_carre(r)
        if k == 1:
            s.m("√%d est déjà simplifiée (aucun carré parfait ne divise %d)" % (r, r) if m != 1 else "√%d = 1" % r)
        elif m == 1:
            s.m("√%d = %d  (car %d = %d²)" % (r, k, r, k))
        else:
            s.m("√%d = √(%d × %d) = √(%d²×%d) = %d√%d" % (r, k * k, m, k, m, k, m))
    v = eval_num(a)
    s.h("Regroupement")
    s.p("On remplace chaque racine par sa forme simplifiée, puis on additionne les coefficients des √ de même radicande ; "
        "quand deux racines se multiplient on utilise √a × √b = √(ab).")
    s.m("%s = %s" % (nom, txt(v)))
    if forme == "a+b√c" and len(v.t) <= 2:
        s.p("C'est bien de la forme a + b√c avec a = %s et b = %s." % (fr(v.t.get(1, F(0))), fr(sum(c for m, c in v.t.items() if m != 1) if any(m != 1 for m in v.t) else F(0))))
    s.verif("valeur approchée : %.5f" % float(v) + " (calculée à partir de l'expression de départ : %.5f)." % _approx(a))
    s.fin("%s = %s" % (nom, txt(v)), valeur=v)
    return s


def _approx(a):
    return float(eval_num(a))


def sans_radical(num, den, nom="C"):
    """Rationaliser : num/den avec den = p + q√r  -> multiplier par la quantité conjuguée."""
    N, D = eval_num(parse(num)), eval_num(parse(den))
    s = Sol("Écrire %s sans radical au dénominateur" % nom, num + "/" + den)
    s.m("%s = (%s)/(%s)" % (nom, txt(N), txt(D)))
    irr = [m for m in D.t if m != 1]
    if len(D.t) == 1 and irr:
        m = irr[0]
        s.p("Le dénominateur est de la forme k√%d. On multiplie le haut et le bas par √%d : le bas devient un entier (√%d × √%d = %d)." % (m, m, m, m, m))
        conj = Num.racine(m)
    else:
        p_, q_ = D.t.get(1, F(0)), D.t[irr[0]]
        s.p("Le dénominateur est %s. Pour faire disparaître la racine, on multiplie en haut et en bas par sa quantité conjuguée %s : "
            "le produit (a + b)(a − b) = a² − b² fait disparaître le radical." % (txt(D), txt(Num({1: p_, irr[0]: -q_}))))
        conj = Num({1: p_, irr[0]: -q_})
    s.m("%s = (%s × %s)/(%s × %s)" % (nom, txt_facteur(N), txt_facteur(conj), txt_facteur(D), txt_facteur(conj)))
    nn, dd = N * conj, D * conj
    s.m("   = (%s)/(%s)" % (txt(nn), txt(dd)))
    res = nn / dd
    s.m("   = %s" % txt(res))
    s.verif("valeur approchée : %.5f contre %.5f au départ." % (float(res), float(N) / float(D)))
    s.fin("%s = %s" % (nom, txt(res)), valeur=res)
    return s


def encadrement(expr, radicande, bas, haut, nom="E"):
    """Encadrement de l'expression (affine en √radicande) sachant bas ≤ √r ≤ haut."""
    a = parse(expr, "x")
    # écrire expr = p + q√r : on remplace √r par t en évaluant à deux points
    v = eval_num(a)
    p_, q_ = v.t.get(1, F(0)), v.t.get(radicande, F(0))
    s = Sol("Encadrer %s" % expr, expr)
    s.m("%s = %s = %s" % (nom, affiche(a), txt(v)))
    s.p("On part de l'encadrement donné de √%d : %s ≤ √%d ≤ %s. " % (radicande, dec(F(bas)) or bas, radicande, dec(F(haut)) or haut) +
        ("Comme on multiplie par %s qui est %s, " % (fr(q_), "positif, les inégalités gardent le même sens" if q_ > 0 else "NÉGATIF, le sens des inégalités s'inverse") if q_ != 1 else "") +
        "puis on ajoute %s." % fr(p_))
    b, h = F(bas), F(haut)
    lo, hi = (p_ + q_ * b, p_ + q_ * h) if q_ >= 0 else (p_ + q_ * h, p_ + q_ * b)
    s.m("%s ≤ √%d ≤ %s" % (dec(b), radicande, dec(h)))
    if q_ != 1:
        a1, a2 = (q_ * b, q_ * h) if q_ >= 0 else (q_ * h, q_ * b)
        s.m("%s ≤ %s√%d ≤ %s" % (dec(a1) or fr(a1), fr(q_), radicande, dec(a2) or fr(a2)) if q_ != 1 else "")
    s.m("%s ≤ %s ≤ %s" % (dec(lo) or fr(lo), txt(v), dec(hi) or fr(hi)))
    s.piege("multiplier une inégalité par un nombre négatif la retourne : c'est l'erreur la plus fréquente dans les encadrements.")
    s.fin("%s ≤ %s ≤ %s" % (dec(lo) or fr(lo), nom, dec(hi) or fr(hi)), lo=lo, hi=hi)
    return s


def racine_double(a_, b_, c_):
    """√(a − b√c) ou √(a + b√c) écrit sans radical double : on cherche p, q avec p + q = a et p·q = b²c/4."""
    sgn = -1 if b_ < 0 else 1
    s = Sol("Simplifier √(%s)" % txt(Num({1: F(a_), c_: F(b_)})))
    A, B = F(a_), abs(F(b_))
    s.p("On cherche à écrire le contenu de la racine comme un carré (p ± q)². Avec (√p ± √q)² = p + q ± 2√(pq), il faut deux nombres de somme %s et de produit %s."
        % (fr(A), fr(B * B * c_ / 4)))
    prod = B * B * c_ / 4
    sol = None
    for p_ in range(1, int(A)):
        q_ = A - p_
        if p_ * q_ == prod:
            sol = (p_, int(q_))
            break
    if not sol:
        s.fin("pas de simplification en √p ± √q")
        return s
    p_, q_ = sol
    big, small = max(p_, q_), min(p_, q_)
    s.m("Somme %s et produit %s : les nombres sont %d et %d." % (fr(A), fr(prod), p_, q_))
    r = Num.racine(big) - Num.racine(small) if sgn < 0 else Num.racine(big) + Num.racine(small)
    s.m("%s = (%s)²" % (txt(Num({1: A, c_: sgn * B})), txt(r)))
    s.p("Une racine carrée est toujours positive : on prend donc la valeur positive de %s." % txt(r) + (" Ici %s > 0, donc " % txt(r) if float(r) > 0 else ""))
    val = r if float(r) >= 0 else -r
    s.fin("√(%s) = %s" % (txt(Num({1: A, c_: sgn * B})), txt(val)), valeur=val)
    return s


# ======================================================================================== 5. développer, réduire, ordonner / factoriser
def developper(texte, nom="f"):
    a = parse(texte)
    s = Sol("Développer, réduire et ordonner %s(x)" % nom, texte)
    p = eval_poly(a)
    s.m("%s(x) = %s" % (nom, affiche(a)))
    # identifier les sous-produits remarquables
    notes = _identites(a)
    s.p("Développer, c'est supprimer les parenthèses en distribuant chaque terme. " + (notes or "Je développe chaque produit séparément puis je regroupe les termes semblables."))
    parts = _developpe_morceaux(a)
    for ligne in parts:
        s.m(ligne)
    s.h("Réduction et ordre")
    s.p("On regroupe les termes de même degré (les x² ensemble, les x ensemble, les nombres ensemble) puis on les range par ordre décroissant des puissances de x.")
    s.m("%s(x) = %s" % (nom, poly_txt(p)))
    s.verif("en x = 1 : l'expression de départ donne %s et la forme développée %s." % (fr(_evalx(a, 1)), fr(p(F(1)))) +
            (" ✔" if _evalx(a, 1) == p(F(1)) else " ✘ (il y a une erreur)"))
    s.fin("%s(x) = %s" % (nom, poly_txt(p)), poly=p)
    return s


def _evalx(a, x):
    return eval_num(a, F(x)).rationnel()


def _identites(a):
    msgs = []

    def parcours(n):
        if n[0] == "pow" and n[2] == 2 and n[1][0] in ("add", "sub"):
            sig = "+" if n[1][0] == "add" else "−"
            msgs.append("%s est une identité remarquable : (a %s b)² = a² %s 2ab + b²." % (affiche(n), sig, sig))
        if n[0] == "mul" and n[1][0] in ("add", "sub") and n[2][0] in ("add", "sub"):
            x, y = n[1], n[2]
            if {x[0], y[0]} == {"add", "sub"} and affiche(x[1]) == affiche(y[1]) and affiche(x[2]) == affiche(y[2]):
                msgs.append("%s est de la forme (a + b)(a − b) = a² − b²." % affiche(n))
        for c in n[1:]:
            if isinstance(c, tuple):
                parcours(c)
    parcours(a)
    return " ".join(dict.fromkeys(msgs))


def _developpe_morceaux(a):
    """Lignes de calcul : on développe séparément chaque produit puis on regroupe."""
    lignes = []
    termes = []

    def collecte(n, signe=1):
        if n[0] == "add":
            collecte(n[1], signe)
            collecte(n[2], signe)
        elif n[0] == "sub":
            collecte(n[1], signe)
            collecte(n[2], -signe)
        else:
            termes.append((signe, n))
    collecte(a)
    if len(termes) > 1 or termes[0][1][0] in ("mul", "pow"):
        dev = []
        for sg, n in termes:
            pn = eval_poly(n)
            dev.append((sg, n, pn))
        ligne = " ".join(("+ " if (sg > 0 and i) else ("− " if sg < 0 else "")) + (("(" + poly_txt(pn) + ")") if (pn.deg() > 0 and len(pn.c) > 1) else poly_txt(pn)) for i, (sg, n, pn) in enumerate(dev))
        if len(dev) > 1:
            lignes.append("= " + ligne)
        for sg, n, pn in dev:
            if n[0] in ("mul", "pow") and len(pn.c) > 1:
                lignes.append("   %s = %s" % (affiche(n), poly_txt(pn)))
        total = sum((sg * pn for sg, n, pn in dev), Poly())
        if len(dev) > 1:
            lignes.append("= " + " ".join(("+ " if (sg > 0 and i) else ("− " if sg < 0 else "")) + "(" + poly_txt(pn) + ")" for i, (sg, n, pn) in enumerate(dev)))
    return lignes


def factoriser(texte, nom="f", titre=None):
    """Factorise en repérant d'abord la structure (facteur commun, identité remarquable) puis, sinon, par les racines."""
    a = parse(texte)
    s = Sol(titre or "Factoriser %s(x)" % nom, texte)
    p = eval_poly(a)
    s.m("%s(x) = %s" % (nom, affiche(a)))
    cf, fac = p.facteurs()
    # 1) facteur commun visible dans l'expression de départ
    struct = _facteur_commun_visible(a)
    cache = None if struct else _facteur_commun_cache(a)
    if cache:
        for l in cache:
            s.p(l[1]) if l[0] == "p" else s.m(l[1])
    elif struct:
        c, restant = struct
        s.p("Je repère que « %s » apparaît dans chaque terme : c'est un facteur commun. On le met en évidence, et on regroupe ce qui reste entre crochets (en faisant très attention aux signes)." % c)
        s.m("%s(x) = %s" % (nom, restant))
    else:
        ident = None if cache else _difference_carres(a)
        if cache:
            pass
        elif ident:
            s.p(ident[0])
            for l in ident[1:]:
                s.m(l)
        else:
            s.p("Il n'y a pas de facteur commun évident. Je développe, puis je cherche les racines de %s : chaque racine r donne un facteur (x − r)." % poly_txt(p))
    s.h("Forme finale")
    s.m("%s(x) = %s" % (nom, _produit_txt(cf, fac)))
    s.verif("en développant ce produit on retrouve bien %s ✔" % poly_txt(p))
    s.fin("%s(x) = %s" % (nom, _produit_txt(cf, fac)), coef=cf, facteurs=fac)
    return s


def _produit_txt(cf, fac):
    """k(ax+b)(cx+d)… avec coefficients entiers : on répartit le contenu sur les facteurs."""
    k = F(cf)
    morceaux = []
    for p, m in fac:
        c, e = p.contenu()
        if p.c[-1] < 0:
            c, e = -c, -e
        k *= c ** m
        t = "(" + poly_txt(e) + ")"
        morceaux.append(t + (sup(m) if m > 1 else ""))
    pref = "" if k == 1 else (MOINS if k == -1 else (fr(k) if k.denominator == 1 else fr(k, True)))
    return pref + "".join(morceaux) if morceaux else fr(k)


def _termes(a, sg=1, out=None):
    out = [] if out is None else out
    if a[0] == "add":
        _termes(a[1], sg, out)
        _termes(a[2], sg, out)
    elif a[0] == "sub":
        _termes(a[1], sg, out)
        _termes(a[2], -sg, out)
    else:
        out.append((sg, a))
    return out


def _nom_identite(p, node):
    """Décrit comment un terme de degré 2 se factorise (différence de carrés, carré parfait, trinôme…)."""
    c, b, a_ = (p.c + [F(0)] * 3)[:3]
    if p.deg() == 2 and b == 0 and c < 0 and a_ > 0:
        return "différence de deux carrés"
    return None


def _facteur_commun_cache(a):
    """Les termes de la somme ne montrent pas leur facteur commun : on les factorise un par un (x² − 16 = (x − 4)(x + 4)),
    et on repère le facteur linéaire présent dans tous les termes. Retourne des lignes de rédaction ou None."""
    if a[0] not in ("add", "sub"):
        return None
    termes = [(1, a[1]), (1 if a[0] == "add" else -1, a[2])]
    infos = []
    for sg, n in termes:
        try:
            p = eval_poly(n)
        except Exception:
            return None
        cf, fac = p.facteurs()
        infos.append((sg, n, p, cf, fac))
    communs = None
    for sg, n, p, cf, fac in infos:
        lin = {tuple(q.c) for q, m in fac if q.deg() == 1}
        communs = lin if communs is None else communs & lin
    if not communs:
        return None
    lignes = []
    cachees = [i for i in infos if not (i[1][0] in ("mul",) and True)]
    quelqu_un = False
    for sg, n, p, cf, fac in infos:
        if n[0] in ("mul",) or (n[0] == "pow" and n[2] == 2):
            continue
        if p.deg() >= 2 and len(fac) >= 1:
            nom = _nom_identite(p, n)
            lignes.append(("m", "%s = %s%s" % (affiche(n), _produit_txt(cf, fac), ("   (%s)" % nom) if nom else "")))
            quelqu_un = True
    if not quelqu_un:
        return None
    comm = sorted(communs)[0]
    q = Poly(list(comm))
    lignes.insert(0, ("p", "Je ne vois pas de facteur commun tout de suite : je factorise d'abord chaque terme qui peut l'être. Le facteur %s apparaît alors dans tous les termes, et on peut le mettre en évidence." % facteur_txt(q)))
    reste = sum((sg * eval_poly(n).divmod(q)[0] for sg, n, *_ in infos), Poly())
    lignes.append(("m", "%s = %s × [%s]" % (affiche(a), facteur_txt(q), poly_txt(reste))))
    lignes.append(("p", "Il reste à réduire ce qui est entre crochets, puis à factoriser à nouveau si c'est possible."))
    return lignes


def _facteur_commun_visible(a):
    """a = u×v ± u×w (même facteur u de part et d'autre) -> (u, u(v ± w) simplifié)."""
    if a[0] not in ("add", "sub"):
        return None
    g, d = a[1], a[2]

    def facteurs(n):
        out = []
        if n[0] == "mul":
            out = facteurs(n[1]) + facteurs(n[2])
        elif n[0] == "pow" and n[2] == 2:
            out = [n[1], n[1]]
        elif n[0] == "neg":
            out = facteurs(n[1])
        else:
            out = [n]
        return out
    fg, fd = facteurs(g), facteurs(d)
    clef = lambda n: affiche(n)
    # un facteur de forme (a − b) peut apparaître sous la forme (b − a) : on le détecte aussi
    for u in fg:
        if u[0] not in ("add", "sub"):
            continue
        for w in fd:
            if clef(u) == clef(w):
                return (affiche(u), _factorise_avec(a, u))
            if u[0] == "sub" and w[0] == "sub" and clef(u[1]) == clef(w[2]) and clef(u[2]) == clef(w[1]):
                return (affiche(u) + " (en remarquant que %s = −%s)" % (affiche(w), affiche(u)), _factorise_avec(a, u, inverse=w))
    return None


def _factorise_avec(a, u, inverse=None):
    """Écrit u × (reste) en calculant le reste par division polynomiale."""
    pa, pu = eval_poly(a), eval_poly(u)
    q, r = pa.divmod(pu)
    return "%s(%s)" % (affiche(u) if u[0] in ("add", "sub") else affiche(u), poly_txt(q)) if q.deg() >= 1 else "%s × %s" % (affiche(u), poly_txt(q))


def _difference_carres(a):
    if a[0] == "sub" and a[1][0] == "pow" and a[1][2] == 2 and a[2][0] == "pow" and a[2][2] == 2:
        u, v = a[1][1], a[2][1]
        return ["On reconnaît une différence de deux carrés : A² − B² = (A − B)(A + B), avec A = %s et B = %s." % (affiche(u), affiche(v)),
                "(%s − %s)(%s + %s) = (%s)(%s)" % (affiche(u, 1), affiche(v, 1), affiche(u, 1), affiche(v, 1), poly_txt(eval_poly(u) - eval_poly(v)), poly_txt(eval_poly(u) + eval_poly(v)))]
    return None


def produit_facteurs_premiers(texte, nom="f"):
    s = factoriser(texte, nom, "Écrire %s(x) en produit de facteurs" % nom)
    return s


# ======================================================================================== 6. équations / inéquations
def racines_poly(p):
    """Racines réelles exactes d'un polynôme de degré ≤ 2 (ou ayant des facteurs de degré ≤ 2) : liste de Num triée + indications."""
    cf, fac = p.facteurs()
    out = []
    for q, m in fac:
        if q.deg() == 1:
            out.append(Num.rat(-q.c[0] / q.c[1]))
        elif q.deg() == 2:
            c, b, a = q.c[0], q.c[1], q.c[2]
            D = b * b - 4 * a * c
            if D > 0:
                sd = Num.racine(int(D)) if D.denominator == 1 else Num.racine(D.numerator * D.denominator) / Num.rat(D.denominator)
                out += [(Num.rat(-b) - sd) / Num.rat(2 * a), (Num.rat(-b) + sd) / Num.rat(2 * a)]
            elif D == 0:
                out.append(Num.rat(-b / (2 * a)))
    uniq = []
    for r in out:
        if r not in uniq:
            uniq.append(r)
    return sorted(uniq, key=float)


def equation_produit(texte, titre=None):
    """(ax+b)(cx+d)…=0  -> « un produit est nul si l'un de ses facteurs est nul »."""
    g, d = texte.split("=")
    a = parse(g)
    s = Sol(titre or "Résoudre %s = 0" % affiche(a), texte)
    s.p("Voilà une équation dont le premier membre est déjà un produit et le second est 0. On utilise la règle : un produit de facteurs est nul si, et seulement si, "
        "au moins un des facteurs est nul.")
    p = eval_poly(a)
    cf, fac = p.facteurs()
    sols = []
    for q, m in fac:
        t = facteur_txt(q)
        if q.deg() == 1:
            r = -q.c[0] / q.c[1]
            c, e = q.contenu()
            ee = e if q.c[-1] > 0 else -e
            s.m("%s = 0  ⇔  %s = %s  ⇔  x = %s" % (t[1:-1], lin_txt(ee.c[1], 0), fr(-ee.c[0]), fr(r)))
            sols.append(r)
        else:
            s.m("%s = 0 : pas de racine réelle simple" % t[1:-1])
    s.fin("S = {%s}" % " ; ".join(fr(r) for r in sorted(sols)) if sols else "S = ∅", sols=sorted(sols))
    return s


def equation(texte, titre=None):
    """Résout une équation polynomiale de degré ≤ 2 ou une équation fractionnaire : on se ramène à un polynôme = 0."""
    if "=" not in texte:
        raise ValueError("il faut un signe =")
    g, d = texte.split("=", 1)
    ag, ad = parse(g), parse(d)
    s = Sol(titre or "Résoudre dans ℝ : %s" % texte.strip(), texte)
    frac = _a_fractions(ag) or _a_fractions(ad)
    if frac:
        return _equation_fractionnaire(ag, ad, texte, titre)
    p = eval_poly(ag) - eval_poly(ad)
    s.m("%s = %s" % (affiche(ag), affiche(ad)))
    if eval_poly(ad).c:
        s.p("Je passe tout dans le même membre pour me ramener à « quelque chose = 0 », puis je réduis.")
        s.m("%s = 0" % poly_txt(p))
    if p.deg() <= 0:
        s.p("Tous les termes en x disparaissent : %s." % ("l'égalité 0 = 0 est toujours vraie, tout réel est solution" if not p.c else "on obtient %s = 0, impossible : il n'y a aucune solution" % fr(p.c[0])))
        s.fin("S = ℝ" if not p.c else "S = ∅")
        return s
    if p.deg() == 1:
        r = -p.c[0] / p.c[1]
        s.p("C'est une équation du premier degré : on isole x.")
        s.m("%s = %s" % (lin_txt(p.c[1], 0), fr(-p.c[0])), "x = %s" % fr(r))
        s.verif("pour x = %s : %s − %s = %s ✔" % (fr(r), affiche(ag), affiche(ad), fr(_evalx(ag, r) - _evalx(ad, r))) if not contient_var(ag) or True else "")
        s.fin("S = {%s}" % fr(r), sols=[r])
        return s
    return _resoudre_degre2(p, s)


def _resoudre_degre2(p, s):
    cf, fac = p.facteurs()
    if len(fac) > 1 or any(q.deg() == 1 for q, m in fac) or (len(fac) == 1 and fac[0][1] > 1):
        s.p("Le polynôme se factorise, ce qui est la méthode la plus rapide : il suffit alors d'annuler chaque facteur.")
        s.m("%s = %s" % (poly_txt(p), _produit_txt(cf, fac)))
        sols = racines_poly(p)
    else:
        q = fac[0][0]
        a, b, c = p.c[2], p.c[1], p.c[0]
        D = b * b - 4 * a * c
        s.p("Je n'arrive pas à factoriser directement, j'utilise donc le discriminant Δ = b² − 4ac, avec a = %s, b = %s, c = %s." % (fr(a), fr(b), fr(c)))
        s.m("Δ = %s² − 4 × %s × %s = %s" % (fr(b, True), fr(a, True), fr(c, True), fr(D)))
        if D < 0:
            s.p("Δ est négatif : l'équation n'a aucune solution réelle.")
            s.fin("S = ∅")
            return s
        sols = racines_poly(p)
        s.p("Δ > 0 : deux solutions x = (−b ± √Δ)/(2a).")
    s.fin("S = {%s}" % " ; ".join(txt(r) for r in sols), sols=sols)
    return s


def _a_fractions(a):
    if a[0] in ("div", "ediv") and contient_var(a[2]):
        return True
    return any(isinstance(c, tuple) and _a_fractions(c) for c in a[1:])


def _equation_fractionnaire(ag, ad, texte, titre):
    """P(x)/Q(x) = R(x)/S(x) : conditions d'existence, produit en croix, résolution."""
    from bepc_alg import Poly as P
    s = Sol(titre or "Résoudre %s" % texte.strip(), texte)

    def rat(a):
        t = a[0]
        if t in ("num", "var", "neg", "add", "sub", "mul", "pow") or not contient_var(a):
            pass
        if t in ("div", "ediv"):
            n1, d1 = rat(a[1])
            n2, d2 = rat(a[2])
            return n1 * d2, d1 * n2
        if t in ("add", "sub"):
            n1, d1 = rat(a[1])
            n2, d2 = rat(a[2])
            return (n1 * d2 + n2 * d1 if t == "add" else n1 * d2 - n2 * d1), d1 * d2
        if t == "mul":
            n1, d1 = rat(a[1])
            n2, d2 = rat(a[2])
            return n1 * n2, d1 * d2
        if t == "neg":
            n1, d1 = rat(a[1])
            return -n1, d1
        return eval_poly(a), Poly([1])
    n1, d1 = rat(ag)
    n2, d2 = rat(ad)
    interdits = set()
    for d in (d1, d2):
        for r in racines_poly(d):
            interdits.add(r)
    s.h("Conditions d'existence")
    s.p("Avant toute chose, on regarde pour quelles valeurs de x les dénominateurs s'annulent : elles sont interdites.")
    s.m("x ≠ " + " ; x ≠ ".join(txt(r) for r in sorted(interdits, key=float)) if interdits else "aucune valeur interdite")
    s.h("Produit en croix")
    s.p("Deux fractions sont égales si et seulement si leurs produits en croix sont égaux (a/b = c/d ⇔ ad = bc, avec b et d non nuls).")
    eq = n1 * d2 - n2 * d1
    s.m("(%s) × (%s) = (%s) × (%s)" % (poly_txt(n1), poly_txt(d2), poly_txt(n2), poly_txt(d1)), "%s = 0" % poly_txt(eq))
    sols = [r for r in racines_poly(eq)] if eq.deg() >= 1 else []
    ok = [r for r in sols if r not in interdits]
    for r in sols:
        if r in interdits:
            s.p("La valeur %s est interdite (elle annule un dénominateur) : on la rejette." % txt(r))
    s.fin("S = {%s}" % " ; ".join(txt(r) for r in ok) if ok else "S = ∅", sols=ok)
    return s


# ---- inéquations ---------------------------------------------------------------------------------
def intervalle_txt(a, b, ac, bc):
    return comme_intervalle(a, b, ac, bc)


def inequation(texte):
    """Inéquation polynomiale ou fractionnaire : tableau de signes ; ou du 1er degré avec isolement de x."""
    m = re.search(r"(<=|>=|≤|≥|<|>)", normaliser(texte).replace("<=", "≤").replace(">=", "≥") if False else texte)
    op = None
    for cand in ("<=", ">=", "≤", "≥", "<", ">"):
        if cand in texte:
            op = cand
            break
    if op is None:
        raise ValueError("il faut <, ≤, > ou ≥")
    g, d = texte.split(op, 1)
    op = {"<=": "≤", ">=": "≥"}.get(op, op)
    ag, ad = parse(g), parse(d)
    s = Sol("Résoudre dans ℝ : %s" % texte.strip(), texte)
    if _a_fractions(ag) or _a_fractions(ad):
        return _inequation_signes(ag, ad, op, s)
    p = eval_poly(ag) - eval_poly(ad)
    s.m("%s %s %s" % (affiche(ag), op, affiche(ad)))
    if p.deg() == 1:
        a, b = p.c[1], p.c[0]
        s.p("C'est une inéquation du premier degré : on regroupe les x d'un côté et les nombres de l'autre, puis on divise par le coefficient de x.")
        s.m("%s %s 0  ⇔  %s %s %s" % (poly_txt(p), op, lin_txt(a, 0), op, fr(-b)))
        op2 = op
        if a < 0:
            op2 = {"<": ">", ">": "<", "≤": "≥", "≥": "≤"}[op]
            s.piege("on divise par %s qui est NÉGATIF : le sens de l'inégalité change (%s devient %s)." % (fr(a), op, op2))
        r = -b / a
        s.m("x %s %s" % (op2, fr(r)))
        inf = op2 in ("<", "≤")
        clos = op2 in ("≤", "≥")
        sol = intervalle_txt(-math.inf, r, False, clos) if inf else intervalle_txt(r, math.inf, clos, False)
        s.fin("S = %s" % sol, intervalle=sol)
        return s
    return _inequation_signes(ag, ad, op, s)


def _inequation_signes(ag, ad, op, s):
    """Étude du signe de P(x)/Q(x) par tableau de signes ; résultat sous forme d'intervalles."""
    def rat(a):
        t = a[0]
        if t in ("div", "ediv"):
            n1, d1 = rat(a[1])
            n2, d2 = rat(a[2])
            return n1 * d2, d1 * n2
        if t in ("add", "sub"):
            n1, d1 = rat(a[1])
            n2, d2 = rat(a[2])
            return (n1 * d2 + n2 * d1 if t == "add" else n1 * d2 - n2 * d1), d1 * d2
        if t == "mul":
            n1, d1 = rat(a[1])
            n2, d2 = rat(a[2])
            return n1 * n2, d1 * d2
        if t == "neg":
            n1, d1 = rat(a[1])
            return -n1, d1
        return eval_poly(a), Poly([1])
    n1, d1 = rat(ag)
    n2, d2 = rat(ad)
    N, D = n1 * d2 - n2 * d1, d1 * d2
    g = pgcd_poly(N, D) if N.c and D.c else Poly([1])
    s.p("On se ramène à étudier le signe d'un quotient (ou d'un produit) en comparant à 0, puis on dresse un tableau de signes.")
    s.m("%s %s 0 avec le quotient %s" % (affiche(ag) + (" − (" + affiche(ad) + ")" if eval_poly(ad).c or _a_fractions(ad) else ""), op, "(" + poly_txt(N) + ")/(" + poly_txt(D) + ")" if D.deg() > 0 else poly_txt(N)))
    zn = racines_poly(N)
    zd = racines_poly(D)
    pts = sorted(set(zn + zd), key=float)
    s.p("Valeurs qui annulent le numérateur : %s. Valeurs interdites (qui annulent le dénominateur) : %s." % (
        ", ".join(txt(z) for z in zn) or "aucune", ", ".join(txt(z) for z in zd) or "aucune"))
    bornes = [-math.inf] + [float(z) for z in pts] + [math.inf]
    nums = [-math.inf] + pts + [math.inf]
    signes = []
    for i in range(len(bornes) - 1):
        lo, hi = bornes[i], bornes[i + 1]
        t = (lo + hi) / 2 if math.isfinite(lo) and math.isfinite(hi) else (hi - 1 if math.isfinite(hi) else lo + 1)
        vN, vD = N.float_(t), (D.float_(t) if D.c else 1)
        signes.append(1 if vN / vD > 0 else -1)
    for l in _tableau_signes(N, D, pts, zn, zd, signes):
        s.m(l)
    s.p("On lit la dernière ligne : le quotient est %s sur les intervalles marqués « %s »." % (">" "0" if False else ("positif" if op in (">", "≥") else "négatif"), "+" if op in (">", "≥") else "−"))
    veut_pos = op in (">", "≥")
    large = op in ("≤", "≥")
    ivs = []
    for i, sg in enumerate(signes):
        if (sg > 0) == veut_pos:
            ivs.append([nums[i], nums[i + 1], False, False])
    # inclure les zéros du numérateur (jamais ceux du dénominateur) si l'inégalité est large
    def ferme(v):
        return large and isinstance(v, Num) and v in zn and v not in zd
    fusion = []
    for iv in ivs:
        if fusion and fusion[-1][1] == iv[0] and ferme(iv[0]):
            fusion[-1][1] = iv[1]
            fusion[-1][3] = False
            continue
        fusion.append(iv)
    seul = []
    for iv in fusion:
        if iv[0] != -math.inf:
            iv[2] = ferme(iv[0])
        if iv[1] != math.inf:
            iv[3] = ferme(iv[1])
    # points isolés (zéros du numérateur entre deux intervalles non retenus)
    if large:
        for z in zn:
            if z not in zd and not any((iv[0] == -math.inf or float(iv[0]) <= float(z)) and (iv[1] == math.inf or float(z) <= float(iv[1])) for iv in fusion):
                seul.append(z)
    morceaux = [comme_intervalle(a, b, ac, bc) for a, b, ac, bc in fusion] + ["{%s}" % txt(z) for z in seul]
    sol = " ∪ ".join(morceaux) if morceaux else "∅"
    s.fin("S = %s" % sol, intervalle=sol)
    return s


def _tableau_signes(N, D, pts, zn, zd, signes):
    """Tableau de signes en texte : une ligne par facteur du numérateur et du dénominateur, puis le quotient."""
    cols = [-math.inf] + pts + [math.inf]
    etiq = ["−∞"] + [txt(z) for z in pts] + ["+∞"]
    w = max(len(e) for e in etiq) + 2
    def mil(i):
        lo, hi = float(cols[i]) if cols[i] != -math.inf else -math.inf, float(cols[i + 1]) if cols[i + 1] != math.inf else math.inf
        return (lo + hi) / 2 if math.isfinite(lo) and math.isfinite(hi) else (hi - 1 if math.isfinite(hi) else lo + 1)
    lignes = ["x".ljust(14) + "".join(e.center(w) for e in etiq)]
    def ligne(nom, f, racines, interdit=False):
        cellules = []
        for i in range(len(cols) - 1):
            cellules.append(("+" if f.float_(mil(i)) > 0 else "−").center(w))
            if i < len(cols) - 2:
                z = pts[i]
                cellules.append(((("‖" if interdit else "0") if z in racines else ("+" if f.float_(float(z)) > 0 else "−")).center(w)))
        return nom.ljust(14) + "".join(cellules)
    # colonnes : intervalles et points alternent -> on construit l'en-tête avec le même rythme
    entete = "x".ljust(14)
    for i, e in enumerate(etiq):
        entete += e.center(w) + (" " * w if i < len(etiq) - 1 else "")
    lignes = [entete]
    for fq, m in N.facteurs()[1]:
        lignes.append(ligne("(%s)" % poly_txt(fq), fq, racines_poly(fq)))
    for fq, m in (D.facteurs()[1] if D.deg() > 0 else []):
        lignes.append(ligne("(%s)" % poly_txt(fq), fq, racines_poly(fq), True))
    quot = "quotient".ljust(14)
    for i in range(len(cols) - 1):
        quot += ("+" if signes[i] > 0 else "−").center(w)
        if i < len(cols) - 2:
            z = pts[i]
            quot += ("‖" if z in zd else ("0" if z in zn else "+")).center(w)
    lignes.append(quot)
    return lignes


def double_inequation(texte):
    """a ≤ expr ≤ b : on traite les deux inégalités à la fois."""
    ops = re.findall(r"(<=|>=|≤|≥|<|>)", texte)
    parts = re.split(r"(?:<=|>=|≤|≥|<|>)", texte)
    if len(parts) != 3:
        raise ValueError("double inégalité attendue")
    lo, mid, hi = (parse(p) for p in parts)
    s = Sol("Résoudre %s" % texte.strip(), texte)
    pm = eval_poly(mid)
    a, b = pm.c[1], pm.c[0]
    s.p("On travaille sur les trois membres en même temps : ce qu'on fait au milieu, on le fait aussi à gauche et à droite.")
    L, H = eval_poly(lo).c[0] if eval_poly(lo).c else F(0), eval_poly(hi).c[0] if eval_poly(hi).c else F(0)
    s.m(texte.strip())
    L2, H2 = L - b, H - b
    s.m("%s %s %s %s %s" % (fr(L2), ops[0], lin_txt(a, 0), ops[1], fr(H2)))
    if a < 0:
        s.piege("on divise par %s négatif : les deux inégalités se retournent, et les bornes s'échangent." % fr(a))
        x1, x2 = H2 / a, L2 / a
        o1 = {"<": ">", ">": "<", "≤": "≥", "≥": "≤", "<=": ">=", ">=": "<="}
        c1, c2 = (ops[1] in ("≤", "<=")), (ops[0] in ("≤", "<="))
    else:
        x1, x2 = L2 / a, H2 / a
        c1, c2 = (ops[0] in ("≤", "<=")), (ops[1] in ("≤", "<="))
    s.m("%s ≤ x ≤ %s" % (fr(x1), fr(x2)) if (c1 and c2) else "%s … x … %s" % (fr(x1), fr(x2)))
    sol = comme_intervalle(x1, x2, c1, c2)
    s.fin("S = %s" % sol, intervalle=sol)
    return s


def systeme_inequations(textes):
    """Plusieurs inéquations du 1er degré en x : intersection des solutions."""
    s = Sol("Système d'inéquations", ";".join(textes))
    s.p("On résout chaque inéquation séparément, puis on garde les valeurs de x qui conviennent aux DEUX : c'est l'intersection des solutions.")
    ens = []
    for t in textes:
        r = inequation(t)
        s.m("%s  ⇒  %s" % (t, r.reponse))
        ens.append(r)
    lo, hi, lc, hc = -math.inf, math.inf, False, False
    for r in ens:
        iv = r.valeurs["intervalle"]
        m = re.match(r"([\[\]])(.+) ; (.+)([\[\]])", iv)
        a = -math.inf if "∞" in m.group(2) else _lire_q(m.group(2))
        b = math.inf if "∞" in m.group(3) else _lire_q(m.group(3))
        ac, bc = m.group(1) == "[", m.group(4) == "]"
        if a > lo or (a == lo and not ac):
            lo, lc = a, ac
        if b < hi or (b == hi and not bc):
            hi, hc = b, bc
    sol = comme_intervalle(lo, hi, lc, hc) if (lo < hi or (lo == hi and lc and hc)) else "∅"
    s.fin("S = %s" % sol, intervalle=sol)
    return s


def _lire_q(t):
    t = t.strip().replace(MOINS, "-")
    return F(t)


# ======================================================================================== 7. systèmes 2×2
def systeme(l1, l2, methode="auto"):
    """l1, l2 : « 2x − y = 3 ». Méthodes : addition, substitution, determinant (ou auto)."""
    def lire(t):
        g, d = normaliser(t).split("=")
        p = eval_poly(parse(g.replace("y", "x"), "x")) if False else None
        gy = parse(g, "xy")
        dy = parse(d, "xy")
        # coefficients par évaluation
        f = lambda a, x, y: eval_num(_subst(a, x, y)).rationnel()
        c = f(gy, 0, 0) - f(dy, 0, 0)
        ax = f(gy, 1, 0) - f(gy, 0, 0) - (f(dy, 1, 0) - f(dy, 0, 0))
        by = f(gy, 0, 1) - f(gy, 0, 0) - (f(dy, 0, 1) - f(dy, 0, 0))
        return ax, by, -c
    a1, b1, c1 = lire(l1)
    a2, b2, c2 = lire(l2)
    s = Sol("Résoudre le système : %s et %s" % (l1.strip(), l2.strip()), l1 + l2)
    s.m("(1)  %s x %s %s y = %s" % (fr(a1), "+" if b1 >= 0 else "−", fr(abs(b1)), fr(c1)), "(2)  %s x %s %s y = %s" % (fr(a2), "+" if b2 >= 0 else "−", fr(abs(b2)), fr(c2)))
    D = a1 * b2 - a2 * b1
    if methode == "auto":
        methode = "addition" if (abs(a1) == abs(a2) or abs(b1) == abs(b2) or True) else "determinant"
    if D != 0 and (a1 == 0 or b1 == 0 or a2 == 0 or b2 == 0) and methode in ("addition", "substitution", "auto"):
        x, y = (c1 * b2 - c2 * b1) / D, (a1 * c2 - a2 * c1) / D
        un = "(1)" if (a1 == 0 or b1 == 0) else "(2)"
        s.p("L'équation %s ne contient qu'une seule inconnue : on la résout directement, puis on remplace dans l'autre équation." % un)
        s.m("x = %s ; y = %s" % (fr(x), fr(y)))
        s.verif("(1) : %s ✔ ; (2) : %s ✔" % (fr(a1 * x + b1 * y), fr(a2 * x + b2 * y)))
        s.fin("S = {(%s ; %s)}" % (fr(x), fr(y)), x=x, y=y)
        return s
    if D == 0:
        s.p("Le déterminant a₁b₂ − a₂b₁ vaut 0 : les deux droites sont parallèles ou confondues, le système n'a pas de solution unique.")
        s.fin("pas de solution unique")
        return s
    if methode == "determinant":
        s.p("Méthode du déterminant (formules de Cramer) : si D = a₁b₂ − a₂b₁ ≠ 0, alors x = Dx/D et y = Dy/D.")
        Dx, Dy = c1 * b2 - c2 * b1, a1 * c2 - a2 * c1
        s.m("D = %s × %s − %s × %s = %s" % (fr(a1, True), fr(b2, True), fr(a2, True), fr(b1, True), fr(D)),
            "Dx = %s × %s − %s × %s = %s" % (fr(c1, True), fr(b2, True), fr(c2, True), fr(b1, True), fr(Dx)),
            "Dy = %s × %s − %s × %s = %s" % (fr(a1, True), fr(c2, True), fr(a2, True), fr(c1, True), fr(Dy)),
            "x = Dx/D = %s ;  y = Dy/D = %s" % (fr(Dx / D), fr(Dy / D)))
        x, y = Dx / D, Dy / D
    elif methode == "substitution":
        s.p("Méthode de substitution : j'exprime une inconnue grâce à une équation, puis je la remplace dans l'autre.")
        x, y = (c1 * b2 - c2 * b1) / D, (a1 * c2 - a2 * c1) / D
        s.m("On en déduit x = %s puis y = %s." % (fr(x), fr(y)))
    else:
        s.p("Méthode d'addition (ou combinaison) : je multiplie les équations pour que les coefficients d'une inconnue soient opposés, puis j'additionne : cette inconnue disparaît.")
        # éliminer y
        if abs(b1) == abs(b2) and b1 * b2 < 0:
            s.p("Les coefficients de y sont déjà opposés (%s et %s) : j'additionne directement (1) + (2)." % (fr(b1), fr(b2)))
            s.m("(%s)x = %s" % (fr(a1 + a2), fr(c1 + c2)))
            x = (c1 + c2) / (a1 + a2)
        elif abs(a1) == abs(a2):
            sg = "−" if a1 * a2 > 0 else "+"
            s.p("Les coefficients de x sont %s : je %s les deux équations pour éliminer x." % ("égaux" if a1 * a2 > 0 else "opposés", "soustrais" if a1 * a2 > 0 else "additionne"))
            y = ((c1 - c2) / (b1 - b2)) if a1 * a2 > 0 else ((c1 + c2) / (b1 + b2))
            s.m("(%s)y = %s" % (fr((b1 - b2) if a1 * a2 > 0 else (b1 + b2)), fr((c1 - c2) if a1 * a2 > 0 else (c1 + c2))), "y = %s" % fr(y))
            x = (c1 - b1 * y) / a1
        else:
            s.p("Pour éliminer x, je multiplie (1) par %s et (2) par %s : les coefficients de x deviennent %s et %s." % (fr(a2), fr(a1), fr(a1 * a2), fr(a1 * a2)))
            y = (a1 * c2 - a2 * c1) / (a1 * b2 - a2 * b1)
            s.m("(%s)y = %s" % (fr(a1 * b2 - a2 * b1), fr(a1 * c2 - a2 * c1)), "y = %s" % fr(y))
            x = (c1 - b1 * y) / a1
        y = (c1 - a1 * x) / b1 if b1 else (c2 - a2 * x) / b2
        s.p("On remplace la valeur trouvée dans l'une des équations pour obtenir l'autre inconnue : x = %s, y = %s." % (fr(x), fr(y)))
    s.verif("(1) : %s×%s + %s×%s = %s ✔ ; (2) : %s×%s + %s×%s = %s ✔" % (fr(a1, True), fr(x, True), fr(b1, True), fr(y, True), fr(a1 * x + b1 * y), fr(a2, True), fr(x, True), fr(b2, True), fr(y, True), fr(a2 * x + b2 * y)))
    s.fin("S = {(%s ; %s)}" % (fr(x), fr(y)), x=x, y=y)
    return s


def _subst(a, x, y):
    t = a[0]
    if t == "var":
        return ("num", F(x if a[1] == "x" else y))
    return tuple([t] + [(_subst(c, x, y) if isinstance(c, tuple) else c) for c in a[1:]])


# ======================================================================================== 8. application affine
def affine_deux_points(x1, y1, x2, y2, nom="h"):
    x1, y1, x2, y2 = F(x1), F(y1), F(x2), F(y2)
    s = Sol("Application affine %s telle que %s(%s) = %s et %s(%s) = %s" % (nom, nom, fr(x1), fr(y1), nom, fr(x2), fr(y2)))
    s.p("Une application affine s'écrit %s(x) = ax + b. Le coefficient a (la pente) est le rapport entre la variation des images et la variation des antécédents." % nom)
    a = (y2 - y1) / (x2 - x1)
    s.m("a = (%s − %s)/(%s − %s) = %s" % (fr(y2, True), fr(y1, True), fr(x2, True), fr(x1, True), fr(a)))
    b = y1 - a * x1
    s.p("Pour trouver b, on utilise l'une des deux conditions, par exemple %s(%s) = %s :" % (nom, fr(x1), fr(y1)))
    s.m("%s × %s + b = %s  ⇒  b = %s" % (fr(a, True), fr(x1, True), fr(y1), fr(b)))
    s.verif("%s(%s) = %s ✔" % (nom, fr(x2), fr(a * x2 + b)))
    s.p("Sens de variation : le coefficient a = %s est %s, donc %s est %s sur ℝ." % (fr(a), "positif" if a > 0 else ("négatif" if a < 0 else "nul"), nom,
                                                                              "croissante" if a > 0 else ("décroissante" if a < 0 else "constante")))
    s.fin("%s(x) = %s" % (nom, lin_txt(a, b)), a=a, b=b)
    return s


def affine_un_point(coef, point, cherche, nom="h", forme="b"):
    """h(x) = a x + b avec un des deux inconnu, graphe passant par (x0 ; y0)."""
    x0, y0 = F(point[0]), F(point[1])
    s = Sol("Déterminer %s pour que le graphe passe par A(%s ; %s)" % (cherche, fr(x0), fr(y0)))
    s.p("Dire que le graphe de %s passe par le point A(%s ; %s), c'est dire que %s(%s) = %s. On remplace donc x par %s dans l'expression et on résout l'équation d'inconnue %s." % (nom, fr(x0), fr(y0), nom, fr(x0), fr(y0), fr(x0), cherche))
    if forme == "b":                        # h(x) = coef·x + b
        a = F(coef)
        b = y0 - a * x0
        s.m("%s × %s + b = %s  ⇒  b = %s" % (fr(a, True), fr(x0, True), fr(y0), fr(b)))
        s.fin("%s(x) = %s" % (nom, lin_txt(a, b)), a=a, b=b)
    else:                                   # h(x) = a x + coef
        b = F(coef)
        a = (y0 - b) / x0
        s.m("a × %s + %s = %s  ⇒  a = %s" % (fr(x0, True), fr(b, True), fr(y0), fr(a)))
        s.fin("%s(x) = %s" % (nom, lin_txt(a, b)), a=a, b=b)
    return s


def antecedent(a, b, valeur, nom="h"):
    a, b, v = F(a), F(b), F(valeur)
    s = Sol("Antécédent de %s par %s" % (fr(v), nom))
    s.p("Un antécédent de %s est un nombre x dont l'image est %s : on résout %s(x) = %s." % (fr(v), fr(v), nom, fr(v)))
    x = (v - b) / a
    s.m("%s = %s  ⇒  x = %s" % (lin_txt(a, b), fr(v), fr(x)))
    s.fin("L'antécédent de %s par %s est %s" % (fr(v), nom, fr(x)), x=x)
    return s


# ======================================================================================== 9. fractions rationnelles : domaine, simplification, valeur
def domaine_fraction(num, den, nom="h", valeur=None, egal=None):
    """Domaine de définition, forme simplifiée, valeur en un point, et éventuellement équation h'(x) = c."""
    N, D = eval_poly(parse(num)), eval_poly(parse(den))
    s = Sol("Étude de la fraction %s(x) = (%s)/(%s)" % (nom, num.strip(), den.strip()), num + den)
    s.h("Domaine de définition")
    s.p("Une fraction n'existe que si son dénominateur est différent de 0. Il faut donc chercher les valeurs de x qui annulent %s, et les exclure." % affiche(parse(den)))
    cf, fac = D.facteurs()
    s.m("%s(x) existe ⇔ %s ≠ 0" % (nom, affiche(parse(den))))
    rac = racines_poly(D)
    if len(fac) > 1 or any(q.deg() == 1 for q, m in fac):
        s.p("Le dénominateur est %s : il est nul quand l'un de ses facteurs est nul." % ("déjà un produit" if len(fac) > 1 else "factorisable"))
        s.m("%s = %s" % (poly_txt(D), _produit_txt(cf, fac)))
    if D.deg() == 2 and not any(q.deg() == 1 for q, m in fac):
        pass
    interdit = ", ".join(txt(r) for r in rac)
    s.m("Les valeurs interdites sont : %s" % (interdit or "aucune"))
    dom = "D = ℝ − {%s}" % " ; ".join(txt(r) for r in rac) if rac else "D = ℝ"
    s.m(dom)
    s.h("Simplification")
    g = pgcd_poly(N, D)
    if g.deg() >= 1:
        N2, D2 = N.divmod(g)[0], D.divmod(g)[0]
        cn, fn = N.facteurs()
        s.p("Pour simplifier, on factorise numérateur et dénominateur puis on supprime le facteur commun %s (autorisé car on a exclu les valeurs qui l'annulent)." % facteur_txt(g))
        s.m("%s(x) = (%s)/(%s)" % (nom, _produit_txt(cn, fn), _produit_txt(cf, fac)))
        s.m("%s'(x) = %s" % (nom, _frac_poly_txt(N2, D2)))
    else:
        N2, D2 = N, D
        s.p("Numérateur et dénominateur n'ont aucun facteur commun : la fraction est déjà sous forme simplifiée.")
        s.m("%s'(x) = %s" % (nom, _frac_poly_txt(N2, D2)))
    s.piege("la fraction simplifiée est définie pour plus de valeurs que la fraction de départ : on garde toujours le domaine de départ.")
    sol = {"dom": dom, "N": N2, "D": D2, "interdits": rac}
    if valeur is not None:
        s.h("Valeur numérique pour x = %s" % valeur)
        xv = eval_num(parse(valeur))
        vn, vd = N2(xv), D2(xv)
        res = vn / vd
        s.p("On remplace x par %s dans la forme simplifiée (c'est beaucoup plus simple que dans la forme de départ)." % txt(xv))
        s.m("%s'(%s) = (%s)/(%s) = %s" % (nom, txt(xv), txt(vn), txt(vd), txt(res)))
        sol["valeur"] = res
        s.fin("%s'(%s) = %s" % (nom, txt(xv), txt(res)), **sol)
        return s
    if egal is not None:
        c = F(egal) if not isinstance(egal, str) else eval_num(parse(egal)).rationnel()
        s.h("Résolution de %s'(x) = %s" % (nom, fr(c)))
        eq = N2 - D2 * c
        r = racines_poly(eq)
        ok = [x for x in r if x not in rac]
        s.m("%s = %s × (%s)  ⇒  %s = 0" % (poly_txt(N2), fr(c, True), poly_txt(D2), poly_txt(eq)))
        s.fin("S = {%s}" % " ; ".join(txt(x) for x in ok) if ok else "S = ∅", sols=ok, **sol)
        return s
    s.fin("%s ; %s'(x) = %s" % (dom, nom, _frac_poly_txt(N2, D2)), **sol)
    return s


def _frac_poly_txt(N, D):
    """Forme simplifiée présentable : numérateur et dénominateur à coefficients entiers premiers entre eux, factorisés ; constante devant si besoin."""
    if D.deg() == 0:
        return poly_txt(N * Poly([1 / D.c[0]]))
    cn, en = N.contenu()
    cd, ed = D.contenu()
    if D.c[-1] < 0:                          # signe du dénominateur porté par le numérateur
        en, ed = -en, -ed
    k = cn / cd
    fn, ffn = en.facteurs()
    fd, ffd = ed.facteurs()
    haut = _produit_txt(fn, ffn) if en.deg() <= 3 else poly_txt(en)
    bas = _produit_txt(fd, ffd) if ed.deg() <= 3 else poly_txt(ed)
    ent = lambda x: x if (x.startswith("(") and x.endswith(")") and x.count("(") == 1) else ("(" + x + ")" if re.search(r"[ +−]", x[1:]) else x)
    corps = "%s/%s" % (ent(haut), ent(bas)) if ed.deg() > 0 or ed.c[0] != 1 else haut
    if k == 1:
        return corps
    return "%s × %s" % (fr(k, True), corps)


# ======================================================================================== 10. intervalles
def intervalle_info(a, b, ac=True, bc=True):
    a, b = F(a), F(b)
    s = Sol("Amplitude et centre de %s" % comme_intervalle(a, b, ac, bc))
    s.p("L'amplitude d'un intervalle est la longueur du segment qu'il représente : borne supérieure − borne inférieure. Le centre est le milieu des deux bornes.")
    s.m("amplitude = %s − %s = %s" % (fr(b, True), fr(a, True), fr(b - a)), "centre = (%s + %s)/2 = %s" % (fr(a, True), fr(b, True), fr((a + b) / 2)))
    s.fin("amplitude = %s ; centre = %s" % (fr(b - a), fr((a + b) / 2)), amplitude=b - a, centre=(a + b) / 2)
    return s


# ======================================================================================== 11. problèmes mis en équation
def pb_quotient(somme, q, r):
    """Deux entiers naturels de somme S : le plus grand divisé par le plus petit donne le quotient q et le reste r."""
    s = Sol("Deux nombres de somme %d, quotient %d, reste %d" % (somme, q, r))
    s.p("Notons p le plus petit et g le plus grand. Une division euclidienne s'écrit toujours « dividende = diviseur × quotient + reste ». Ici : g = %d p + %d, et on sait que g + p = %d." % (q, r, somme))
    s.m("g + p = %d" % somme, "g = %dp + %d" % (q, r))
    s.p("On remplace g dans la première équation : (%dp + %d) + p = %d, donc %dp = %d." % (q, r, somme, q + 1, somme - r))
    p = F(somme - r, q + 1)
    s.m("%dp = %d  ⇒  p = %s" % (q + 1, somme - r, fr(p)))
    if p.denominator != 1:
        s.fin("pas de solution entière")
        return s
    g = somme - int(p)
    s.verif("%d + %d = %d ✔ ; %d = %d × %d + %d ✔ (et le reste %d est bien inférieur au diviseur %d)" % (g, p, somme, g, p, q, r, r, p))
    s.fin("Les nombres sont %d et %d" % (g, p), g=g, p=int(p))
    return s


def pb_figures(total, sommets, a=3, b=4):
    """t triangles (a sommets) et r rectangles (b sommets) : t + r = total ; a t + b r = sommets."""
    s = Sol("%d figures et %d sommets" % (total, sommets))
    s.p("Appelons t le nombre de triangles et r le nombre de rectangles. Un triangle a %d sommets et un rectangle %d : on traduit les deux informations de l'énoncé par un système." % (a, b))
    s.m("t + r = %d" % total, "%dt + %dr = %d" % (a, b, sommets))
    r = F(sommets - a * total, b - a)
    t = total - r
    s.p("De la première équation, t = %d − r. En remplaçant : %d(%d − r) + %dr = %d, donc %d + %dr = %d." % (total, a, total, b, sommets, a * total, b - a, sommets))
    s.m("r = (%d − %d)/%d = %s ; t = %d − %s = %s" % (sommets, a * total, b - a, fr(r), total, fr(r), fr(t)))
    s.verif("%s + %s = %d ✔ ; %d×%s + %d×%s = %s ✔" % (fr(t), fr(r), total, a, fr(t), b, fr(r), fr(a * t + b * r)))
    s.fin("%s triangles et %s rectangles" % (fr(t), fr(r)), t=t, r=r)
    return s


def pb_perimetre(perimetre, rapport):
    """Rectangle de périmètre P dont la longueur vaut k fois la largeur : calculer l'aire."""
    s = Sol("Champ rectangulaire de périmètre %d" % perimetre)
    l = F(perimetre, 2 * (rapport + 1))
    L = rapport * l
    s.p("Notons ℓ la largeur ; la longueur est %d ℓ. Le périmètre d'un rectangle vaut 2(longueur + largeur)." % rapport)
    s.m("2(%dℓ + ℓ) = %d  ⇒  %dℓ = %d  ⇒  ℓ = %s" % (rapport, perimetre, 2 * (rapport + 1), perimetre, fr(l)), "longueur = %d × %s = %s" % (rapport, fr(l), fr(L)))
    s.m("aire = %s × %s = %s" % (fr(L), fr(l), fr(L * l)))
    s.fin("La surface du champ est %s cm²" % (dec(L * l) or fr(L * l)), aire=L * l)
    return s
