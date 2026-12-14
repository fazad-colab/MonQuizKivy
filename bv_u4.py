# -*- coding: utf-8 -*-
"""Licence 2 — semestre 4 : Analyse 5, Algèbre 3, Analyse numérique 2, Statistique, Géométrie, Informatique 4, Électromagnétisme."""
from bv_core import *
from bv_c6c import Nn, rel_s
from bv_u1 import U


# ---------------------------------------------------------------- Analyse 5 (intégrales multiples, séries de Fourier, EDO)
def an5(r, p):
    a, b, c, n = ri(r, 1, 6), ri(r, 1, 6), ri(r, 1, 6), ri(r, 1, 6)
    if p == 0:
        return N(r, "Calcule $\\displaystyle\\iiint_{[0,%d]\\times[0,%d]\\times[0,%d]}1\\,dV$ :" % (a, b, c), a * b * c, "Volume du pavé.")
    if p == 1:
        return T(r, "Volume de la boule de rayon $R=%d$ par intégrale triple :" % (3 * a), M("%d\\pi" % (36 * a ** 3)), [M("%d\\pi" % (4 * 3 * a * a)), M("%d\\pi" % (27 * a ** 3)), M("%d\\pi" % (18 * a ** 3))], "$\\frac43\\pi R^3=\\frac43\\pi\\,27a^3=%d\\pi a^3\\ldots$" % 36) if False else \
            T(r, "Volume de la boule de rayon $R=3$ par intégrale triple :", "$36\\pi$", ["$12\\pi$", "$27\\pi$", "$108\\pi$"], "$\\frac43\\pi\\times27=36\\pi$.")
    if p == 2:
        return T(r, "Jacobien du passage en coordonnées sphériques $(\\rho,\\theta,\\varphi)$ :", "$\\rho^2\\sin\\varphi$", ["$\\rho\\sin\\varphi$", "$\\rho^2$", "$\\rho$"], "$dV=\\rho^2\\sin\\varphi\\,d\\rho\\,d\\theta\\,d\\varphi$.")
    if p == 3:
        return T(r, "Jacobien du passage en coordonnées cylindriques $(r,\\theta,z)$ :", "$r$", ["$r^2$", "$1$", "$\\theta$"], "$dV=r\\,dr\\,d\\theta\\,dz$.")
    if p == 4:
        return N(r, "Calcule $\\displaystyle\\int_0^{2\\pi}\\cos(%dx)\\,dx$ ($%d\\ge1$ entier) :" % (n, n), 0, "$\\left[\\frac{\\sin nx}{n}\\right]_0^{2\\pi}=0$.")
    if p == 5:
        return N(r, "Calcule $\\displaystyle\\int_0^{2\\pi}\\cos^2(x)\\,dx$ (coefficient de $\\pi$) :", 1, "$\\frac12\\int(1+\\cos2x)=\\pi$.") if False else T(r, "Calcule $\\displaystyle\\int_0^{2\\pi}\\cos^2x\\,dx$.", "$\\pi$", ["$2\\pi$", "$0$", "$\\dfrac\\pi2$"], "$\\cos^2x=\\frac{1+\\cos2x}{2}$.")
    if p == 6:
        return T(r, "Pour une fonction $f$ $2\\pi$-périodique, $a_0$ est défini par…", "$\\dfrac1{2\\pi}\\displaystyle\\int_0^{2\\pi}f$", ["$\\displaystyle\\int_0^{2\\pi}f\\cos$", "$f(0)$", "$\\displaystyle\\int_0^\\pi f$"], "Valeur moyenne.")
    if p == 7:
        return T(r, "Si $f$ est paire, ses coefficients $b_n$ de Fourier valent…", "$0$", ["$a_n$", "$1$", "$\\pi$"], "Les termes en sinus disparaissent.")
    if p == 8:
        return T(r, "Si $f$ est impaire, ses coefficients $a_n$ de Fourier valent…", "$0$", ["$b_n$", "$1$", "$2\\pi$"], "Les termes en cosinus disparaissent.")
    if p == 9:
        return N(r, "Égalité de Parseval : $\\frac{1}{2\\pi}\\int_0^{2\\pi}|f|^2=a_0^2+\\frac12\\sum(a_n^2+b_n^2)$. Si $f=%d+\\cos x$, calcule le membre de droite :" % a, a * a + 0.5, "$a_0=%d$, $a_1=1$." % a)
    if p == 10:
        return T(r, "La solution générale de $y''+4y=0$ est…", "$A\\cos2x+B\\sin2x$", ["$Ae^{2x}+Be^{-2x}$", "$A\\cos4x$", "$Ae^{4x}$"], "$r^2=-4$.")
    if p == 11:
        return T(r, "La solution générale de $y''-%dy=0$ est…" % (n * n), "$Ae^{%dx}+Be^{-%dx}$" % (n, n), ["$A\\cos%dx+B\\sin%dx$" % (n, n), "$Ae^{%dx}$" % (n * n), "$Ax+B$"], "$r^2=%d$." % (n * n))
    if p == 12:
        return Nn(r, "Solution de $y'=%dy$, $y(0)=%d$ : $y(\\ln 2/%d)=$ ? (réponse en fonction de $y(0)$ : donne le facteur)" % (a, b, a), 2, "$y=y_0e^{ax}$ ; en $x=\\frac{\\ln2}{a}$ : facteur $2$.")
    if p == 13:
        return N(r, "Wronskien de $y_1=1$ et $y_2=x$ :", 1, "$y_1y_2'-y_1'y_2=1$.")
    if p == 14:
        return N(r, "Calcule $\\displaystyle\\iint_{[0,%d]\\times[0,%d]}xy\\,dx\\,dy$ (arrondi à $0{,}01$) :" % (2 * a, 2 * b), round((2 * a) ** 2 / 2 * (2 * b) ** 2 / 2, 2), "$\\int x\\cdot\\int y$.")
    if p == 15:
        return N(r, "Calcule $\\displaystyle\\int_{-\\pi}^{\\pi}\\sin(x)\\,dx$ :", 0, "Fonction impaire sur un intervalle symétrique.")
    if p == 16:
        return T(r, "La transformée de Laplace de $f(t)=1$ est…", "$\\dfrac1s$", ["$s$", "$\\dfrac1{s^2}$", "$e^{-s}$"], "$\\int_0^\\infty e^{-st}dt=\\frac1s$.")
    return T(r, "Une série de Fourier d'une fonction $C^1$ par morceaux converge vers…", "la moyenne des limites à gauche et à droite", ["$f(0)$", "$0$", "la valeur maximale de $f$"], "Théorème de Dirichlet.")


