# -*- coding: utf-8 -*-
"""Licence 1 — semestre 1 : Algèbre 1, Algèbre linéaire 1, Mécanique du point, Analyse 1, Électrostatique, Thermodynamique chimique, Informatique de base 1."""
from bv_core import *
from bv_c6c import Nn, rel_s


def U(nom, fn, n, tiers=4):
    add(nom, nom, paliers(fn), grille(list(range(n)), tiers))


# ---------------------------------------------------------------- Algèbre 1
def alg1(r, p):
    a, b, n = ri(r, 2, 9), ri(r, 2, 9), ri(r, 3, 9 + r.fd)
    A = sorted(r.sample(range(1, 12), ri(r, 3, 6)))
    B = sorted(r.sample(range(1, 12), ri(r, 3, 6)))
    if p == 0:
        return N(r, "Si $A=\\{%s\\}$ et $B=\\{%s\\}$, que vaut $|A\\cap B|$ ?" % (",".join(map(str, A)), ",".join(map(str, B))), len(set(A) & set(B)), "On compte les éléments communs.")
    if p == 1:
        return N(r, "Si $A=\\{%s\\}$ et $B=\\{%s\\}$, que vaut $|A\\cup B|$ ?" % (",".join(map(str, A)), ",".join(map(str, B))), len(set(A) | set(B)), "$|A\\cup B|=|A|+|B|-|A\\cap B|$.")
    if p == 2:
        return N(r, "Combien de parties possède un ensemble à $%d$ éléments ?" % n, 2 ** n, "$|\\mathcal P(E)|=2^n$.")
    if p == 3:
        return N(r, "Combien de couples $(x,y)\\in A\\times B$ si $|A|=%d$ et $|B|=%d$ ?" % (a, b), a * b, "$|A\\times B|=|A||B|$.")
    if p == 4:
        return T(r, "La négation de « $\\forall x,\\ P(x)$ » est…", "$\\exists x,\\ \\neg P(x)$", ["$\\forall x,\\ \\neg P(x)$", "$\\exists x,\\ P(x)$", "$\\neg\\exists x,\\ \\neg P(x)$"], "On échange $\\forall$ et $\\exists$ et on nie la propriété.")
    if p == 5:
        return T(r, "La négation de $P\\Rightarrow Q$ est…", "$P\\wedge\\neg Q$", ["$\\neg P\\Rightarrow\\neg Q$", "$Q\\Rightarrow P$", "$\\neg P\\wedge Q$"], "$P\\Rightarrow Q\\equiv\\neg P\\vee Q$.")
    if p == 6:
        return T(r, "La contraposée de $P\\Rightarrow Q$ est…", "$\\neg Q\\Rightarrow\\neg P$", ["$Q\\Rightarrow P$", "$\\neg P\\Rightarrow\\neg Q$", "$P\\Rightarrow\\neg Q$"], "Équivalente à l'implication.")
    if p == 7:
        return YN(r, "L'application $f:\\mathbb R\\to\\mathbb R,\\ x\\mapsto x^{2}$ est-elle injective ?", False, "$f(-1)=f(1)$.")
    if p == 8:
        return YN(r, "L'application $f:\\mathbb R\\to\\mathbb R,\\ x\\mapsto %dx+%d$ est-elle bijective ?" % (a, b), True, "Affine non constante : injective et surjective.")
    if p == 9:
        return YN(r, "L'application $f:\\mathbb R\\to\\mathbb R,\\ x\\mapsto x^{2}$ est-elle surjective ?", False, "Les réels négatifs n'ont pas d'antécédent.")
    if p == 10:
        return N(r, "Combien d'applications existe-t-il d'un ensemble à $%d$ éléments dans un ensemble à $%d$ éléments ?" % (a % 4 + 1, b % 4 + 2), (b % 4 + 2) ** (a % 4 + 1), "$|F|^{|E|}$.")
    if p == 11:
        return N(r, "Combien de bijections d'un ensemble à $%d$ éléments dans lui-même ?" % (a % 5 + 2), math.factorial(a % 5 + 2), "$n!$.")
    if p == 12:
        return N(r, "Combien de classes d'équivalence a la relation de congruence modulo $%d$ sur $\\mathbb Z$ ?" % n, n, "Il y a $n$ classes : $0,\\dots,n-1$.")
    if p == 13:
        return N(r, "Calcule $\\binom{%d}{2}$." % n, n * (n - 1) // 2, "$\\frac{n(n-1)}{2}$.")
    if p == 14:
        return N(r, "Calcule $\\sum_{k=1}^{%d}k$." % n, n * (n + 1) // 2, "$\\frac{n(n+1)}{2}$.")
    if p == 15:
        return N(r, "Calcule $\\sum_{k=1}^{%d}k^{2}$." % n, n * (n + 1) * (2 * n + 1) // 6, "$\\frac{n(n+1)(2n+1)}{6}$.")
    if p == 16:
        return N(r, "Calcule $\\mathrm{PGCD}(%d,%d)$." % (a * 6, b * 6 if a != b else b * 6 + 6), math.gcd(a * 6, b * 6 if a != b else b * 6 + 6), "Algorithme d'Euclide.")
    if p == 17:
        return Nn(r, "Calcule $%d\\bmod %d$ (reste dans $\\{0,\\dots,%d\\}$)." % (-a - 10, b + 2, b + 1), (-a - 10) % (b + 2), "Reste positif de la division euclidienne.")
    if p == 18:
        return N(r, "Quel est l'inverse de $%d$ dans $\\mathbb Z/%d\\mathbb Z$ ? (avec $%d\\times x\\equiv1$)" % (2, 2 * n + 1, 2), n + 1, "$2\\times%d=%d\\equiv1$." % (n + 1, 2 * n + 2)) if True else None
    return T(r, "Une relation à la fois réflexive, symétrique et transitive est une relation…", "d'équivalence", ["d'ordre", "fonctionnelle", "bijective"], "Définition.")


U("Algebre 1", alg1, 20)


# ---------------------------------------------------------------- Algèbre linéaire 1
def al1(r, p):
    a, b, c, d = [ri(r, -5, 6) for _ in range(4)]
    a, d = a or 2, d or 3
    e, f, g, h = [ri(r, -4, 5) for _ in range(4)]
    M2 = "\\begin{pmatrix}%d&%d\\\\%d&%d\\end{pmatrix}" % (a, b, c, d)
    N2 = "\\begin{pmatrix}%d&%d\\\\%d&%d\\end{pmatrix}" % (e, f, g, h)
    if p == 0:
        return Nn(r, "Calcule $\\det%s$." % M2, a * d - b * c, "$ad-bc$.")
    if p == 1:
        return Nn(r, "Calcule la trace de $%s$." % M2, a + d, "Somme des coefficients diagonaux.")
    if p == 2:
        return Nn(r, "Coefficient $(1,1)$ de $%s\\times%s$ :" % (M2, N2), a * e + b * g, "Ligne 1 de la première par colonne 1 de la seconde.")
    if p == 3:
        return Nn(r, "Coefficient $(2,2)$ de $%s\\times%s$ :" % (M2, N2), c * f + d * h, "Ligne 2 par colonne 2.")
    if p == 4:
        return Nn(r, "Coefficient $(1,2)$ de $%s+%s$ :" % (M2, N2), b + f, "On additionne terme à terme.")
    if p == 5:
        D = a * d - b * c
        return YN(r, "La matrice $%s$ est-elle inversible ?" % M2, D != 0, "Inversible $\\iff\\det\\ne0$ ; ici $\\det=%d$." % D)
    if p == 6:
        k = ri(r, 2, 5)
        return N(r, "Dimension de $\\mathbb R^{%d}$ comme $\\mathbb R$-espace vectoriel :" % k, k, "$\\dim\\mathbb R^n=n$.")
    if p == 7:
        return N(r, "Dimension de l'espace $\\mathbb R_{%d}[X]$ des polynômes de degré $\\le%d$ :" % (a % 5 + 2, a % 5 + 2), a % 5 + 3, "Base $1,X,\\dots,X^n$ : $n+1$.")
    if p == 8:
        return N(r, "Dimension de $\\mathcal M_{%d}(\\mathbb R)$ :" % (a % 3 + 2), (a % 3 + 2) ** 2, "$n^2$.")
    if p == 9:
        k = ri(r, 3, 7)
        return N(r, "Une famille libre de $\\mathbb R^{%d}$ a au plus combien de vecteurs ?" % k, k, "Au plus la dimension.")
    if p == 10:
        n_, rg = ri(r, 3, 8), ri(r, 1, 3)
        return N(r, "$u:\\mathbb R^{%d}\\to\\mathbb R^{%d}$ linéaire de rang $%d$. Quelle est la dimension de $\\ker u$ ?" % (n_, n_ + 1, min(rg, n_)), n_ - min(rg, n_), "Théorème du rang : $\\dim E=\\dim\\ker+\\operatorname{rg}$.")
    if p == 11:
        return YN(r, "L'ensemble $\\{(x,y)\\in\\mathbb R^2\\mid x+y=0\\}$ est-il un sous-espace vectoriel de $\\mathbb R^2$ ?", True, "Contient $0$ et est stable par combinaison linéaire.")
    if p == 12:
        return YN(r, "L'ensemble $\\{(x,y)\\in\\mathbb R^2\\mid x+y=1\\}$ est-il un sous-espace vectoriel ?", False, "Il ne contient pas $(0,0)$.")
    if p == 13:
        x, y = ri(r, -4, 6), ri(r, -4, 6)
        return Nn(r, "Résous $\\begin{cases}x+y=%d\\\\x-y=%d\\end{cases}$ : donne $x$." % (x + y, x - y), x, "On additionne : $2x=%d$." % (2 * x))
    if p == 14:
        u = [ri(r, -4, 5) for _ in range(2)]
        v = [ri(r, -4, 5) for _ in range(2)]
        return Nn(r, "Calcule le produit scalaire $\\langle(%d,%d),(%d,%d)\\rangle$." % (u[0], u[1], v[0], v[1]), u[0] * v[0] + u[1] * v[1], "$x x'+y y'$.")
    if p == 15:
        return YN(r, "Les vecteurs $(1,2)$ et $(2,4)$ de $\\mathbb R^2$ sont-ils libres ?", False, "$(2,4)=2(1,2)$ : colinéaires donc liés.")
    if p == 16:
        D3 = ri(r, 1, 4)
        return N(r, "Calcule $\\det\\begin{pmatrix}%d&0&0\\\\0&%d&0\\\\0&0&%d\\end{pmatrix}$." % (D3, D3 + 1, D3 + 2), D3 * (D3 + 1) * (D3 + 2), "Produit des termes diagonaux.")
    if p == 17:
        return Nn(r, "Calcule $\\det(%d\\cdot%s)$ pour une matrice $2\\times2$ de déterminant $%d$." % (2, M2.replace("\\begin{pmatrix}", "A=") if False else "A", a * d - b * c), 4 * (a * d - b * c), "$\\det(kA)=k^n\\det A$ avec $n=2$.")
    return N(r, "Rang de la matrice $\\begin{pmatrix}1&2\\\\2&4\\end{pmatrix}$ :", 1, "Les deux lignes sont proportionnelles.")


U("Algebre lineaire 1", al1, 19)


# ---------------------------------------------------------------- Mécanique du point matériel
def mp_(r, p):
    m, v, a, t, h, k = ri(r, 1, 20), ri(r, 2, 30), ri(r, 1, 9), ri(r, 1, 12), ri(r, 2, 60), ri(r, 20, 400)
    g = 10
    if p == 0:
        return N(r, "Un mobile part de $x_0=%d$ m avec une vitesse constante de $%d$ m/s. Position à $t=%d$ s ?" % (a, v, t), a + v * t, "$x=x_0+vt$.", "m")
    if p == 1:
        return N(r, "MRUA : $v_0=%d$ m/s, $a=%d$ m/s². Vitesse à $t=%d$ s ?" % (v, a, t), v + a * t, "$v=v_0+at$.", "m/s")
    if p == 2:
        return N(r, "MRUA partant du repos avec $a=%d$ m/s². Distance parcourue en $%d$ s ?" % (a * 2, t), a * t * t, "$d=\\frac12at^2=\\frac12\\times%d\\times%d^2$." % (a * 2, t), "m")
    if p == 3:
        return N(r, "Un corps de masse $%d$ kg subit une force résultante de $%d$ N. Quelle est son accélération ?" % (m, m * a), a, "$a=\\frac Fm$.", "m/s²")
    if p == 4:
        return N(r, "Quelle est l'énergie cinétique d'un corps de $%d$ kg à $%d$ m/s ?" % (2 * m, v), m * v * v, "$E_c=\\frac12mv^2$.", "J")
    if p == 5:
        return N(r, "Quel est le poids d'un corps de $%d$ kg ? ($g=10$ m/s²)" % m, m * g, "$P=mg$.", "N")
    if p == 6:
        return N(r, "Un objet est lâché sans vitesse initiale de $%d$ m ($g=10$ m/s²). Vitesse à l'arrivée au carré ($v^2$) ?" % (5 * h), 2 * g * 5 * h, "$v^2=2gh$.", "m²/s²")
    if p == 7:
        return N(r, "Énergie potentielle d'un corps de $%d$ kg à $%d$ m ($g=10$, référence au sol) :" % (m, h), m * g * h, "$E_p=mgh$.", "J")
    if p == 8:
        return N(r, "Un ressort de raideur $k=%d$ N/m est allongé de $%d$ cm. Quelle est la force de rappel ? (en N)" % (k, 10 * (a % 3 + 1)), k * (a % 3 + 1) / 10, "$F=k\\,x$ avec $x$ en m.", "N")
    if p == 9:
        return N(r, "Quel est le travail d'une force de $%d$ N sur un déplacement colinéaire de $%d$ m ?" % (m * 5, t), m * 5 * t, "$W=F\\,d$.", "J")
    if p == 10:
        return N(r, "Quelle est la puissance moyenne d'un travail de $%d$ J en $%d$ s ?" % (v * t * 2, t * 2), v, "$P=\\frac Wt$.", "W")
    if p == 11:
        return N(r, "Quelle est la quantité de mouvement d'un corps de $%d$ kg à $%d$ m/s ?" % (m, v), m * v, "$p=mv$.", "kg·m/s")
    if p == 12:
        return N(r, "Un mouvement circulaire uniforme de rayon $%d$ m a une vitesse de $%d$ m/s. L'accélération centripète vaut ($v^2/R$) :" % (a * 5, a * 5), a * 5, "$a=\\frac{v^2}{R}=\\frac{%d}{%d}$." % (25 * a * a, a * 5), "m/s²")
    if p == 13:
        return N(r, "Un mobile fait un tour de cercle en $%d$ s. Quelle est sa fréquence ? (arrondi à $0{,}01$)" % (t if t >= 2 else 4), round(1 / (t if t >= 2 else 4), 2), "$f=\\frac1T$.", "Hz")
    if p == 14:
        return N(r, "Un projectile est lancé verticalement à $%d$ m/s ($g=10$). Quelle est la hauteur maximale ?" % (10 * a), 5 * a * a, "$h=\\frac{v_0^2}{2g}$.", "m")
    if p == 15:
        return N(r, "Conservation de l'énergie : un pendule lâché d'une hauteur $h=%s$ m ($g=10$) atteint en bas la vitesse au carré :" % fmt(h / 10 if h % 10 else h // 10 or 1), 2 * 10 * (h / 10 if h % 10 else h // 10 or 1), "$v^2=2gh$.", "m²/s²")
    if p == 16:
        return N(r, "La période d'un oscillateur masse-ressort avec $m=1$ kg et $k=4\\pi^2$ N/m vaut :", 1, "$T=2\\pi\\sqrt{m/k}=2\\pi\\sqrt{1/(4\\pi^2)}=1$.", "s")
    if p == 17:
        return T(r, "Dans un référentiel galiléen, un corps isolé est…", "au repos ou en mouvement rectiligne uniforme", ["toujours au repos", "en mouvement accéléré", "en rotation"], "Principe d'inertie.")
    return T(r, "Le principe fondamental de la dynamique s'écrit…", "$\\sum\\vec F=m\\vec a$", ["$\\sum\\vec F=m\\vec v$", "$\\vec F=\\vec a/m$", "$\\sum\\vec F=0$ toujours"], "Deuxième loi de Newton.")


U("Mecanique du point materielle", mp_, 19)


# ---------------------------------------------------------------- Analyse 1
def an1(r, p):
    a, b, n, k = ri(r, 2, 9), ri(r, 1, 9), ri(r, 2, 6), ri(r, 2, 9)
    if p == 0:
        return N(r, "Limite de $\\dfrac{%dn+%d}{n}$ quand $n\\to+\\infty$ :" % (a, b), a, "On divise par $n$.")
    if p == 1:
        return N(r, "Limite de $\\dfrac{%dn^2+%dn}{n^2+%d}$ quand $n\\to+\\infty$ :" % (a, b, k), a, "Rapport des coefficients dominants.")
    if p == 2:
        return T(r, "La suite géométrique de raison $q=%s$ converge-t-elle ?" % fmt(Fraction(1, k)), "oui, vers $0$", ["non, elle diverge", "oui, vers $1$", "oui, vers $q$"], "$|q|<1$.")
    if p == 3:
        return T(r, "La suite $(%d)^n$ (raison $%d$) :" % (k, k), "diverge vers $+\\infty$", ["converge vers $0$", "converge vers $1$", "est bornée"], "$q>1$.")
    if p == 4:
        return N(r, "Limite de $\\left(1+\\dfrac{1}{n}\\right)^{n}$ :", 0, "") if False else T(r, "Limite de $\\left(1+\\dfrac{1}{n}\\right)^{n}$ quand $n\\to+\\infty$ :", "$e$", ["$1$", "$+\\infty$", "$0$"], "Limite classique.")
    if p == 5:
        return N(r, "Somme $\\displaystyle\\sum_{n=0}^{+\\infty}\\left(\\frac1%d\\right)^n$ :" % (k if k > 1 else 2), Fraction(k, k - 1), "$\\frac{1}{1-q}$ avec $q=\\frac1{%d}$." % k)
    if p == 6:
        return N(r, "$u_0=%d$, $u_{n+1}=u_n+%d$. Calcule $u_{%d}$." % (b, a, n), b + a * n, "Suite arithmétique : $u_n=u_0+nr$.")
    if p == 7:
        return N(r, "$u_0=%d$, $u_{n+1}=2u_n$. Calcule $u_{%d}$." % (b, n), b * 2 ** n, "Suite géométrique : $u_n=u_0q^n$.")
    if p == 8:
        return N(r, "Limite de $\\dfrac{\\sin x}{x}$ quand $x\\to0$ :", 1, "Limite classique.")
    if p == 9:
        return N(r, "Limite de $\\dfrac{e^{x}-1}{x}$ quand $x\\to0$ :", 1, "Dérivée de $e^x$ en $0$.")
    if p == 10:
        return N(r, "Limite de $\\dfrac{x^2-%d}{x-%d}$ quand $x\\to%d$ :" % (k * k, k, k), 2 * k, "$\\frac{(x-k)(x+k)}{x-k}=x+k$.")
    if p == 11:
        return N(r, "$f(x)=%dx^2+%dx$ est dérivable. Calcule $f'(1)$." % (a, b), 2 * a + b, "$f'(x)=%dx+%d$." % (2 * a, b))
    if p == 12:
        return T(r, "Une fonction continue sur $[a,b]$ prend toute valeur entre $f(a)$ et $f(b)$ : c'est le théorème…", "des valeurs intermédiaires", ["de Rolle", "des accroissements finis", "de Bolzano-Weierstrass"], "TVI.")
    if p == 13:
        return T(r, "Si $f(a)=f(b)$ et $f$ dérivable sur $]a,b[$ continue sur $[a,b]$, il existe $c$ tel que $f'(c)=0$ : c'est le théorème de…", "Rolle", ["Taylor", "Cauchy", "Lagrange (valeurs intermédiaires)"], "Théorème de Rolle.")
    if p == 14:
        return T(r, "Le développement limité de $e^{x}$ en $0$ à l'ordre $2$ est…", "$1+x+\\frac{x^2}{2}+o(x^2)$", ["$1+x+x^2+o(x^2)$", "$1+2x+o(x)$", "$x+\\frac{x^2}{2}+o(x^2)$"], "$e^x=\\sum x^n/n!$.")
    if p == 15:
        return T(r, "Le développement limité de $\\sin x$ en $0$ à l'ordre $3$ est…", "$x-\\frac{x^3}{6}+o(x^3)$", ["$x+\\frac{x^3}{6}+o(x^3)$", "$1-\\frac{x^2}{2}+o(x^2)$", "$x-\\frac{x^2}{2}+o(x^2)$"], "$\\sin x=x-x^3/6+\\dots$")
    if p == 16:
        return N(r, "Borne supérieure de $]0,%d[$ :" % k, k, "$\\sup]0,k[=k$ (non atteinte).")
    if p == 17:
        return YN(r, "Toute suite convergente est-elle bornée ?", True, "Oui.")
    return YN(r, "Toute suite bornée est-elle convergente ?", False, "Non : $(-1)^n$ est bornée mais diverge.")


U("Analyse 1", an1, 19)


# ---------------------------------------------------------------- Électrostatique
def el(r, p):
    q1, q2, d, E, V = ri(r, 1, 9), ri(r, 1, 9), ri(r, 1, 9), ri(r, 1, 50), ri(r, 1, 50)
    k = 9
    if p == 0:
        return N(r, "Force entre deux charges de $%d\\ \\mu C$ et $%d\\ \\mu C$ distantes de $%d$ m. Donne $F$ en mN ($k=9\\times10^9$ SI)." % (q1, q2, d) if False else "Deux charges de $%d\\ \\mu\\text{C}$ et $%d\\ \\mu\\text{C}$ sont distantes de $%d$ m. Quelle est la force en mN ? ($k=9\\times10^9$)" % (q1, q2, d), round(k * q1 * q2 / d ** 2, 4), "$F=k\\frac{q_1q_2}{d^2}$ : $9\\times10^9\\times\\frac{%d\\times10^{-12}}{%d}$ N $=%s$ mN." % (q1 * q2, d * d, fmt(round(k * q1 * q2 / d ** 2, 4))), "mN")
    if p == 1:
        return N(r, "Un champ $E=%d$ V/m agit sur une charge de $%d$ C. Quelle est la force ?" % (E, d), E * d, "$F=qE$.", "N")
    if p == 2:
        return N(r, "Quelle est la ddp entre deux plaques distantes de $%d$ cm avec un champ uniforme de $%d$ V/m ? (en V, arrondi à $0{,}01$)" % (d, E * 100), round(E * 100 * d / 100, 2), "$U=Ed$.", "V")
    if p == 3:
        return N(r, "Énergie potentielle d'une charge de $%d$ C dans un potentiel de $%d$ V :" % (d, V), d * V, "$E_p=qV$.", "J")
    if p == 4:
        return N(r, "Un condensateur de $%d\\ \\mu\\text{F}$ est chargé sous $%d$ V. Quelle est sa charge (en $\\mu$C) ?" % (q1, V), q1 * V, "$Q=CU$.", "µC")
    if p == 5:
        return N(r, "Énergie stockée dans un condensateur de $%d$ µF sous $%d$ V (en µJ, $\\frac12CU^2$) :" % (2 * q1, d), q1 * d * d, "$\\frac12CU^2=\\frac12\\times%d\\times%d^2$." % (2 * q1, d), "µJ")
    if p == 6:
        return N(r, "Deux condensateurs de $%d$ µF et $%d$ µF sont en parallèle. Capacité équivalente :" % (q1, q2), q1 + q2, "En parallèle les capacités s'additionnent.", "µF")
    if p == 7:
        return N(r, "Deux condensateurs identiques de $%d$ µF en série : capacité équivalente :" % (2 * q1), q1, "$\\frac1C=\\frac1{C_1}+\\frac1{C_2}$.", "µF")
    if p == 8:
        return T(r, "Le théorème de Gauss relie le flux du champ électrique à travers une surface fermée à…", "la charge intérieure divisée par $\\varepsilon_0$", ["la charge extérieure", "le potentiel", "la masse intérieure"], "$\\Phi=Q_{int}/\\varepsilon_0$.")
    if p == 9:
        return T(r, "Le champ électrique est lié au potentiel par…", "$\\vec E=-\\overrightarrow{\\mathrm{grad}}\\,V$", ["$\\vec E=\\overrightarrow{\\mathrm{grad}}\\,V$", "$\\vec E=V\\,d$", "$\\vec E=\\int V$"], "Le champ dérive du potentiel.")
    if p == 10:
        return N(r, "Potentiel d'une charge de $%d$ nC à $%d$ m : $V=\\frac{kq}{r}$ en V ($k=9\\times10^9$)." % (q1, d), round(k * q1 / d, 3), "$V=9\\times10^9\\times\\frac{%d\\times10^{-9}}{%d}$." % (q1, d), "V")
    if p == 11:
        return N(r, "Champ créé par une charge de $%d$ nC à $%d$ m en V/m ($k=9\\times10^9$) :" % (q1, d), round(k * q1 / d ** 2, 3), "$E=\\frac{kq}{r^2}$.", "V/m")
    if p == 12:
        return N(r, "Un fil parcouru par le champ uniforme $E=%d$ V/m sur $%d$ m crée une ddp de :" % (E, d), E * d, "$U=E\\times d$.", "V")
    if p == 13:
        return YN(r, "Deux charges de même signe s'attirent-elles ?", False, "Elles se repoussent.")
    if p == 14:
        return N(r, "Que devient la force entre deux charges si la distance est doublée ? (facteur multiplicatif ×$\\frac{?}{}$ : réponds le dénominateur)", 4, "$F\\propto\\frac1{d^2}$ : divisée par $4$.")
    if p == 15:
        return N(r, "Un dipôle : deux charges $\\pm%d$ µC séparées de $%d$ cm. Moment dipolaire (en µC·cm) :" % (q1, d), q1 * d, "$p=q\\,\\ell$.", "µC·cm")
    if p == 16:
        return N(r, "La capacité d'un condensateur plan est $C=\\varepsilon_0S/e$. Si $S$ est multipliée par $%d$, $C$ est multipliée par :" % d, d, "Proportionnelle à $S$.")
    return T(r, "Dans un conducteur en équilibre, le champ électrique à l'intérieur est…", "nul", ["uniforme non nul", "infini", "radial"], "Équilibre électrostatique.")


U("Electrostatique", el, 18)


# ---------------------------------------------------------------- Thermodynamique chimique
def tc(r, p):
    n, T1, dh, ds, dg = ri(r, 1, 5), ri(r, 280, 400), ri(r, -200, -20), ri(r, 20, 200), ri(r, 10, 80)
    R_ = 8.314
    if p == 0:
        return Nn(r, "Pour une réaction avec $\\Delta H=%d$ kJ/mol et $\\Delta S=%d$ J/(mol·K), calcule $\\Delta G$ à $%d$ K (en kJ/mol, arrondi à $0{,}1$)." % (dh, ds, T1), round(dh - T1 * ds / 1000, 1), "$\\Delta G=\\Delta H-T\\Delta S$.", "kJ/mol")
    if p == 1:
        return T(r, "Une réaction est spontanée à température et pression constantes si…", "$\\Delta G<0$", ["$\\Delta G>0$", "$\\Delta H>0$", "$\\Delta S<0$"], "Critère de spontanéité.")
    if p == 2:
        return N(r, "$\\Delta H_1=%d$ kJ et $\\Delta H_2=%d$ kJ pour deux étapes. Quelle est l'enthalpie de la réaction globale ?" % (dh, -dg), dh - dg, "Loi de Hess.", "kJ")
    if p == 3:
        return Nn(r, "Calcule $\\Delta H^\\circ=\\sum\\nu\\Delta_fH^\\circ$(produits)$-\\sum\\nu\\Delta_fH^\\circ$(réactifs) avec produits $=%d$ et réactifs $=%d$ kJ/mol." % (dh - 50, 50), dh - 100, "Produits moins réactifs.", "kJ/mol")
    if p == 4:
        return N(r, "Quelle est la chaleur nécessaire pour chauffer $%d$ kg d'eau de $%d$ °C ? ($c=4{,}18$ kJ/(kg·K), arrondi à $0{,}1$)" % (n, 10 * n), round(n * 4.18 * 10 * n, 1), "$Q=mc\\Delta T$.", "kJ")
    if p == 5:
        return N(r, "Gaz parfait : $P=%d$ atm, $V=%d$ L, $T=300$ K. Quelle quantité de matière ? ($R=0{,}082$ L·atm/(mol·K), arrondi à $0{,}01$)" % (n, 12 * n), round(n * 12 * n / (0.082 * 300), 2), "$n=\\frac{PV}{RT}$.", "mol")
    if p == 6:
        return N(r, "Premier principe : $Q=%d$ kJ reçu et $W=%d$ kJ reçu. Variation d'énergie interne :" % (dg, n), dg + n, "$\\Delta U=Q+W$.", "kJ")
    if p == 7:
        return T(r, "Une réaction exothermique a…", "$\\Delta H<0$", ["$\\Delta H>0$", "$\\Delta S<0$ toujours", "$\\Delta G>0$ toujours"], "Elle libère de la chaleur.")
    if p == 8:
        return T(r, "À l'équilibre, $\\Delta G$ vaut…", "$0$", ["$\\Delta H$", "$-RT\\ln Q$", "$+\\infty$"], "À l'équilibre $\\Delta G=0$.")
    if p == 9:
        return N(r, "Constante d'équilibre : $K=\\frac{[C]}{[A][B]}$ avec $[C]=%d$, $[A]=%d$, $[B]=%d$ mol/L." % (2 * n * n, n, 2), n, "$K=\\frac{%d}{%d\\times2}$." % (2 * n * n, n))
    if p == 10:
        return N(r, "Un gaz isobare passe de $%d$ L à $%d$ L sous $%d$ atm. Travail fourni par le gaz (en L·atm) :" % (n, 3 * n, n), 2 * n * n, "$W=P\\Delta V$.", "L·atm")
    if p == 11:
        return N(r, "Quelle est la température absolue en K pour $%d$ °C ?" % (T1 - 273), T1, "$T(K)=\\theta+273$.", "K")
    if p == 12:
        return T(r, "L'entropie d'un système isolé qui évolue spontanément…", "augmente", ["diminue", "reste nulle", "devient négative"], "Deuxième principe.")
    return N(r, "Variation d'entropie $\\Delta S=\\frac{Q_{rev}}{T}$ pour $Q=%d$ J à $%d$ K (arrondi à $0{,}01$) :" % (n * 1000, 250), round(n * 1000 / 250, 2), "$\\frac{%d}{250}$." % (n * 1000), "J/K")


U("Thermodynamique chimique", tc, 14, 5)


# ---------------------------------------------------------------- Informatique de base 1 (langage C — cours Cxxdroid)
def ib1(r, p):
    a, b, c, n = ri(r, 3, 30), ri(r, 2, 9), ri(r, 1, 9), ri(r, 3, 9)
    if p == 0:
        return N(r, "En C, que vaut l'expression `%d / %d` avec des entiers ?" % (a, b), a // b, "La division de deux `int` est entière.")
    if p == 1:
        return N(r, "En C, que vaut `%d %% %d` ?" % (a, b), a % b, "`%` donne le reste de la division entière.")
    if p == 2:
        return N(r, "En C, que vaut `(float)%d / %d` arrondi à deux décimales ?" % (a, b), round(a / b, 2), "Le cast force une division réelle.")
    if p == 3:
        return N(r, "Après `int a = %d; int b = a++;`, quelle est la valeur de `b` ?" % a, a, "Post-incrémentation : on utilise la valeur puis on incrémente.")
    if p == 4:
        return N(r, "Après `int a = %d; int b = ++a;`, quelle est la valeur de `b` ?" % a, a + 1, "Pré-incrémentation : on incrémente d'abord.")
    if p == 5:
        return T(r, "Quel format `printf` affiche un `int` ?", "%d", ["%f", "%c", "%s"], "`%d` : entier ; `%f` : réel ; `%c` : caractère ; `%s` : chaîne.")
    if p == 6:
        return T(r, "Quel format `scanf` lit un `double` ?", "%lf", ["%f", "%d", "%c"], "En `scanf`, `%lf` est obligatoire pour un `double`.")
    if p == 7:
        return N(r, "Combien de fois s'exécute `for (i = 0; i < %d; i++)` ?" % n, n, "De $i=0$ à $i=%d$ : $%d$ itérations." % (n - 1, n))
    if p == 8:
        return N(r, "Combien de fois s'exécute au minimum une boucle `do { } while (cond);` ?", 1, "Le test est en fin de boucle.")
    if p == 9:
        return N(r, "Quel indice a le dernier élément d'un tableau `int T[%d]` ?" % n, n - 1, "Les indices vont de $0$ à $n-1$.")
    if p == 10:
        return N(r, "Un tableau `char ch[%d]` peut contenir une chaîne d'au plus combien de caractères utiles ?" % n, n - 1, "Une case est réservée à `'\\0'`.")
    if p == 11:
        return N(r, "Quelle est la valeur ASCII (entier) de `'A'` ? (réponse : valeur de `'A'`)", 65, "`'A'` vaut $65$.")
    if p == 12:
        return N(r, "Combien de lignes et colonnes en tout pour une matrice `int M[%d][%d]` ? (nombre d'éléments)" % (b, n), b * n, "$lignes\\times colonnes$.")
    if p == 13:
        return YN(r, "En C, `5 == 5 && 6 != 2` est-il vrai ?", True, "Les deux conditions sont vraies.")
    if p == 14:
        return T(r, "Quelle fonction de `<string.h>` donne la longueur d'une chaîne ?", "strlen", ["strcat", "strcmp", "sizeof"], "`strlen(s)`.")
    if p == 15:
        return N(r, "Quel est le résultat de `%d + %d * %d` en C ?" % (a, b, c), a + b * c, "`*` est prioritaire sur `+`.")
    if p == 16:
        return N(r, "Quel est le résultat de `(%d + %d) * %d` en C ?" % (a, b, c), (a + b) * c, "Les parenthèses d'abord.")
    if p == 17:
        return T(r, "Quel mot-clé permet de quitter immédiatement une boucle ?", "break", ["continue", "return seulement", "exit_loop"], "`break` quitte la boucle.")
    if p == 18:
        return T(r, "Quel mot-clé passe à l'itération suivante ?", "continue", ["break", "next", "skip"], "`continue`.")
    return N(r, "Combien d'octets occupe typiquement un `int` ?", 4, "Typiquement $4$ octets.")


U("Informatique de base 1", ib1, 20)
