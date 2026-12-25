# -*- coding: utf-8 -*-
"""
bepc_alg.py — noyau mathématique EXACT du correcteur BEPC (aucune dépendance : fractions + entiers Python, fonctionne sur le téléphone).

  Num   : nombre de la forme  q0 + q1·√m1 + q2·√m2 …  (q rationnels, m sans carré) — assez pour tout le programme du BEPC
  Poly  : polynôme à coefficients rationnels (division euclidienne, pgcd, racines rationnelles, factorisation)
  parse : texte « (2x−3)² − (x+1)² » -> arbre ; accepte x, ×, ÷, /, ^, ², √, multiplication implicite, virgule décimale, symboles mathématiques Unicode
  affichage en français : « −3/4 », « 2 + 3√5 », « x² − 2x + 1 »
"""
import math
import re
import unicodedata
from fractions import Fraction as F

SUP = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9", "⁻": "-", "⁺": "+"}
SUP_INV = {v: k for k, v in SUP.items()}
MOINS = "−"


def sup(n):
    return "".join(SUP_INV.get(c, c) for c in str(n).replace("-", "-"))


def sans_carre(n):
    """n = k²·m avec m sans facteur carré -> (k, m)."""
    k, m, f = 1, n, 2
    while f * f <= m:
        while m % (f * f) == 0:
            m //= f * f
            k *= f
        f += 1
    return k, m


def pgcd(a, b):
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def decomposer(n):
    out, f = [], 2
    while f * f <= n:
        while n % f == 0:
            out.append(f)
            n //= f
        f += 1
    if n > 1:
        out.append(n)
    return out


def fr(q, parenthese=False):
    """Fraction -> texte français."""
    q = F(q)
    s = (MOINS if q < 0 else "") + (str(abs(q.numerator)) if q.denominator == 1 else "%d/%d" % (abs(q.numerator), q.denominator))
    return "(" + s + ")" if parenthese and (q < 0 or q.denominator != 1) else s


def dec(q, max_chiffres=8):
    """Écriture décimale d'un rationnel si elle est finie (sinon None)."""
    q = F(q)
    d = q.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if d != 1:
        return None
    s = ("%." + str(max_chiffres) + "f") % float(abs(q))
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return (MOINS if q < 0 else "") + s.replace(".", ",")


class Num:
    """q0 + Σ qi·√mi  (mi entiers sans carré > 1)."""
    __slots__ = ("t",)

    def __init__(self, t=None):
        self.t = {m: F(c) for m, c in (t or {}).items() if c != 0}

    @staticmethod
    def rat(q):
        return Num({1: F(q)}) if q != 0 else Num()

    @staticmethod
    def racine(n):
        """√n pour un entier n >= 0."""
        k, m = sans_carre(n)
        return Num({m: F(k)}) if k else Num()

    def __add__(s, o):
        o = to_num(o)
        r = dict(s.t)
        for m, c in o.t.items():
            r[m] = r.get(m, 0) + c
        return Num(r)

    __radd__ = __add__

    def __neg__(s):
        return Num({m: -c for m, c in s.t.items()})

    def __sub__(s, o):
        return s + (-to_num(o))

    def __rsub__(s, o):
        return to_num(o) - s

    def __mul__(s, o):
        o = to_num(o)
        r = {}
        for m1, c1 in s.t.items():
            for m2, c2 in o.t.items():
                k, m = sans_carre(m1 * m2)
                r[m] = r.get(m, 0) + c1 * c2 * k
        return Num(r)

    __rmul__ = __mul__

    def inv(s):
        if not s.t:
            raise ZeroDivisionError("division par 0")
        if list(s.t) == [1]:
            return Num.rat(1 / s.t[1])
        irr = [m for m in s.t if m != 1]
        if len(irr) == 1:                                    # a + b√m  ->  (a − b√m)/(a² − m b²)
            m = irr[0]
            a, b = s.t.get(1, F(0)), s.t[m]
            den = a * a - m * b * b
            if den == 0:
                raise ZeroDivisionError("division par 0")
            return Num({1: a / den, m: -b / den})
        raise ValueError("inverse trop compliqué")

    def __truediv__(s, o):
        return s * to_num(o).inv()

    def __rtruediv__(s, o):
        return to_num(o) * s.inv()

    def __pow__(s, k):
        if k < 0:
            return s.inv() ** (-k)
        r = Num.rat(1)
        for _ in range(k):
            r = r * s
        return r

    def __eq__(s, o):
        if isinstance(o, float) and (o == math.inf or o == -math.inf):
            return False
        try:
            return s.t == to_num(o).t
        except (OverflowError, ValueError, TypeError):
            return False

    def __hash__(s):
        return hash(tuple(sorted(s.t.items())))

    def est_rationnel(s):
        return all(m == 1 for m in s.t)

    def rationnel(s):
        return s.t.get(1, F(0))

    def __float__(s):
        return float(sum((float(c) * math.sqrt(m) for m, c in s.t.items()), 0.0))

    def signe(s):
        v = float(s)
        return 0 if abs(v) < 1e-12 and not s.t else (1 if v > 0 else -1)

    def __repr__(s):
        return txt(s)