U("Analyse 5", an5, 18)


# ---------------------------------------------------------------- Algèbre 3 (groupes, anneaux, permutations)
def alg3(r, p):
    n, k, a = ri(r, 4, 30), ri(r, 2, 7), ri(r, 2, 11)
    perm = list(range(1, 6))
    r.shuffle(perm)
    def cycles(pm):
        seen, cs = set(), []
        for i in range(1, len(pm) + 1):
            if i in seen:
                continue
            c, j = [], i
            while j not in seen:
                seen.add(j)
                c.append(j)
                j = pm[j - 1]
            cs.append(c)
        return cs
    cs = cycles(perm)
    if p == 0:
        return N(r, "Quel est l'ordre du groupe $(\\mathbb Z/%d\\mathbb Z)^{*}$ ? ($\\varphi(%d)$)" % (n, n), sum(1 for x in range(1, n + 1) if math.gcd(x, n) == 1), "Nombre d'entiers premiers avec $n$.")
    if p == 1:
        return N(r, "Quel est l'ordre de $\\bar{%d}$ dans $\\mathbb Z/%d\\mathbb Z$ ?" % (a, n), n // math.gcd(a, n), "$\\frac{n}{\\operatorname{PGCD}(a,n)}$.")
    if p == 2:
        return N(r, "Dans un groupe de cardinal $%d$, l'ordre d'un élément divise… (réponds avec $%d$ s'il peut être égal à $%d$)" % (2 * n, 2 * n, 2 * n), 2 * n, "Lagrange : l'ordre divise $|G|$.")
    if p == 3:
        return N(r, "Combien de sous-groupes a $\\mathbb Z/%d\\mathbb Z$ (un par diviseur de $%d$) ?" % (n, n), sum(1 for d in range(1, n + 1) if n % d == 0), "Un sous-groupe par diviseur positif.")
    if p == 4:
        return N(r, "Quel est le nombre de classes à gauche de $H$ (ordre $%d$) dans $G$ (ordre $%d$) ? (indice $[G:H]$)" % (k, k * a), a, "$[G:H]=\\frac{|G|}{|H|}$.")
    if p == 5:
        return N(r, "Combien de permutations a $S_{%d}$ ?" % k, math.factorial(k), "$k!$.")
    if p == 6:
        sg = 1
        for c in cs:
            sg *= (-1) ** (len(c) - 1)
        return N(r, "La permutation $\\sigma=(%s)$ de $S_5$ (images de $1,2,3,4,5$) a pour signature :" % ",".join(map(str, perm)), sg, "Signature $=(-1)^{5-\\#\\text{cycles}}$ : $%d$ cycles." % len(cs)) if False else \
            Nn(r, "La permutation de $S_5$ qui envoie $1,2,3,4,5$ sur $%s$ a pour signature :" % ",".join(map(str, perm)), (-1) ** (5 - len(cs)), "Signature $=(-1)^{5-\\#\\text{cycles}}$ ; ici $%d$ cycle(s)." % len(cs))
    if p == 7:
        o = 1
        for c in cs:
            o = ppcm(o, len(c))
        return N(r, "Quel est l'ordre de la permutation de $S_5$ qui envoie $1,2,3,4,5$ sur $%s$ ?" % ",".join(map(str, perm)), o, "PPCM des longueurs des cycles : $%s$." % ",".join(str(len(c)) for c in cs))
    if p == 8:
        return N(r, "Un $k$-cycle ($k=%d$) a pour ordre :" % k, k, "Ordre $=k$.")
    if p == 9:
        return N(r, "Signature d'un $%d$-cycle :" % k, (-1) ** (k - 1), "$(-1)^{k-1}$.") if False else Nn(r, "Signature d'un $%d$-cycle :" % k, (-1) ** (k - 1), "$(-1)^{k-1}$.")
    if p == 10:
        return YN(r, "Le groupe $S_3$ est-il commutatif ?", False, "$(12)(23)\\ne(23)(12)$.")
    if p == 11:
        return YN(r, "Tout groupe d'ordre premier est-il cyclique ?", True, "Corollaire de Lagrange.")
    if p == 12:
        return YN(r, "L'anneau $\\mathbb Z/%d\\mathbb Z$ est-il un corps ?" % n, premier(n), "Corps $\\iff n$ premier.")
    if p == 13:
        return N(r, "Combien d'éléments inversibles dans l'anneau $\\mathbb Z/%d\\mathbb Z$ ?" % n, sum(1 for x in range(1, n + 1) if math.gcd(x, n) == 1), "$\\varphi(n)$.")
    if p == 14:
        return T(r, "Le noyau d'un morphisme d'anneaux est…", "un idéal", ["un sous-anneau unitaire", "un corps", "réduit à $\\{0\\}$ toujours"], "Idéal bilatère.")
    if p == 15:
        return T(r, "Le théorème de Lagrange affirme que…", "l'ordre d'un sous-groupe divise l'ordre du groupe", ["tout groupe est cyclique", "le groupe est abélien", "l'ordre d'un élément est $|G|$"], "$|H|\\mid|G|$.")
    if p == 16:
        return N(r, "Le groupe $\\mathbb Z/%d\\mathbb Z\\times\\mathbb Z/%d\\mathbb Z$ a pour cardinal :" % (k, a), k * a, "Produit des cardinaux.")
    return N(r, "Dans $\\mathbb Z/%d\\mathbb Z$, calcule $%d\\times%d$ (représentant dans $\\{0,\\dots,%d\\}$) :" % (n, a + 3, k + 5, n - 1), ((a + 3) * (k + 5)) % n, "Reste de la division par $%d$." % n)


U("Algebre 3", alg3, 18)


# ---------------------------------------------------------------- Analyse numérique 2
def num2(r, p):
    n, a, b = r.choice([2, 4, 5, 10]), ri(r, 1, 4), ri(r, 1, 6)
    h = Fraction(1, n)
    f = lambda x: x * x
    if p == 0:
        return N(r, "Méthode des trapèzes avec $n=%d$ pour $\\int_0^1x^2dx$ (arrondi à $0{,}0001$) :" % n, round(float(h * (f(0) + f(1)) / 2 + h * sum(f(i * h) for i in range(1, n))), 4), "$h\\left[\\frac{f_0+f_n}{2}+\\sum f_i\\right]$.")
    if p == 1:
        return N(r, "Simpson avec $n=2$ pour $\\int_0^1x^2dx$ :", Fraction(1, 3), "Simpson est exacte pour les polynômes de degré $\\le3$.")
    if p == 2:
        return N(r, "Euler explicite : $y'=y$, $y(0)=1$, $h=%s$. Calcule $y_1$ :" % fmt(float(h)), 1 + float(h), "$y_1=y_0+hf(y_0)$.")
    if p == 3:
        return N(r, "Euler explicite : $y'=%dy$, $y(0)=1$, $h=\\frac1{%d}$. Calcule $y_1$ (arrondi à $0{,}001$) :" % (a, n), round(1 + a / n, 3), "$1+h\\cdot%d$." % a)
    if p == 4:
        return N(r, "Ordre de la méthode d'Euler explicite :", 1, "Erreur globale en $O(h)$.")
    if p == 5:
        return N(r, "Ordre de la méthode de Runge-Kutta classique (RK4) :", 4, "Erreur globale en $O(h^4)$.")
    if p == 6:
        return N(r, "Ordre de la méthode de Simpson composée (erreur en $h^p$) : $p=$", 4, "Erreur en $O(h^4)$.")
    if p == 7:
        return N(r, "Ordre de la méthode des trapèzes composée (erreur en $h^p$) : $p=$", 2, "Erreur en $O(h^2)$.")
    if p == 8:
        return N(r, "Élimination de Gauss pour $\\begin{cases}x+y=%d\\\\2x+3y=%d\\end{cases}$ : valeur de $y$ (après $L_2\\leftarrow L_2-2L_1$) :" % (a + b, 2 * a + 3 * b), b, "$y=%d$ puis $x=%d$." % (b, a))
    if p == 9:
        return N(r, "Pivot de Gauss : la matrice $\\begin{pmatrix}2&1\\\\4&3\\end{pmatrix}$. Après $L_2\\leftarrow L_2-2L_1$, le nouveau coefficient $(2,2)$ vaut :", 1, "$3-2\\times1$.")
    if p == 10:
        return T(r, "Une matrice $A=LU$ : $L$ est…", "triangulaire inférieure à diagonale unité", ["triangulaire supérieure", "diagonale", "symétrique"], "Décomposition LU.")
    if p == 11:
        return N(r, "Jacobi : pour $4x+y=%d$, $x+3y=%d$ avec $(x_0,y_0)=(0,0)$, calcule $x_1$ (arrondi à $0{,}01$) :" % (4 * a + b, a + 3 * b), round((4 * a + b) / 4, 2), "$x_1=\\frac{b_1-a_{12}y_0}{a_{11}}$.")
    if p == 12:
        return T(r, "La méthode de Jacobi converge si la matrice est…", "à diagonale strictement dominante", ["non inversible", "nilpotente", "antisymétrique"], "Condition suffisante.")
    if p == 13:
        return N(r, "Norme infinie du vecteur $(%d,-%d,%d)$ :" % (a, b + 5, a + b), max(a, b + 5, a + b), "Maximum des valeurs absolues.")
    if p == 14:
        return N(r, "Norme $1$ du vecteur $(%d,-%d,%d)$ :" % (a, b, a + b), 2 * (a + b), "Somme des valeurs absolues.")
    if p == 15:
        return N(r, "Norme infinie de la matrice $\\begin{pmatrix}%d&%d\\\\-%d&%d\\end{pmatrix}$ (max des sommes des valeurs absolues par ligne) :" % (a, b, a + 1, b), max(a + b, a + 1 + b), "Norme $\\infty$ = max des sommes en lignes.")
    return T(r, "Le conditionnement d'une matrice $A$ est…", "$\\|A\\|\\,\\|A^{-1}\\|$", ["$\\det A$", "$\\operatorname{tr}A$", "$\\|A\\|+\\|A^{-1}\\|$"], "Mesure la sensibilité aux erreurs.")


U("Analyse numerique 2", num2, 17)


# ---------------------------------------------------------------- Statistique
def stat(r, p):
    n = ri(r, 4, 9)
    xs = [ri(r, 1, 12) for _ in range(n)]
    ys = [ri(r, 1, 12) for _ in range(n)]
    mx = Fraction(sum(xs), n)
    my = Fraction(sum(ys), n)
    vx = sum((x - mx) ** 2 for x in xs) / n
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / n
    lst = ";\\ ".join(map(str, xs))
    a, s2, n2, m = ri(r, 2, 10), ri(r, 4, 25), ri(r, 25, 200), ri(r, 5, 60)
    if p == 0:
        return N(r, "Moyenne de $%s$ (arrondie à $0{,}01$) :" % lst, round(float(mx), 2), "$\\frac1n\\sum x_i$.")
    if p == 1:
        return N(r, "Variance (population) de $%s$ (arrondie à $0{,}01$) :" % lst, round(float(vx), 2), "$\\frac1n\\sum(x_i-\\bar x)^2$.")
    if p == 2:
        return N(r, "Écart-type (population) de $%s$ (arrondi à $0{,}01$) :" % lst, round(math.sqrt(vx), 2), "$\\sigma=\\sqrt{V}$.")
    if p == 3:
        return N(r, "Variance non biaisée $s^2$ de $%s$ (arrondie à $0{,}01$) :" % lst, round(float(vx * n / (n - 1)), 2), "$s^2=\\frac{1}{n-1}\\sum(x_i-\\bar x)^2$.")
    if p == 4:
        return N(r, "Covariance de $x=%s$ et $y=%s$ (arrondie à $0{,}01$) :" % (lst, ";\\ ".join(map(str, ys))), round(float(cov), 2), "$\\frac1n\\sum(x_i-\\bar x)(y_i-\\bar y)$.")
    if p == 5:
        return N(r, "Pente de la droite de régression de $y$ en $x$ avec $\\operatorname{cov}=%s$ et $V(x)=%s$ (arrondie à $0{,}01$) :" % (fmt(round(float(cov), 2)), fmt(round(float(vx), 2))), round(float(cov) / float(vx), 2) if float(vx) else 0, "$a=\\frac{\\operatorname{cov}(x,y)}{V(x)}$.") if False else \
            N(r, "Droite de régression : $\\operatorname{cov}(x,y)=%d$ et $V(x)=%d$. Pente $a$ (arrondie à $0{,}01$) :" % (a * 4, 4), a, "$a=\\frac{\\operatorname{cov}}{V(x)}$.")
    if p == 6:
        return N(r, "Régression : $a=%d$, $\\bar x=%d$, $\\bar y=%d$. Ordonnée à l'origine $b=\\bar y-a\\bar x$ :" % (a, 2, 3 * a), a * 2 * 0 + 3 * a - 2 * a, "$b=\\bar y-a\\bar x$.") if False else \
            Nn(r, "Régression : $a=%d$, $\\bar x=%d$, $\\bar y=%d$. Calcule $b=\\bar y-a\\bar x$ :" % (a, 2, 5), 5 - 2 * a, "$b=\\bar y-a\\bar x$.")
    if p == 7:
        return N(r, "Intervalle de confiance à $95\\%%$ pour une moyenne : $\\bar x=%d$, $\\sigma=%d$, $n=%d$. Demi-largeur $1{,}96\\sigma/\\sqrt n$ (arrondie à $0{,}01$) :" % (m, 2 * a, n2), round(1.96 * 2 * a / math.sqrt(n2), 2), "$1{,}96\\frac{\\sigma}{\\sqrt n}$.")
    if p == 8:
        return N(r, "Estimateur de la proportion : $%d$ succès sur $%d$ essais. $\\hat p=$ (arrondi à $0{,}01$) :" % (m, m + n2), round(m / (m + n2), 2), "$\\frac{k}{n}$.")
    if p == 9:
        return T(r, "Une erreur de première espèce ($\\alpha$) consiste à…", "rejeter $H_0$ alors qu'elle est vraie", ["accepter $H_0$ alors qu'elle est fausse", "rejeter $H_1$ à raison", "mal mesurer"], "Définition.")
    if p == 10:
        return T(r, "La $p$-valeur est inférieure à $\\alpha$ : on…", "rejette $H_0$", ["accepte $H_0$", "ne conclut pas", "double $\\alpha$"], "Règle de décision.")
    if p == 11:
        return N(r, "Le coefficient de corrélation vaut $r=\\frac{\\operatorname{cov}}{\\sigma_x\\sigma_y}$. Pour $\\operatorname{cov}=%d$, $\\sigma_x=%d$, $\\sigma_y=%d$ : $r=$" % (a * a * 2, a, 2 * a), 1, "$\\frac{2a^2}{2a^2}=1$.")
    if p == 12:
        return N(r, "Étendue de $%s$ :" % lst, max(xs) - min(xs), "Max moins min.")
    if p == 13:
        sd = sorted(xs)
        med = sd[n // 2] if n % 2 else Fraction(sd[n // 2 - 1] + sd[n // 2], 2)
        return N(r, "Médiane de $%s$ :" % lst, float(med) if med.denominator != 1 else int(med) if isinstance(med, Fraction) else med, "On trie puis on prend la valeur centrale.") if True else None
    if p == 14:
        return N(r, "Si $X$ a pour variance $%d$, quelle est la variance de $%dX+3$ ?" % (s2, a), a * a * s2, "$V(aX+b)=a^2V(X)$.")
    if p == 15:
        return N(r, "$\\bar x=%d$ ; moyenne de $%dX+3$ :" % (m, a), a * m + 3, "$E(aX+b)=aE(X)+b$.")
    return T(r, "Le théorème central limite affirme que la moyenne empirique tend (en loi) vers…", "une loi normale", ["une loi uniforme", "une loi de Poisson", "une loi exponentielle"], "Pour $n$ grand.")


U("Statistique", stat, 17)


# ---------------------------------------------------------------- Géométrie (affine et euclidienne)
def geo(r, p):
    a, b, c, d, e, f = [ri(r, -5, 6) for _ in range(6)]
    u, v = (a, b, c), (d, e, f)
    if p == 0:
        return N(r, "Produit scalaire de $(%d,%d,%d)$ et $(%d,%d,%d)$ :" % (a, b, c, d, e, f), a * d + b * e + c * f, "$\\sum x_ix_i'$.") if True else None
    if p == 1:
        return N(r, "Norme au carré de $(%d,%d,%d)$ :" % (a, b, c), a * a + b * b + c * c, "$x^2+y^2+z^2$.")
    if p == 2:
        return Nn(r, "Produit vectoriel de $(%d,%d,%d)\\wedge(%d,%d,%d)$ : première composante :" % (a, b, c, d, e, f), b * f - c * e, "$u_2v_3-u_3v_2$.")
    if p == 3:
        return Nn(r, "Produit vectoriel de $(%d,%d,%d)\\wedge(%d,%d,%d)$ : deuxième composante :" % (a, b, c, d, e, f), c * d - a * f, "$u_3v_1-u_1v_3$.")
    if p == 4:
        return Nn(r, "Produit vectoriel de $(%d,%d,%d)\\wedge(%d,%d,%d)$ : troisième composante :" % (a, b, c, d, e, f), a * e - b * d, "$u_1v_2-u_2v_1$.")
    if p == 5:
        return YN(r, "Les vecteurs $(1,0,0)$ et $(0,%d,0)$ sont-ils orthogonaux ?" % (a or 1), True, "Produit scalaire nul.")
    if p == 6:
        return Nn(r, "Équation du plan de normale $(%d,%d,%d)$ passant par $(0,0,0)$ : valeur de $%dx+%dy+%dz$ en $(1,1,1)$ :" % (a, b, c, a, b, c), a + b + c, "On remplace dans le premier membre.")
    if p == 7:
        a1 = a or 3
        return N(r, "Distance du point $(%d,0,0)$ au plan $x=0$ :" % abs(a1), abs(a1), "Valeur absolue de l'abscisse.")
    if p == 8:
        return N(r, "Distance du point $(%d,%d)$ à la droite $x+y=0$ (arrondie à $0{,}01$) :" % (a, b), round(abs(a + b) / math.sqrt(2), 2), "$\\frac{|ax_0+by_0+c|}{\\sqrt{a^2+b^2}}$.")
    if p == 9:
        return Nn(r, "Barycentre de $(A,%d)$ et $(B,%d)$ avec $A(0)$, $B(%d)$ sur une droite (abscisse, arrondie à $0{,}01$) :" % (2, 3, 5 * d), round(3 * 5 * d / 5, 2), "$x_G=\\frac{2\\cdot0+3\\cdot5d}{5}$.") if False else \
            Nn(r, "Barycentre de $(A,2)$ et $(B,3)$ avec $x_A=0$ et $x_B=%d$ : abscisse de $G$ (arrondie à $0{,}01$) :" % (5 * d), round(3 * 5 * d / 5, 2), "$x_G=\\frac{2\\cdot0+3\\cdot%d}{5}$." % (5 * d))
    if p == 10:
        return T(r, "L'excentricité d'une ellipse vérifie…", "$0\\le e<1$", ["$e=1$", "$e>1$", "$e<0$"], "Ellipse : $e<1$.")
    if p == 11:
        return T(r, "L'excentricité d'une parabole vaut…", "$1$", ["$0$", "$2$", "$\\frac12$"], "Parabole : $e=1$.")
    if p == 12:
        return T(r, "L'excentricité d'une hyperbole est…", "$>1$", ["$<1$", "$=0$", "$=1$"], "Hyperbole : $e>1$.")
    if p == 13:
        A_, B_ = ri(r, 2, 9), ri(r, 2, 9)
        return N(r, "Aire de l'ellipse $\\frac{x^2}{%d}+\\frac{y^2}{%d}=1$ (coefficient de $\\pi$, demi-axes $a=%d$, $b=%d$) :" % (A_ * A_, B_ * B_, A_, B_), A_ * B_, "$\\pi ab$.")
    if p == 14:
        return N(r, "Rayon du cercle $x^2+y^2=%d$ :" % (c * c if c else 4), abs(c) or 2, "$r=\\sqrt{%d}$." % (c * c if c else 4))
    if p == 15:
        return Nn(r, "Le déterminant $\\begin{vmatrix}%d&%d\\\\%d&%d\\end{vmatrix}$ vaut :" % (a, b, d, e), a * e - b * d, "$ad-bc$.")
    if p == 16:
        return N(r, "Aire du parallélogramme engendré par $(%d,%d)$ et $(%d,%d)$ :" % (abs(a) + 1, 0, 0, abs(e) + 1), (abs(a) + 1) * (abs(e) + 1), "Valeur absolue du déterminant.")
    return T(r, "Une isométrie vectorielle du plan a un déterminant égal à…", "$\\pm1$", ["$0$", "$2$", "$\\frac12$"], "Conserve les longueurs.")


U("Geometrie", geo, 18)


# ---------------------------------------------------------------- Informatique 4 (structures de données, complexité, tris, arbres)
def info4(r, p):
    n, k = ri(r, 4, 40), ri(r, 2, 8)
    if p == 0:
        return N(r, "Nombre de comparaisons dans le pire cas d'une recherche séquentielle dans un tableau de $%d$ éléments :" % n, n, "$O(n)$.")
    if p == 1:
        return N(r, "Nombre maximal de comparaisons d'une recherche dichotomique dans un tableau trié de $%d$ éléments (arrondi) :" % (2 ** k - 1), k, "$\\lceil\\log_2(n+1)\\rceil=%d$." % k)
    if p == 2:
        return T(r, "La complexité du tri par insertion dans le pire cas est…", "$O(n^2)$", ["$O(n\\log n)$", "$O(n)$", "$O(\\log n)$"], "Deux boucles imbriquées.")
    if p == 3:
        return T(r, "La complexité du tri fusion est…", "$O(n\\log n)$", ["$O(n^2)$", "$O(n)$", "$O(2^n)$"], "Diviser pour régner.")
    if p == 4:
        return N(r, "Nombre de comparaisons du tri à bulles sur $%d$ éléments (pire cas, $\\frac{n(n-1)}{2}$) :" % n, n * (n - 1) // 2, "$\\frac{n(n-1)}{2}$.")
    if p == 5:
        return T(r, "Une pile suit le principe…", "LIFO (dernier entré, premier sorti)", ["FIFO", "aléatoire", "trié"], "Last In First Out.")
    if p == 6:
        return T(r, "Une file suit le principe…", "FIFO (premier entré, premier sorti)", ["LIFO", "aléatoire", "trié"], "First In First Out.")
    if p == 7:
        return N(r, "Dans une pile, on empile $%d$ éléments puis on en dépile $%d$. Combien reste-t-il d'éléments ?" % (n, k), n - k, "$n-k$.")
    if p == 8:
        return N(r, "Hauteur minimale d'un arbre binaire contenant $%d$ nœuds (hauteur = nombre de niveaux) :" % (2 ** k - 1), k, "$\\lceil\\log_2(n+1)\\rceil$.")
    if p == 9:
        return N(r, "Nombre maximal de feuilles d'un arbre binaire de hauteur $%d$ (racine au niveau $0$) :" % k, 2 ** k, "$2^h$.")
    if p == 10:
        return N(r, "Nombre de nœuds d'un arbre binaire complet de $%d$ niveaux :" % k, 2 ** k - 1, "$2^k-1$.")
    if p == 11:
        return T(r, "Le parcours en profondeur d'un graphe utilise naturellement…", "une pile", ["une file", "un tableau trié", "une table de hachage"], "DFS : pile ou récursion.")
    if p == 12:
        return T(r, "Le parcours en largeur d'un graphe utilise…", "une file", ["une pile", "un arbre AVL", "un tas"], "BFS : file.")
    if p == 13:
        return N(r, "Un graphe complet $K_{%d}$ a combien d'arêtes ?" % k, k * (k - 1) // 2, "$\\binom k2$.")
    if p == 14:
        return N(r, "Somme des degrés d'un graphe à $%d$ arêtes :" % n, 2 * n, "$2|E|$.")
    if p == 15:
        return T(r, "Une table de hachage permet une recherche en moyenne en…", "$O(1)$", ["$O(n)$", "$O(n^2)$", "$O(\\log n)$ garanti"], "Accès direct par la clé.")
    if p == 16:
        return N(r, "Combien d'éléments au maximum dans un tas binaire de hauteur $%d$ ? ($2^{h+1}-1$)" % k, 2 ** (k + 1) - 1, "$2^{h+1}-1$.")
    return T(r, "Dans un arbre binaire de recherche, le sous-arbre gauche contient…", "des valeurs plus petites que la racine", ["des valeurs plus grandes", "des valeurs quelconques", "uniquement des feuilles"], "Propriété d'ordre.")


U("Informatique 4", info4, 18)


# ---------------------------------------------------------------- Électromagnétisme
def em(r, p):
    I, rr, B, L, S, N_, R_, f = ri(r, 1, 20), ri(r, 1, 9), ri(r, 1, 9), ri(r, 1, 9), ri(r, 1, 9), ri(r, 10, 500), ri(r, 1, 20), ri(r, 1, 50)
    mu0 = 4e-7 * math.pi
    if p == 0:
        return N(r, "Champ créé à $%d$ cm d'un fil infini parcouru par $%d$ A, en µT ($B=\\frac{\\mu_0I}{2\\pi r}$, arrondi à $0{,}1$) :" % (rr * 10, I), round(2e-7 * I / (rr * 0.1) * 1e6, 1), "$B=\\frac{2\\times10^{-7}I}{r}$.", "µT")
    if p == 1:
        return N(r, "Force de Laplace sur un fil de $%d$ m parcouru par $%d$ A dans $B=%d$ T (perpendiculaire) :" % (L, I, B), L * I * B, "$F=BIL$.", "N")
    if p == 2:
        return N(r, "Flux d'un champ $B=%d$ T à travers une surface de $%d$ m² perpendiculaire :" % (B, S), B * S, "$\\Phi=BS$.", "Wb")
    if p == 3:
        return N(r, "Loi de Faraday : le flux varie de $%d$ Wb en $%d$ s. Valeur absolue de la f.é.m. :" % (S * 4, 4), S, "$|e|=\\frac{\\Delta\\Phi}{\\Delta t}$.", "V")
    if p == 4:
        return N(r, "Énergie magnétique d'une bobine de $L=%d$ H parcourue par $%d$ A (en J) :" % (2 * L, I), L * I * I, "$\\frac12LI^2$.", "J")
    if p == 5:
        return N(r, "Auto-induction : $L=%d$ H, $\\frac{dI}{dt}=%d$ A/s. Valeur absolue de la f.é.m. :" % (L, I), L * I, "$|e|=L\\frac{dI}{dt}$.", "V")
    if p == 6:
        return N(r, "Champ au centre d'une spire de rayon $%d$ cm parcourue par $%d$ A, en µT ($\\frac{\\mu_0I}{2R}$, arrondi à $0{,}1$) :" % (rr * 10, I), round(mu0 * I / (2 * rr * 0.1) * 1e6, 1), "$B=\\frac{\\mu_0I}{2R}$.", "µT")
    if p == 7:
        return N(r, "Champ dans un solénoïde de $%d$ spires/m parcouru par $%d$ A, en mT ($\\mu_0nI$, arrondi à $0{,}01$) :" % (N_ * 10, I), round(mu0 * N_ * 10 * I * 1e3, 2), "$B=\\mu_0nI$.", "mT")
    if p == 8:
        return N(r, "Vitesse de la lumière : $c=\\frac{1}{\\sqrt{\\varepsilon_0\\mu_0}}$. Longueur d'onde (en m) pour $f=%d$ MHz ($c=3\\times10^8$, arrondie à $0{,}01$) :" % (f * 10), round(3e8 / (f * 10 * 1e6), 2), "$\\lambda=\\frac cf$.", "m")
    if p == 9:
        return N(r, "Fréquence (en MHz) d'une onde de longueur d'onde $%d$ m ($c=3\\times10^8$) :" % (3 * rr), round(3e8 / (3 * rr) / 1e6, 2), "$f=\\frac c\\lambda$.", "MHz")
    if p == 10:
        return T(r, "L'équation de Maxwell-Gauss s'écrit…", "$\\operatorname{div}\\vec E=\\dfrac{\\rho}{\\varepsilon_0}$", ["$\\operatorname{div}\\vec B=\\rho$", "$\\operatorname{rot}\\vec E=\\rho$", "$\\vec E=\\vec B$"], "Première équation de Maxwell.")
    if p == 11:
        return T(r, "L'équation de Maxwell-Thomson (flux de $\\vec B$) s'écrit…", "$\\operatorname{div}\\vec B=0$", ["$\\operatorname{div}\\vec B=\\mu_0\\vec j$", "$\\operatorname{rot}\\vec B=0$ toujours", "$\\operatorname{div}\\vec E=0$ toujours"], "Pas de monopôle magnétique.")
    if p == 12:
        return T(r, "L'équation de Maxwell-Faraday s'écrit…", "$\\operatorname{rot}\\vec E=-\\dfrac{\\partial\\vec B}{\\partial t}$", ["$\\operatorname{rot}\\vec E=\\dfrac{\\partial\\vec B}{\\partial t}$", "$\\operatorname{div}\\vec E=0$", "$\\operatorname{rot}\\vec B=0$"], "Induction.")
    if p == 13:
        return T(r, "Le théorème d'Ampère s'écrit (régime permanent)…", "$\\oint\\vec B\\cdot d\\vec\\ell=\\mu_0I_{enlacé}$", ["$\\oint\\vec B\\cdot d\\vec S=\\mu_0I$", "$\\oint\\vec E\\cdot d\\vec\\ell=I$", "$\\vec B=\\mu_0I$"], "Circulation de $\\vec B$.")
    if p == 14:
        return N(r, "Un électron ($q=1{,}6\\times10^{-19}$ C) de vitesse $v=%d\\times10^{6}$ m/s dans $B=%d$ mT (perpendiculaire) subit une force de (en $10^{-15}$ N, arrondie à $0{,}01$) :" % (rr, B), round(1.6 * rr * B, 2), "$F=qvB=1{,}6\\times10^{-19}\\times%d\\times10^6\\times%d\\times10^{-3}$." % (rr, B), "10^-15 N")
    if p == 15:
        return N(r, "Vecteur de Poynting : $E=%d$ V/m, $B=%s$ T (en $10^{-3}$) ; module $\\frac{EB}{\\mu_0}$ : coefficient en kW/m² (arrondi à $0{,}01$) pour $E=300$ V/m et $B=10^{-6}$ T :" % (rr, "x") if False else "Intensité d'une onde plane dans le vide : $I=\\frac12\\varepsilon_0cE_0^2$. Pour $E_0=%d$ V/m, $I\\approx$ (en W/m², $\\varepsilon_0c=2{,}66\\times10^{-3}$, arrondie à $0{,}01$) :" % (10 * rr), round(0.5 * 2.66e-3 * (10 * rr) ** 2, 2), "$\\frac12\\varepsilon_0cE_0^2$.", "W/m²")
    if p == 16:
        return N(r, "Transformateur : primaire $%d$ spires sous $%d$ V, secondaire $%d$ spires. Tension secondaire :" % (100, 220, 100 * rr), 220 * rr, "$U_2=U_1\\frac{N_2}{N_1}$.", "V")
    return T(r, "La loi de Lenz affirme que le courant induit…", "s'oppose à la cause qui lui donne naissance", ["amplifie la variation de flux", "est toujours nul", "est toujours continu"], "Loi de modération.")


U("Electromagnetisme", em, 18)
