# -*- coding: utf-8 -*-
"""
bv_core.py — noyau des banques de VARIANTES (une variante = un type de question précis d'un chapitre).
Une variante : fn(r, p) -> (enonce, bonne_reponse, [faux], explication)   (tout en LaTeX, réponses CALCULÉES)
   r = générateur aléatoire (r.fd = facteur de difficulté), p = paramètre de la variante (sert à la distinguer).
REG[clé] = liste de (id, titre, fn, p) ; clé = "classe|chapitre" (collège / lycée) ou "module" (université).
"""
import math
import random
from fractions import Fraction

REG = {}


class R(random.Random):
    fd = 1


def M(s):
    return "$" + str(s) + "$"


def fmt(x):
    """nombre -> texte LaTeX (virgule décimale française)."""
    if isinstance(x, Fraction):
        if x.denominator == 1:
            return str(x.numerator)
        return ("-" if x < 0 else "") + r"\frac{%d}{%d}" % (abs(x.numerator), x.denominator)
    if isinstance(x, float):
        x = round(x, 6)
        if x == int(x):
            return str(int(x))
        return ("%.6f" % x).rstrip("0").rstrip(".").replace(".", "{,}")
    return str(x)


def add(cle, titre, fn, params=(None,)):
    L = REG.setdefault(cle, [])
    for i, p in enumerate(params):
        L.append(("%s#%d" % (titre, i), titre, fn, p))


def pour(classes, chap, titre, fn, params=(None,)):
    for c in classes:
        add("%s|%s" % (c, chap), titre, fn, params)


# ------------------------------------------------------------------ constructeurs de réponses
def _voisins(a, neg=False):
    if isinstance(a, Fraction):
        n, d = a.numerator, a.denominator
        c = [Fraction(n + 1, d), Fraction(n - 1, d), Fraction(n, d + 1), Fraction(n, max(1, d - 1)), Fraction(d, n) if n else Fraction(1, d),
             -a, Fraction(n * 2, d), Fraction(n, d * 2), Fraction(n + d, d), Fraction(n + 2, d + 2)]
    elif isinstance(a, float) and a != int(a):
        k = max(1, len(("%g" % a).split(".")[-1]))
        c = [a + 1, a - 1, a * 10, a / 10, a * 2, a / 2, -a, a + 0.5, a - 0.5, a + 0.1, a - 0.1, a * 3]
        c = [round(x, k + 1) for x in c]
    else:
        a = int(a)
        c = [a + 1, a - 1, a + 2, a - 2, 2 * a, a // 2 if a % 2 == 0 else a + 3, a + 10, a - 10, a * 10, a + 5, a - 5, a * 3, a + 100] + ([-a] if (neg or a < 0) else [])
        if not neg and a > 0:
            c = [x for x in c if x >= 0]
    out = []
    for x in c:
        if x != a and x not in out:
            out.append(x)
    return out


def _unite(unit):
    if not unit:
        return ""
    if unit == "°":
        return r"^\circ"
    if unit == "%":
        return r"\,\%"
    if unit == "°C":
        return r"\ ^\circ\text{C}"
    return r"\ \text{%s}" % unit


def _nettoie(s):
    return s.replace("+ -", "- ").replace("- -", "+ ").replace("+-", "-")


def N(r, e, a, exp, unit="", faux=None, neg=False):
    """Réponse numérique (int / float / Fraction) ; faux choix calculés automatiquement."""
    u = _unite(unit)
    cor = M(fmt(a) + u)
    cand = list(faux or []) + _voisins(a, neg)
    opts, vus = [], {cor}
    for x in cand:
        s = M(fmt(x) + u)
        if s not in vus:
            vus.add(s)
            opts.append(s)
    tete = opts[:len(faux or [])]
    reste = opts[len(faux or []):]
    r.shuffle(reste)
    return _nettoie(e), cor, (tete + reste)[:3], _nettoie(exp)


def T(r, e, cor, faux, exp):
    """Réponse texte (ou déjà en LaTeX)."""
    cor = _nettoie(cor)
    f = [_nettoie(x) for x in dict.fromkeys(faux) if _nettoie(x) != cor]
    return _nettoie(e), cor, f[:3], _nettoie(exp)


def YN(r, e, vrai, exp):
    return e, ("Oui" if vrai else "Non"), ["Non" if vrai else "Oui"], exp


def ri(r, a, b):
    return r.randint(a, b)


def pgcd(a, b):
    return math.gcd(a, b)


def ppcm(a, b):
    return a * b // math.gcd(a, b)


def premier(n):
    return n > 1 and all(n % i for i in range(2, int(n ** .5) + 1))


def sgn(x, first=False):
    """+ 3 / - 3 pour écrire une somme."""
    return ("" if first and x > 0 else ("+ " if x > 0 else "- ")) + str(abs(x)) if first else (("+ " if x > 0 else "- ") + str(abs(x)))


def terme(c, v="x", first=False):
    """coefficient c devant v : ' + 3x', ' - x', ..."""
    if c == 0:
        return ""
    a = abs(c)
    corps = ("" if a == 1 else str(a)) + v if v else str(a)
    if first:
        return ("-" if c < 0 else "") + corps
    return (" + " if c > 0 else " - ") + corps


def lin(a, b, v="x"):
    """a v + b  (a != 0)"""
    return (terme(a, v, True) + terme(b, "")).strip()


# ------------------------------------------------------------------ accès
def cles():
    return list(REG)


def nb_variantes(cle):
    return len(REG.get(cle, []))


def tirer(cle, r, idx=None, fd=1):
    """Fabrique une question depuis la variante `idx` (ou au hasard). Renvoie (id, titre, tuple)."""
    L = REG[cle]
    vid, titre, fn, p = L[idx if idx is not None else r.randrange(len(L))]
    r.fd = fd
    return vid, titre, fn(r, p)


def paliers(fn):
    """Variante à paliers de difficulté : le paramètre est (p, palier) ; palier t -> fd + t."""
    def g(r, pt):
        p, t = pt
        old = r.fd
        r.fd = old + min(t, 3)
        try:
            return fn(r, p)
        finally:
            r.fd = old
    g.__name__ = fn.__name__
    return g


def grille(params, n=2):
    return [(p, t) for t in range(n) for p in params]