def to_num(x):
    return x if isinstance(x, Num) else Num.rat(x)


def txt(n):
    """Num -> « 3 − 2√5 »."""
    n = to_num(n)
    if not n.t:
        return "0"
    morceaux = []
    for m in sorted(n.t, key=lambda m: (m != 1, m)):
        c = n.t[m]
        if m == 1:
            morceaux.append((c < 0, fr(abs(c))))
        else:
            a = abs(c)
            coef = "" if a == 1 else (fr(a) if a.denominator == 1 else "(" + fr(a) + ")")
            morceaux.append((c < 0, coef + "√" + str(m)))
    s = ""
    for i, (neg, t_) in enumerate(morceaux):
        s += (MOINS + t_) if i == 0 and neg else (t_ if i == 0 else (" − " if neg else " + ") + t_)
    return s


def txt_facteur(n):
    """Num entre parenthèses si c'est une somme ou un négatif (pour l'insérer dans un produit)."""
    s = txt(n)
    return "(" + s + ")" if (len(to_num(n).t) > 1 or float(to_num(n)) < 0) else s


# ======================================================================================== polynômes
class Poly:
    """Σ ai x^i, coefficients rationnels, c[0] = terme constant."""
    __slots__ = ("c",)

    def __init__(self, c=None):
        c = [F(x) for x in (c or [])]
        while c and c[-1] == 0:
            c.pop()
        self.c = c

    @staticmethod
    def x():
        return Poly([0, 1])

    @staticmethod
    def const(a):
        return Poly([a])

    def deg(s):
        return len(s.c) - 1

    def est_nul(s):
        return not s.c

    def __add__(s, o):
        o = to_poly(o)
        n = max(len(s.c), len(o.c))
        return Poly([(s.c[i] if i < len(s.c) else 0) + (o.c[i] if i < len(o.c) else 0) for i in range(n)])

    __radd__ = __add__

    def __neg__(s):
        return Poly([-a for a in s.c])

    def __sub__(s, o):
        return s + (-to_poly(o))

    def __rsub__(s, o):
        return to_poly(o) - s

    def __mul__(s, o):
        o = to_poly(o)
        if not s.c or not o.c:
            return Poly()
        r = [F(0)] * (len(s.c) + len(o.c) - 1)
        for i, a in enumerate(s.c):
            for j, b in enumerate(o.c):
                r[i + j] += a * b
        return Poly(r)

    __rmul__ = __mul__

    def __pow__(s, k):
        r = Poly([1])
        for _ in range(k):
            r = r * s
        return r

    def divmod(s, o):
        o = to_poly(o)
        if not o.c:
            raise ZeroDivisionError("division par le polynôme nul")
        q, r = [F(0)] * max(0, len(s.c) - len(o.c) + 1), list(s.c)
        while len(r) >= len(o.c) and r:
            k = len(r) - len(o.c)
            f = r[-1] / o.c[-1]
            q[k] = f
            for i, b in enumerate(o.c):
                r[i + k] -= f * b
            while r and r[-1] == 0:
                r.pop()
        return Poly(q), Poly(r)

    def __eq__(s, o):
        return s.c == to_poly(o).c

    def __hash__(s):
        return hash(tuple(s.c))

    def __call__(s, x):
        if isinstance(x, (int, F)):
            r = F(0)
            for a in reversed(s.c):
                r = r * x + a
            return r
        r = Num()
        for a in reversed(s.c):
            r = r * x + Num.rat(a)
        return r

    def float_(s, x):
        r = 0.0
        for a in reversed(s.c):
            r = r * x + float(a)
        return r

    def derivee(s):
        return Poly([i * a for i, a in enumerate(s.c)][1:])

    def monique(s):
        return Poly([a / s.c[-1] for a in s.c]) if s.c else s

    def contenu(s):
        """(contenu rationnel positif, polynôme à coefficients entiers premiers entre eux, signe du coeff. dominant conservé)."""
        if not s.c:
            return F(0), s
        den = 1
        for a in s.c:
            den = den * a.denominator // pgcd(den, a.denominator)
        ent = [int(a * den) for a in s.c]
        g = 0
        for a in ent:
            g = pgcd(g, a)
        return F(g, den), Poly([F(a, g) for a in ent])

    def racines_rationnelles(s):
        """Racines rationnelles distinctes (théorème des racines rationnelles)."""
        if not s.c:
            return []
        p = s
        res = []
        # racine 0
        k = 0
        while p.c and p.c[0] == 0:
            p = Poly(p.c[1:])
            k += 1
        if k:
            res.append(F(0))
        _, e = p.contenu()
        if e.deg() < 1:
            return res
        a0, an = int(abs(e.c[0])), int(abs(e.c[-1]))
        divs = lambda n: [d for d in range(1, n + 1) if n % d == 0] if n <= 20000 else []
        for pn in divs(a0):
            for qn in divs(an):
                for sg in (1, -1):
                    r = F(sg * pn, qn)
                    if e(r) == 0 and r not in res:
                        res.append(r)
        return sorted(res)

    def facteurs(s):
        """Factorisation sur Q : (coefficient, [(polynôme irréductible, multiplicité)])."""
        if not s.c:
            return F(0), []
        coef = s.c[-1]
        p = s.monique()
        out = []
        for r in p.racines_rationnelles():
            m = 0
            lin = Poly([-r, 1])
            while True:
                q, rem = p.divmod(lin)
                if rem.c or p.deg() < 1:
                    break
                p = q
                m += 1
            if m:
                out.append((lin, m))
        if p.deg() >= 1:
            out.append((p, 1))
        # factoriser les linéaires à coefficients entiers : (x − p/q) -> (q x − p)
        return coef, out

    def __repr__(s):
        return poly_txt(s)


def to_poly(x):
    return x if isinstance(x, Poly) else Poly([x])


def pgcd_poly(a, b):
    a, b = to_poly(a), to_poly(b)
    while b.c:
        a, b = b, a.divmod(b)[1]
    return a.monique()


def terme_txt(a, k, v="x", premier=True):
    """Un monôme a·x^k avec son signe (« + 3x² », « − x », « 5 »)."""
    a = F(a)
    neg = a < 0
    a = abs(a)
    if k == 0:
        corps = fr(a)
    else:
        coef = "" if a == 1 else (fr(a) if a.denominator == 1 else "(" + fr(a) + ")")
        corps = coef + v + (sup(k) if k > 1 else "")
    if premier:
        return (MOINS if neg else "") + corps
    return (" − " if neg else " + ") + corps


def poly_txt(p, v="x"):
    p = to_poly(p)
    if not p.c:
        return "0"
    s, prem = "", True
    for k in range(len(p.c) - 1, -1, -1):
        if p.c[k] != 0:
            s += terme_txt(p.c[k], k, v, prem)
            prem = False
    return s


def lin_txt(a, b, v="x"):
    """ax + b écrit proprement."""
    return poly_txt(Poly([b, a]), v)


def facteur_txt(p):
    """Facteur (ax + b) à coefficients entiers, entre parenthèses ; ex. (2x − 3)."""
    c, e = p.contenu()
    if p.c and p.c[-1] < 0:
        e = -e
    return "(" + poly_txt(e) + ")"


# ======================================================================================== analyse syntaxique
def preparer(s):
    """Texte collé d'un PDF : exposants Unicode (², ⁻¹…) convertis EN PREMIER (NFKC les transformerait en chiffres ordinaires : (x−4)² deviendrait (x−4)2),
    puis lettres mathématiques (𝒙 → x, 𝟐 → 2)."""
    s = re.sub(r"([⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+)", lambda m: "^(" + "".join(SUP[c] for c in m.group(1)) + ")", str(s))
    return unicodedata.normalize("NFKC", s)


def normaliser(s):
    s = str(s)
    # exposants Unicode (², ⁻¹, ³ …) -> ^(n) AVANT la normalisation NFKC (qui les transformerait en chiffres ordinaires)
    s = re.sub(r"([⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+)", lambda m: "^(" + "".join(SUP[c] for c in m.group(1)) + ")", s)
    s = unicodedata.normalize("NFKC", s)               # 𝒙 -> x, 𝟐 -> 2, ﬁ -> fi …
    rem = {"−": "-", "–": "-", "—": "-", "×": "*", "·": "*", "⋅": "*", ":": "÷", "∶": "÷", "‑": "-", "’": "'", "θ": "t"}
    s = "".join(rem.get(c, c) for c in s)
    s = re.sub(r"(\d)\s+(\d{3})(?!\d)", r"\1\2", s)               # « 1 000 » -> 1000
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)                          # virgule décimale
    return s.replace("**", "^")


TOK = re.compile(r"\s*(\d+\.?\d*|[a-zA-Z]|√|\^|\+|-|\*|÷|/|\(|\)|\[|\])")


def tokens(s):
    s = normaliser(s)
    out, i = [], 0
    while i < len(s):
        m = TOK.match(s, i)
        if not m:
            if s[i].isspace():
                i += 1
                continue
            raise ValueError("caractère inattendu : « %s »" % s[i])
        t = m.group(1)
        i = m.end()
        if t == "[":
            t = "("
        if t == "]":
            t = ")"
        out.append(t)
    # « sqrt », « racine » : suites de lettres -> √ ; « pi » -> π
    res, j = [], 0
    while j < len(out):
        if out[j:j + 4] == ["s", "q", "r", "t"]:
            res.append("√")
            j += 4
        elif out[j:j + 2] == ["p", "i"]:
            res.append("π")
            j += 2
        else:
            res.append(out[j])
            j += 1
    return res


class Parseur:
    """expr := terme (('+'|'-') terme)* ; terme := facteur (('*'|'/'|implicite) facteur)* ; facteur := ('-'|'+') facteur | puissance ;
       puissance := atome ('^' exposant)? ; atome := nombre | variable | '(' expr ')' | '√' atome"""

    def __init__(s, texte, variables="x"):
        s.tk = tokens(texte)
        s.i = 0
        s.vars = variables

    def vu(s):
        return s.tk[s.i] if s.i < len(s.tk) else None

    def prendre(s):
        t = s.vu()
        s.i += 1
        return t

    def analyser(s):
        a = s.expr()
        if s.vu() is not None:
            raise ValueError("expression incomplète vers « %s »" % s.vu())
        return a

    def expr(s):
        a = s.terme()
        while s.vu() in ("+", "-"):
            op = s.prendre()
            b = s.terme()
            a = ("add" if op == "+" else "sub", a, b)
        return a

    def commence_facteur(s):
        t = s.vu()
        return t is not None and (t == "(" or t == "√" or t == "π" or re.match(r"\d", t) or (len(t) == 1 and t.isalpha() and t in s.vars))

    def barre(s):
        """a/b : barre de fraction, plus prioritaire que × et ÷  (« 14/15 ÷ 7/25 » = (14/15) ÷ (7/25))."""
        a = s.facteur()
        while s.vu() == "/":
            s.prendre()
            a = ("div", a, s.facteur())
        return a

    def terme(s):
        a = s.barre()
        while True:
            t = s.vu()
            if t in ("*", "÷"):
                s.prendre()
                b = s.barre()
                a = ("mul" if t == "*" else "ediv", a, b)
            elif s.commence_facteur():
                a = ("mul", a, s.barre())                 # multiplication implicite : 2x, (x+1)(x-2), 3√5
            else:
                return a

    def facteur(s):
        t = s.vu()
        if t == "-":
            s.prendre()
            return ("neg", s.facteur())
        if t == "+":
            s.prendre()
            return s.facteur()
        return s.puissance()

    def puissance(s):
        a = s.atome()
        if s.vu() == "^":
            s.prendre()
            if s.vu() == "(" or s.vu() == "-":
                neg = False
                if s.vu() == "-":
                    s.prendre()
                    neg = True
                if s.vu() == "(":
                    s.prendre()
                    if s.vu() == "-":
                        s.prendre()
                        neg = not neg
                    n = int(s.prendre())
                    if s.prendre() != ")":
                        raise ValueError("exposant mal parenthésé")
                else:
                    n = int(s.prendre())
            else:
                n = int(s.prendre())
                neg = False
            a = ("pow", a, -n if neg else n)
        return a

    def atome(s):
        t = s.prendre()
        if t is None:
            raise ValueError("expression incomplète")
        if t == "(":
            a = s.expr()
            if s.prendre() != ")":
                raise ValueError("parenthèse non fermée")
            return a
        if t == "√":
            return ("sqrt", s.atome_racine())
        if t == "π":
            return ("pi",)
        if re.match(r"\d", t):
            return ("dec", F(t), t) if "." in t else ("num", F(t))
        if len(t) == 1 and t.isalpha():
            if t in s.vars:
                return ("var", t)
            raise ValueError("lettre inconnue « %s »" % t)
        raise ValueError("symbole inattendu « %s »" % t)

    def atome_racine(s):
        if s.vu() == "(":
            s.prendre()
            a = s.expr()
            if s.prendre() != ")":
                raise ValueError("parenthèse non fermée")
            return a
        return s.puissance_sans_racine()

    def puissance_sans_racine(s):
        t = s.prendre()
        if t is not None and re.match(r"\d", t):
            return ("num", F(t))
        raise ValueError("√ attend un nombre ou une parenthèse")


def parse(texte, variables="x"):
    return Parseur(texte, variables).analyser()


def eval_num(a, x=None):
    """Arbre -> Num exact (x éventuel : Num ou Fraction)."""
    t = a[0]
    if t in ("num", "dec"):
        return Num.rat(a[1])
    if t == "var":
        if x is None:
            raise ValueError("la variable x n'a pas de valeur")
        return to_num(x)
    if t == "neg":
        return -eval_num(a[1], x)
    if t == "add":
        return eval_num(a[1], x) + eval_num(a[2], x)
    if t == "sub":
        return eval_num(a[1], x) - eval_num(a[2], x)
    if t == "mul":
        return eval_num(a[1], x) * eval_num(a[2], x)
    if t in ("div", "ediv"):
        return eval_num(a[1], x) / eval_num(a[2], x)
    if t == "pow":
        return eval_num(a[1], x) ** a[2]
    if t == "sqrt":
        v = eval_num(a[1], x)
        if not v.est_rationnel() or v.rationnel() < 0:
            raise ValueError("racine d'une expression non rationnelle")
        q = v.rationnel()
        if q.denominator == 1:
            return Num.racine(int(q))
        return Num.racine(q.numerator * q.denominator) / Num.rat(q.denominator)      # √(p/q) = √(pq)/q
    raise ValueError("expression non numérique")


def eval_poly(a):
    """Arbre -> Poly (puissances positives, division par un nombre seulement)."""
    t = a[0]
    if t in ("num", "dec"):
        return Poly([a[1]])
    if t == "var":
        return Poly.x()
    if t == "neg":
        return -eval_poly(a[1])
    if t == "add":
        return eval_poly(a[1]) + eval_poly(a[2])
    if t == "sub":
        return eval_poly(a[1]) - eval_poly(a[2])
    if t == "mul":
        return eval_poly(a[1]) * eval_poly(a[2])
    if t in ("div", "ediv"):
        d = eval_poly(a[2])
        if d.deg() != 0:
            raise ValueError("division par une expression en x")
        return eval_poly(a[1]) * Poly([1 / d.c[0]])
    if t == "pow":
        if a[2] < 0:
            raise ValueError("exposant négatif")
        return eval_poly(a[1]) ** a[2]
    raise ValueError("expression non polynomiale")


def contient_var(a):
    return a[0] == "var" or any(isinstance(b, tuple) and contient_var(b) for b in a[1:])


def est_valeur(n):
    """Nombre « fini » (entier, décimal, fraction a/b, opposé de ceux-ci) : plus rien à calculer dessus."""
    t = n[0]
    if t in ("num", "dec", "pi"):
        return True
    if t == "neg":
        return est_valeur(n[1])
    if t == "div":
        return n[1][0] in ("num", "dec") and n[2][0] in ("num", "dec") and n[1][1].denominator == 1 and n[2][1].denominator == 1
    return False


def affiche(a, parent=0):
    """Arbre -> texte lisible, parenthèses minimales. Priorités : + − : 1 ; × ÷ : 2 ; signe − : 3 ; puissance : 4 ; atome : 5."""
    t = a[0]
    if t == "dec":
        return a[2].replace(".", ",")
    if t == "num":
        q = a[1]
        return str(q.numerator) if q.denominator == 1 else "%d/%d" % (q.numerator, q.denominator)
    if t == "var":
        return a[1]
    if t == "pi":
        return "π"
    if t == "sqrt":
        return "√" + (affiche(a[1], 5) if a[1][0] in ("num", "var") and not (a[1][0] == "num" and a[1][1].denominator != 1) else "(" + affiche(a[1]) + ")")
    if t == "neg":
        s = MOINS + affiche(a[1], 3)
        return "(" + s + ")" if parent >= 2 else s
    if t == "pow":
        b = a[1]
        base = affiche(b, 5) if (b[0] in ("var", "sqrt", "pi", "dec") or (b[0] == "num" and b[1].denominator == 1 and b[1] >= 0)) else "(" + affiche(b) + ")"
        return base + (sup(a[2]) if -10 < a[2] < 10 else "^(" + str(a[2]).replace("-", MOINS) + ")")
    if t in ("add", "sub"):
        s = affiche(a[1], 1) + (" + " if t == "add" else " − ") + affiche(a[2], 2)
        return "(" + s + ")" if parent > 1 else s
    if t in ("div", "ediv"):
        g, d = a[1], a[2]
        if t == "div" and g[0] in ("num", "var", "sqrt") and d[0] in ("num", "var", "sqrt") and not (g[0] == "num" and g[1].denominator != 1) and not (d[0] == "num" and d[1].denominator != 1):
            s = affiche(g, 5) + "/" + affiche(d, 5)
            return "(" + s + ")" if parent >= 3 else s
        if t == "div":
            s = affiche(g, 3) + "/" + affiche(d, 5 if d[0] in ("num", "var") else 0)
            s = affiche(g, 3 if g[0] not in ("add", "sub") else 0) + "/" + ("(" + affiche(d) + ")" if d[0] not in ("num", "var") else affiche(d))
            if g[0] in ("add", "sub"):
                s = "(" + affiche(g) + ")" + s[len(affiche(g, 0)) :] if False else "(" + affiche(g) + ")/" + ("(" + affiche(d) + ")" if d[0] not in ("num", "var") else affiche(d))
            return "(" + s + ")" if parent >= 3 else s
        if g[0] == "num" and d[0] == "num" and g[1].denominator == 1 and d[1].denominator == 1:
            s = "%d/%d" % (g[1], d[1])
            return "(" + s + ")" if parent >= 3 else s
        s = affiche(g, 2) + " ÷ " + affiche(d, 3)
        return "(" + s + ")" if parent > 2 else s
    if t == "mul":
        g, d = a[1], a[2]
        implicite = (not (g[0] in ("sqrt", "dec") and d[0] == "sqrt") and not (d[0] == "pow" and d[1][0] in ("num", "dec")) and not (d[0] == "num")
                     and (d[0] in ("var", "sqrt", "pi") or (d[0] in ("add", "sub", "pow") and g[0] in ("num", "dec", "var", "pow", "add", "sub", "mul")))
                     and (g[0] in ("var", "sqrt", "pow", "add", "sub", "dec", "mul") or (g[0] == "num" and g[1].denominator == 1)))
        if implicite:
            gg = "(" + affiche(g) + ")" if g[0] in ("add", "sub") else affiche(g, 4)
            dd = "(" + affiche(d) + ")" if d[0] in ("add", "sub") else affiche(d, 4)
            s = gg + dd
        else:
            s = affiche(g, 2) + " × " + affiche(d, 3)
        return "(" + s + ")" if parent > 2 else s
    return "?"


def comme_intervalle(a, b, ac, bc):
    f = lambda v: "+∞" if v == math.inf else (MOINS + "∞" if v == -math.inf else (txt(v) if isinstance(v, Num) else fr(v)))
    return ("[" if ac else "]") + f(a) + " ; " + f(b) + ("]" if bc else "[")
