# -*- coding: utf-8 -*-
"""Licence 2 — semestre 3 : Topologie 1, Informatique 3, Analyse 3, Analyse 4, Probabilités 1, Analyse numérique 1, Mécanique du solide."""
from bv_core import *
from bv_c6c import Nn, rel_s
from bv_u1 import U


# ---------------------------------------------------------------- Topologie 1
def topo(r, p):
    x, y, a, b, c = ri(r, -9, 9), ri(r, -9, 9), ri(r, -9, 9), ri(r, -9, 9), ri(r, 1, 9)
    if p == 0:
        return N(r, "Dans $\\mathbb R$ muni de $d(x,y)=|x-y|$, calcule $d(%d,%d)$." % (x, y), abs(x - y), "Distance usuelle.")
    if p == 1:
        return N(r, "Dans $\\mathbb R^2$, $d_1\\big((%d,%d),(%d,%d)\\big)=|x-x'|+|y-y'|$ vaut :" % (x, y, a, b), abs(x - a) + abs(y - b), "Distance de Manhattan.")
    if p == 2:
        return N(r, "Dans $\\mathbb R^2$, $d_\\infty\\big((%d,%d),(%d,%d)\\big)=\\max(|x-x'|,|y-y'|)$ vaut :" % (x, y, a, b), max(abs(x - a), abs(y - b)), "Distance du maximum.")
    if p == 3:
        k = r.choice([(3, 4, 5), (5, 12, 13), (6, 8, 10)])
        return N(r, "Dans $\\mathbb R^2$ (norme euclidienne), $d\\big((0,0),(%d,%d)\\big)$ vaut :" % (k[0], k[1]), k[2], "$\\sqrt{%d^2+%d^2}$." % (k[0], k[1]))
    if p == 4:
        return T(r, "L'intervalle $]%d,%d[$ est dans $\\mathbb R$…" % (min(a, b) - 1, max(a, b) + 1), "ouvert", ["fermé", "ni ouvert ni fermé", "compact"], "Intervalle ouvert borné.")
    if p == 5:
        return T(r, "L'intervalle $[%d,%d]$ (avec $%d<%d$) est dans $\\mathbb R$…" % (min(a, b) - 1, max(a, b) + 1, min(a, b) - 1, max(a, b) + 1), "fermé et compact", ["ouvert", "ni ouvert ni fermé", "connexe non compact"], "Fermé borné = compact dans $\\mathbb R$.")
    if p == 6:
        return T(r, "L'intervalle $[%d,%d[$ est dans $\\mathbb R$…" % (a, a + c), "ni ouvert ni fermé", ["ouvert", "fermé", "compact"], "Une borne incluse, l'autre exclue.")
    if p == 7:
        return T(r, "L'adhérence de $]%d,%d[$ est…" % (a, a + c), M("[%d,%d]" % (a, a + c)), [M("]%d,%d[" % (a, a + c)), M("\\mathbb R"), M("\\{%d,%d\\}" % (a, a + c))], "On ajoute les bornes.")
    if p == 8:
        return T(r, "L'intérieur de $[%d,%d]$ est…" % (a, a + c), M("]%d,%d[" % (a, a + c)), [M("[%d,%d]" % (a, a + c)), M("\\emptyset"), M("\\{%d\\}" % a)], "On retire les bornes.")
    if p == 9:
        return N(r, "Le diamètre de la boule ouverte de rayon $%d$ dans $\\mathbb R$ (pour $|x-y|$) vaut :" % c, 2 * c, "Longueur de l'intervalle $]a-r,a+r[$.")
    if p == 10:
        return YN(r, "Une réunion quelconque d'ouverts est-elle un ouvert ?", True, "Axiome des topologies.")
    if p == 11:
        return YN(r, "Une intersection quelconque d'ouverts est-elle toujours un ouvert ?", False, "Seulement pour une intersection finie : $\\bigcap]-\\frac1n,\\frac1n[=\\{0\\}$.")
    if p == 12:
        return YN(r, "$\\mathbb Q$ est-il dense dans $\\mathbb R$ ?", True, "Entre deux réels il y a un rationnel.")
    if p == 13:
        return T(r, "Dans un espace métrique, une partie est compacte si…", "toute suite admet une sous-suite convergente dans la partie", ["elle est ouverte", "elle est infinie", "elle est connexe"], "Définition séquentielle.")
    if p == 14:
        return YN(r, "Une suite de Cauchy converge-t-elle toujours dans un espace métrique quelconque ?", False, "Seulement s'il est complet.")
    if p == 15:
        return YN(r, "$\\mathbb R$ est-il complet ?", True, "Toute suite de Cauchy converge.")
    if p == 16:
        return N(r, "La limite de la suite $u_n=\\frac{%d}{n}+%d$ dans $\\mathbb R$ vaut :" % (c, a), a, "$\\frac{c}{n}\\to0$.")
    if p == 17:
        return T(r, "Une application continue image d'un compact est…", "un compact", ["un ouvert", "un fermé non borné", "un connexe seulement"], "Propriété des fonctions continues.")
    return YN(r, "$[0,1]\\cup[2,3]$ est-il connexe ?", False, "Il est réunion de deux fermés disjoints non vides.")


U("Topologie 1", topo, 19)


# ---------------------------------------------------------------- Informatique 3 (C avancé : pointeurs, fonctions, structures)
def info3(r, p):
    n, k, a = ri(r, 2, 9), ri(r, 2, 6), ri(r, 3, 40)
    if p == 0:
        return T(r, "Quel opérateur donne l'adresse d'une variable `x` ?", "`&x`", ["`*x`", "`x->`", "`@x`"], "`&` = opérateur d'adresse.")
    if p == 1:
        return T(r, "Que fait `*p` si `p` est un pointeur sur `int` ?", "accède à l'entier pointé", ["donne l'adresse de `p`", "multiplie `p`", "déclare `p`"], "Déréférencement.")
    if p == 2:
        return N(r, "`int *p = T;` avec `int T[5]`. Que désigne `*(p + %d)` ? (indice de l'élément `T[...]`)" % k, k, "`*(p+k)` équivaut à `T[k]`.")
    if p == 3:
        return N(r, "Combien d'octets occupe typiquement un pointeur sur 64 bits ?", 8, "$64$ bits $=8$ octets.", "octets")
    if p == 4:
        return N(r, "`int T[%d]` : combien d'octets (si un `int` occupe 4 octets) ?" % a, 4 * a, "Taille $=n\\times4$.", "octets")
    if p == 5:
        return T(r, "Pour modifier une variable dans une fonction, on passe…", "son adresse (pointeur)", ["sa valeur", "son nom", "sa taille"], "Passage par adresse.")
    if p == 6:
        return N(r, "`int f(int x){ return x*x + 1; }` — que vaut `f(%d)` ?" % n, n * n + 1, "Substitution.")
    if p == 7:
        return N(r, "Fonction récursive `fact(n)` : que vaut `fact(%d)` ?" % (n % 6 + 1), math.factorial(n % 6 + 1), "$n!$.")
    if p == 8:
        return N(r, "Combien d'appels (au total) pour `fib(%d)` naïf avec `fib(0)=0, fib(1)=1` ? (nombre d'appels = $2F_{n+1}-1$)" % (k + 2), 2 * [0, 1, 1, 2, 3, 5, 8, 13, 21, 34][k + 3] - 1 if k + 3 < 10 else 0, "Arbre d'appels.") if False else \
            N(r, "Que vaut `fib(%d)` avec `fib(0)=0`, `fib(1)=1`, `fib(n)=fib(n-1)+fib(n-2)` ?" % (k + 3), [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55][k + 3], "Suite de Fibonacci.")
    if p == 9:
        return T(r, "Quel mot-clé définit une structure ?", "`struct`", ["`class`", "`record`", "`union` seulement"], "`struct Nom { ... };`")
    if p == 10:
        return T(r, "Pour accéder au champ `x` via un pointeur `p` sur une structure :", "`p->x`", ["`p.x` toujours", "`*p->x`", "`&p.x`"], "Opérateur flèche.")
    if p == 11:
        return N(r, "`struct { int a; int b; }` : taille minimale (en octets, `int` = 4) :", 8, "$4+4$.", "octets")
    if p == 12:
        return T(r, "Quelle fonction alloue dynamiquement de la mémoire ?", "`malloc`", ["`free`", "`printf`", "`sizeof`"], "`malloc(taille)`.")
    if p == 13:
        return T(r, "Quelle fonction libère la mémoire allouée par `malloc` ?", "`free`", ["`delete`", "`release`", "`clear`"], "`free(p)`.")
    if p == 14:
        return T(r, "Quelle fonction ouvre un fichier en C ?", "`fopen`", ["`open_file`", "`fread` seulement", "`fload`"], "`fopen(nom, mode)`.")
    if p == 15:
        return T(r, "Le mode `\"w\"` de `fopen` …", "crée ou écrase le fichier", ["lit le fichier", "ajoute à la fin", "supprime le fichier sans le créer"], "Écriture avec troncature.")
    if p == 16:
        return N(r, "`char s[] = \"bonjour\";` : combien d'octets occupe `s` ?", 8, "$7$ lettres $+$ `'\\0'`.", "octets")
    if p == 17:
        return N(r, "`strlen(\"%s\")` vaut :" % ("a" * a), a, "Nombre de caractères avant `'\\0'`.")
    return T(r, "L'instruction `#include <stdio.h>` est traitée par…", "le préprocesseur", ["le compilateur seulement", "l'éditeur de liens", "le débogueur"], "Directive `#`.")


U("Informatique 3", info3, 19)


# ---------------------------------------------------------------- Analyse 3 (suites et séries de fonctions — cours OMNIMATH)
def an3(r, p):
    a, k, n = ri(r, 1, 9), ri(r, 2, 6), ri(r, 2, 9)
    if p == 0:
        return N(r, "Limite simple de $f_n(x)=\\dfrac{x}{n+x}$ en $x=%d$ (quand $n\\to+\\infty$) :" % a, 0, "$\\frac{x}{n+x}\\to0$.")
    if p == 1:
        return N(r, "$f_n(x)=\\dfrac{nx}{1+n^2x^2}$. Valeur de $f_n\\left(\\dfrac1n\\right)$ :", 0.5, "$\\frac{1}{1+1}=\\frac12$.")
    if p == 2:
        return YN(r, "La suite $f_n(x)=\\dfrac{nx}{1+n^2x^2}$ converge-t-elle uniformément vers $0$ sur $[0,+\\infty[$ ?", False, "Avec $x_n=\\frac1n$ : $|f_n(x_n)|=\\frac12\\not\\to0$.")
    if p == 3:
        return YN(r, "$f_n(x)=\\dfrac{x}{n+x}$ converge-t-elle uniformément vers $0$ sur $[0,+\\infty[$ ?", False, "Avec $x_n=n$ : $f_n(n)=\\frac12$.")
    if p == 4:
        return YN(r, "$f_n(x)=\\dfrac{x}{n+x}$ converge-t-elle uniformément vers $0$ sur $[0,%d]$ ?" % a, True, "$\\sup\\le\\frac{%d}{n+%d}\\to0$." % (a, a))
    if p == 5:
        return T(r, "Si les $f_n$ sont continues et convergent uniformément vers $f$, alors $f$ est…", "continue", ["dérivable", "bornée seulement", "nulle"], "Théorème de continuité.")
    if p == 6:
        return T(r, "Si la limite simple d'une suite de fonctions continues n'est pas continue, alors…", "la convergence n'est pas uniforme", ["la convergence est normale", "la suite diverge simplement", "les $f_n$ sont discontinues"], "Contraposée du théorème.")
    if p == 7:
        return N(r, "Somme de la série géométrique $\\displaystyle\\sum_{n=0}^{+\\infty}x(1-x)^n$ pour $x=\\frac{1}{%d}$ (réponse :  $S(x)$) :" % (k + 1), 1, "$x\\cdot\\frac{1}{1-(1-x)}=1$ pour $x\\in]0,2[$.")
    if p == 8:
        return N(r, "Somme de $\\displaystyle\\sum_{n=0}^{+\\infty}x(1-x)^n$ en $x=0$ :", 0, "Tous les termes sont nuls en $0$.")
    if p == 9:
        return T(r, "La série $\\sum x(1-x)^n$ converge-t-elle uniformément sur $[0,2[$ ?", "non", ["oui", "oui, normalement", "seulement sur $\\mathbb R$"], "La somme est discontinue en $0$ alors que chaque terme est continu.")
    if p == 10:
        return T(r, "La convergence normale d'une série de fonctions implique…", "la convergence uniforme", ["la divergence", "la non continuité", "rien"], "$\\sum\\|u_n\\|_\\infty<\\infty\\Rightarrow$ CVU.")
    if p == 11:
        return N(r, "$\\displaystyle\\sum\\|u_n\\|_\\infty$ avec $\\|u_n\\|_\\infty=\\frac{1}{2^n}$ pour $n\\ge0$ : somme :", 2, "Série géométrique de raison $\\frac12$.")
    if p == 12:
        return N(r, "Pour $f_n(x)=\\sin(nx)e^{-nx^2}$, que vaut la limite simple en $x=0$ ?", 0, "$f_n(0)=0$.")
    if p == 13:
        return N(r, "Pour $x_n=\\frac{1}{\\sqrt n}$, que vaut $nx_n^2$ ?", 1, "$n\\times\\frac1n$.")
    if p == 14:
        return N(r, "Limite simple de $f_n(x)=\\ln(1+e^{-nx})$ pour $x>0$ :", 0, "$e^{-nx}\\to0$ donc $\\ln1=0$.")
    if p == 15:
        return N(r, "Limite simple de $f_n(0)=\\ln(1+e^{0})$ :", round(math.log(2), 4), "$\\ln2\\approx0{,}6931$.") if False else T(r, "Pour $f_n(x)=\\ln(1+e^{-nx})$, $f_n(0)=$", "$\\ln 2$", ["$0$", "$1$", "$\\ln 3$"], "$\\ln(1+1)$.")
    if p == 16:
        return N(r, "Rayon de convergence de $\\displaystyle\\sum\\frac{x^n}{%d^n}$ :" % (k + 1), k + 1, "$R=%d$." % (k + 1))
    if p == 17:
        return N(r, "Rayon de convergence de $\\displaystyle\\sum n!\\,x^n$ :", 0, "$\\frac{(n+1)!}{n!}\\to\\infty$ donc $R=0$.")
    return N(r, "Rayon de convergence de $\\displaystyle\\sum\\frac{x^n}{n!}$ (réponse : $0$ si fini, $1$ si infini) :", 1, "$R=+\\infty$.") if False else T(r, "Rayon de convergence de $\\displaystyle\\sum\\frac{x^n}{n!}$ :", "$+\\infty$", ["$0$", "$1$", "$e$"], "$\\frac{n!}{(n+1)!}\\to0$.")


U("Analyse 3", an3, 20)


# ---------------------------------------------------------------- Analyse 4 (calcul différentiel, intégrales doubles)
def an4(r, p):
    a, b, c, x, y = ri(r, 1, 6), ri(r, 1, 6), ri(r, 1, 6), ri(r, -3, 4), ri(r, -3, 4)
    if p == 0:
        return Nn(r, "$f(x,y)=%dx^2y+%dy^3$. Calcule $\\dfrac{\\partial f}{\\partial x}(%d,%d)$." % (a, b, x, y), 2 * a * x * y, "$\\partial_xf=2\\times%d\\,xy$." % a)
    if p == 1:
        return Nn(r, "$f(x,y)=%dx^2y+%dy^3$. Calcule $\\dfrac{\\partial f}{\\partial y}(%d,%d)$." % (a, b, x, y), a * x * x + 3 * b * y * y, "$\\partial_yf=%dx^2+%dy^2$." % (a, 3 * b))
    if p == 2:
        return Nn(r, "$f(x,y)=%dx+%dy+%d$. Composante $x$ du gradient :" % (a, b, c), a, "$\\nabla f=(%d,%d)$." % (a, b))
    if p == 3:
        return Nn(r, "$f(x,y)=x^2+y^2$. Norme au carré du gradient en $(%d,%d)$ :" % (x, y), 4 * (x * x + y * y), "$\\nabla f=(2x,2y)$.")
    if p == 4:
        return Nn(r, "$f(x,y)=%dx^2+%dxy+%dy^2$. Calcule $\\dfrac{\\partial^2f}{\\partial x\\partial y}$ :" % (a, b, c), b, "Dérivée croisée.")
    if p == 5:
        return Nn(r, "$f(x,y)=%dx^2+%dy^2$. Calcule le laplacien $\\Delta f$ :" % (a, b), 2 * a + 2 * b, "$\\partial_{xx}f+\\partial_{yy}f$.")
    if p == 6:
        return T(r, "Le théorème de Schwarz dit que si $f$ est $C^2$ alors…", "$\\partial_{xy}f=\\partial_{yx}f$", ["$\\partial_xf=\\partial_yf$", "$f$ est linéaire", "$\\nabla f=0$"], "Symétrie des dérivées secondes.")
    if p == 7:
        return N(r, "Calcule $\\displaystyle\\iint_{[0,%d]\\times[0,%d]}1\\,dx\\,dy$ :" % (a, b), a * b, "Aire du rectangle.")
    if p == 8:
        return N(r, "Calcule $\\displaystyle\\iint_{[0,%d]\\times[0,%d]}%d\\,x\\,dx\\,dy$ :" % (2 * a, b, c), c * 2 * a * a * b, "$\\int_0^{2a}cx\\,dx\\cdot b=c\\cdot2a^2b$.") if False else \
            N(r, "Calcule $\\displaystyle\\iint_{[0,%d]\\times[0,%d]}x\\,dx\\,dy$ :" % (2 * a, b), 2 * a * a * b, "$\\left[\\frac{x^2}{2}\\right]_0^{%d}\\times%d$." % (2 * a, b))
    if p == 9:
        return N(r, "Calcule $\\displaystyle\\iint_{[0,1]\\times[0,1]}(x+y)\\,dx\\,dy$ :", 1, "$\\frac12+\\frac12$.")
    if p == 10:
        return T(r, "Jacobien du passage en coordonnées polaires $(r,\\theta)$ :", "$r$", ["$r^2$", "$1$", "$\\theta$"], "$dx\\,dy=r\\,dr\\,d\\theta$.")
    if p == 11:
        return T(r, "Aire du disque de rayon $R=%d$ par intégrale double polaire :" % a, M("%d\\pi" % (a * a)), [M("%d\\pi" % (2 * a)), M("%d\\pi" % (a ** 3)), M("%d\\pi" % (a * a * 2))], "$\\int_0^{2\\pi}\\int_0^Rr\\,dr\\,d\\theta=\\pi R^2$.")
    if p == 12:
        return T(r, "Un point critique de $f$ vérifie…", "$\\nabla f=0$", ["$f=0$", "$\\Delta f=0$", "$\\partial_xf=\\partial_yf$ seulement"], "Annulation du gradient.")
    if p == 13:
        return Nn(r, "Point critique de $f(x,y)=x^2+y^2-%dx$ : abscisse :" % (2 * a), a, "$\\partial_xf=2x-%d=0$." % (2 * a))
    if p == 14:
        return T(r, "En un point critique, si $r\\,t-s^2>0$ et $r>0$ alors…", "c'est un minimum local", ["c'est un maximum local", "c'est un point selle", "on ne sait pas"], "Critère de Monge.")
    if p == 15:
        return T(r, "En un point critique, si $r\\,t-s^2<0$ alors…", "c'est un point selle (col)", ["c'est un minimum", "c'est un maximum", "la fonction est constante"], "Critère de Monge.")
    if p == 16:
        return Nn(r, "Dérivée de $t\\mapsto f(x(t),y(t))$ avec $f=xy$, $x=t$, $y=t^2$ en $t=%d$ :" % a, 3 * a * a, "$f=t^3$, $f'=3t^2$.")
    return N(r, "Dérivée directionnelle de $f(x,y)=%dx+%dy$ dans la direction $(1,0)$ :" % (a, b), a, "$\\nabla f\\cdot u=%d$." % a)


U("Analyse 4", an4, 18)


# ---------------------------------------------------------------- Probabilités 1 (cours : conditionnelles, Bayes, lois discrètes et continues)
def proba(r, p):
    pa, pb, pab = r.choice([(0.5, 0.4, 0.2), (0.6, 0.5, 0.3), (0.3, 0.2, 0.1), (0.7, 0.4, 0.28), (0.8, 0.5, 0.4)])
    n, k, pp = ri(r, 3, 8), ri(r, 0, 3), r.choice([0.2, 0.25, 0.3, 0.5])
    lam = r.choice([0.01, 0.002, 0.005, 0.1, 0.5, 2])
    if p == 0:
        return N(r, "$P(A\\cap B)=%s$ et $P(B)=%s$. Calcule $P(A\\,|\\,B)$ (arrondi à $0{,}001$)." % (fmt(pab), fmt(pb)), round(pab / pb, 3), "$P(A|B)=\\frac{P(A\\cap B)}{P(B)}$.")
    if p == 1:
        return N(r, "$P(A\\,|\\,B)=%s$ et $P(B)=%s$. Calcule $P(A\\cap B)$ (arrondi à $0{,}001$)." % (fmt(round(pab / pb, 3)), fmt(pb)), round(round(pab / pb, 3) * pb, 3), "$P(A\\cap B)=P(A|B)P(B)$.")
    if p == 2:
        return N(r, "$A$ et $B$ sont indépendants, $P(A)=%s$, $P(B)=%s$. Calcule $P(A\\cap B)$ (arrondi à $0{,}001$)." % (fmt(pa), fmt(pb)), round(pa * pb, 3), "$P(A)P(B)$.")
    if p == 3:
        return N(r, "$P(A)=%s$, $P(B)=%s$, $P(A\\cap B)=%s$. Calcule $P(A\\cup B)$ (arrondi à $0{,}01$)." % (fmt(pa), fmt(pb), fmt(pab)), round(pa + pb - pab, 2), "$P(A)+P(B)-P(A\\cap B)$.")
    if p == 4:
        return N(r, "Probabilités totales : $P(B_1)=%s$, $P(A|B_1)=0{,}5$, $P(B_2)=%s$, $P(A|B_2)=0{,}2$. Calcule $P(A)$ (arrondi à $0{,}001$)." % (fmt(pa), fmt(round(1 - pa, 2))), round(pa * 0.5 + (1 - pa) * 0.2, 3), "$\\sum P(A|B_i)P(B_i)$.")
    if p == 5:
        pm, se, fp = r.choice([(0.01, 0.99, 0.05), (0.02, 0.95, 0.1), (0.05, 0.9, 0.1), (0.1, 0.8, 0.2)])
        num = pm * se
        den = pm * se + (1 - pm) * fp
        return N(r, "Test médical : prévalence $%s$, sensibilité $%s$, taux de faux positifs $%s$. Probabilité d'être malade sachant le test positif (Bayes, arrondi à $0{,}001$) :" % (fmt(pm), fmt(se), fmt(fp)), round(num / den, 3), "$\\frac{P(T|M)P(M)}{P(T|M)P(M)+P(T|\\bar M)P(\\bar M)}$.")
    if p == 6:
        return T(r, "Dans la formule de Bayes, $P(B_i)$ s'appelle…", "la probabilité a priori", ["la vraisemblance", "l'évidence", "la probabilité a posteriori"], "Avant observation.")
    if p == 7:
        return T(r, "Dans la formule de Bayes, $P(B_i\\,|\\,A)$ s'appelle…", "la probabilité a posteriori", ["la probabilité a priori", "la vraisemblance", "l'évidence"], "Après observation de $A$.")
    if p == 8:
        return N(r, "$X\\sim\\mathcal B(%d,%s)$. Calcule $\\mathbb E(X)$ :" % (n * 4, fmt(pp)), n * 4 * pp, "$np$.")
    if p == 9:
        return N(r, "$X\\sim\\mathcal B(%d,%s)$. Calcule $\\mathbb V(X)$ (arrondi à $0{,}01$) :" % (n * 4, fmt(pp)), round(n * 4 * pp * (1 - pp), 2), "$np(1-p)$.")
    if p == 10:
        return N(r, "$X\\sim\\mathcal B(%d,%s)$. Calcule $P(X=0)$ (arrondi à $0{,}0001$) :" % (n, fmt(pp)), round((1 - pp) ** n, 4), "$(1-p)^n$.")
    if p == 11:
        return N(r, "Lois uniformes : $X\\sim\\mathcal U([0,%d])$. Calcule $\\mathbb E(X)$ :" % (2 * n), n, "$\\frac{a+b}{2}$.")
    if p == 12:
        return N(r, "$X\\sim\\mathcal U([0,%d])$. Calcule $P(X\\le%d)$ :" % (4 * n, n), 0.25, "$\\frac{%d}{%d}$." % (n, 4 * n))
    if p == 13:
        return N(r, "$X\\sim\\mathcal U([0,%d])$. Calcule $\\mathbb V(X)$ (arrondi à $0{,}01$) :" % (6 * k + 6), round((6 * k + 6) ** 2 / 12, 2), "$\\frac{(b-a)^2}{12}$.")
    if p == 14:
        return N(r, "$X\\sim\\mathcal E(\\lambda)$ avec $\\lambda=%s$. Calcule $\\mathbb E(X)$ :" % fmt(lam), round(1 / lam, 4), "$\\frac1\\lambda$.")
    if p == 15:
        t = r.choice([1, 2, 5])
        return N(r, "$X\\sim\\mathcal E(%s)$. Calcule $P(X>%d)$ (arrondi à $0{,}0001$) :" % (fmt(lam), t), round(math.exp(-lam * t), 4), "$e^{-\\lambda x}$.")
    if p == 16:
        return T(r, "Absence de mémoire de la loi exponentielle :", "$P(X>s+t\\,|\\,X>s)=P(X>t)$", ["$P(X>s+t)=P(X>s)+P(X>t)$", "$P(X>t)=0$", "$\\mathbb E(X)=\\lambda$"], "Propriété caractéristique.")
    if p == 17:
        z, phi = r.choice([(1, 0.8413), (2, 0.9772), (1.645, 0.95), (0, 0.5)])
        return N(r, "$X\\sim\\mathcal N(0,1)$. Sachant $\\Phi(%s)=%s$, calcule $P(X\\le-%s)$ (arrondi à $0{,}0001$) :" % (fmt(z), fmt(phi), fmt(z)), round(1 - phi, 4), "$\\Phi(-z)=1-\\Phi(z)$.")
    if p == 18:
        m, s = ri(r, 150, 180), ri(r, 4, 9)
        return N(r, "$X\\sim\\mathcal N(%d,%d^2)$. Quelle est la valeur centrée-réduite $z$ de $x=%d$ ?" % (m, s, m + 2 * s), 2, "$z=\\frac{x-m}{\\sigma}$.")
    if p == 19:
        return N(r, "Pour une loi normale, $P(|X-m|\\le2\\sigma)\\approx$ ? (en %, arrondi à $0{,}01$)", 95.45, "Règle $68-95-99{,}7$.", "%")
    return N(r, "$P(X=a)$ pour une variable à densité vaut :", 0, "L'intégrale d'un point est nulle.")


U("Probabilites 1", proba, 21)


# ---------------------------------------------------------------- Analyse numérique 1
def num1(r, p):
    a, b, c, tol = ri(r, 1, 5), ri(r, 6, 12), ri(r, 2, 9), r.choice([0.1, 0.01, 0.001, 1e-4])
    if p == 0:
        L = b - a
        return N(r, "Dichotomie sur $[%d,%d]$ : longueur de l'intervalle après $3$ itérations :" % (a, b), L / 8, "Chaque itération divise la longueur par $2$.")
    if p == 1:
        L = b - a
        return N(r, "Dichotomie sur $[%d,%d]$ : combien d'itérations pour atteindre une précision de $%s$ ? (plus petit $n$ tel que $\\frac{b-a}{2^n}\\le\\varepsilon$)" % (a, b, fmt(tol)), math.ceil(math.log2(L / tol)), "$n\\ge\\log_2\\frac{b-a}{\\varepsilon}$.")
    if p == 2:
        return N(r, "Méthode de Newton pour $f(x)=x^2-%d$ : à partir de $x_0=%d$, calcule $x_1$ (arrondi à $0{,}001$) :" % (c * c + 1, c + 1), round((c + 1) - ((c + 1) ** 2 - (c * c + 1)) / (2 * (c + 1)), 3), "$x_1=x_0-\\frac{f(x_0)}{f'(x_0)}$.")
    if p == 3:
        return T(r, "L'ordre de convergence de la méthode de Newton (racine simple) est…", "2 (quadratique)", ["1 (linéaire)", "3", "0,5"], "Convergence quadratique.")
    if p == 4:
        return T(r, "L'ordre de convergence de la dichotomie est…", "1 (linéaire)", ["2", "3", "quadratique"], "Convergence linéaire de rapport $\\frac12$.")
    if p == 5:
        return N(r, "Point fixe : $g(x)=\\frac{x}{2}+\\frac{%d}{x}$, calcule $g(%d)$ (arrondi à $0{,}001$)." % (c, c), round(c / 2 + 1, 3), "$g(x_0)$.")
    if p == 6:
        return T(r, "La méthode du point fixe $x_{n+1}=g(x_n)$ converge si…", "$|g'|<1$ au voisinage du point fixe", ["$g'=0$ partout", "$g$ est croissante seulement", "$|g'|>1$"], "$g$ contractante.")
    if p == 7:
        return N(r, "Interpolation linéaire de $f$ entre $(%d,%d)$ et $(%d,%d)$ : valeur en $x=%d$ :" % (0, a, 2, a + 2 * c, 1), a + c, "Milieu : moyenne des ordonnées.")
    if p == 8:
        return N(r, "Combien de points d'interpolation faut-il pour un polynôme de degré $%d$ ?" % c, c + 1, "$n+1$ points pour le degré $n$.")
    if p == 9:
        return N(r, "Polynôme de Lagrange : $L_0(x)=\\frac{(x-x_1)}{(x_0-x_1)}$ avec $x_0=%d$, $x_1=%d$. Valeur en $x=%d$ :" % (0, 2, 0), 1, "$L_0(x_0)=1$.")
    if p == 10:
        return N(r, "Erreur absolue entre $x=%s$ et son approximation $%s$ (arrondi à $0{,}001$) :" % ("3{,}1416", "3{,}14"), 0.002, "$|x-\\tilde x|=0{,}0016\\approx0{,}002$.") if False else N(r, "Erreur absolue entre la valeur exacte $%d$ et son approximation $%s$ :" % (10 * c, fmt(10 * c + 0.5)), 0.5, "$|x-\\tilde x|$.")
    if p == 11:
        return N(r, "Erreur relative (en %%) pour la valeur exacte $%d$ approchée par $%d$ :" % (10 * c, 10 * c + c), round(100 * c / (10 * c), 2), "$\\frac{|x-\\tilde x|}{|x|}\\times100$.", "%")
    if p == 12:
        return N(r, "Combien de chiffres significatifs exacts a $3{,}14$ comme approximation de $\\pi$ ?", 3, "$3$, $1$, $4$.")
    if p == 13:
        return N(r, "Différence divisée d'ordre $1$ : $f[x_0,x_1]$ avec $f(%d)=%d$, $f(%d)=%d$ :" % (0, a, 2, a + 4 * c), 2 * c, "$\\frac{f(x_1)-f(x_0)}{x_1-x_0}$.")
    if p == 14:
        return T(r, "Une matrice symétrique définie positive admet une décomposition…", "de Cholesky", ["de Jordan seulement", "en valeurs singulières uniquement", "aucune"], "$A=LL^T$.")
    if p == 15:
        return N(r, "Nombre d'opérations élémentaires (ordre) de la méthode de Gauss pour un système $n\\times n$ avec $n=%d$ : $\\approx\\frac{2n^3}{3}$ (arrondi à l'entier)" % (a * 3), round(2 * (a * 3) ** 3 / 3), "$\\frac23n^3$.")
    return N(r, "Méthode de la sécante entre $x_0=%d$ et $x_1=%d$ pour $f(x)=x-%d$ : $x_2=$" % (c, c + 2, c + 1), c + 1, "$f$ est affine : la sécante donne la racine exacte.")


U("Analyse numerique 1", num1, 17)


# ---------------------------------------------------------------- Mécanique du solide
def sol(r, p):
    M, Rr, w, a, d, m = ri(r, 1, 20), ri(r, 1, 9), ri(r, 1, 30), ri(r, 1, 9), ri(r, 1, 9), ri(r, 1, 9)
    if p == 0:
        return N(r, "Moment d'inertie d'un disque homogène de masse $%d$ kg et de rayon $%d$ m par rapport à son axe :" % (2 * M, Rr), M * Rr * Rr, "$I=\\frac12MR^2$.", "kg·m²")
    if p == 1:
        return N(r, "Moment d'inertie d'un cerceau de masse $%d$ kg et de rayon $%d$ m par rapport à son axe :" % (M, Rr), M * Rr * Rr, "$I=MR^2$.", "kg·m²")
    if p == 2:
        return N(r, "Moment d'inertie d'une sphère pleine de masse $%d$ kg et de rayon $%d$ m (par rapport à un diamètre) : (arrondi à $0{,}01$)" % (5 * M, Rr), round(2 / 5 * 5 * M * Rr * Rr, 2), "$I=\\frac25MR^2$.", "kg·m²")
    if p == 3:
        return N(r, "Moment d'inertie d'une barre de masse $%d$ kg et de longueur $%d$ m par rapport à son centre (arrondi à $0{,}01$) :" % (12 * M, d), round(12 * M * d * d / 12, 2), "$I=\\frac{ML^2}{12}$.", "kg·m²")
    if p == 4:
        return N(r, "Théorème de Huygens : $I_G=%d$ kg·m², $M=%d$ kg, distance entre axes $d=%d$ m. $I_\\Delta=$" % (M, m, a), M + m * a * a, "$I_\\Delta=I_G+Md^2$.", "kg·m²")
    if p == 5:
        return N(r, "Énergie cinétique de rotation : $I=%d$ kg·m², $\\omega=%d$ rad/s :" % (2 * M, w), M * w * w, "$E_c=\\frac12I\\omega^2$.", "J")
    if p == 6:
        return N(r, "Vitesse d'un point à la distance $%d$ m de l'axe d'un solide tournant à $\\omega=%d$ rad/s :" % (Rr, w), Rr * w, "$v=\\omega r$.", "m/s")
    if p == 7:
        return N(r, "Moment cinétique $L=I\\omega$ avec $I=%d$ kg·m², $\\omega=%d$ rad/s :" % (M, w), M * w, "$L=I\\omega$.", "kg·m²/s")
    if p == 8:
        return N(r, "Moment d'une force de $%d$ N à $%d$ m de l'axe (perpendiculaire) :" % (m * 5, Rr), m * 5 * Rr, "$\\mathcal M=Fd$.", "N·m")
    if p == 9:
        return N(r, "Accélération angulaire : moment $\\mathcal M=%d$ N·m, $I=%d$ kg·m² : $\\alpha=$" % (M * m, M), m, "$I\\alpha=\\mathcal M$.", "rad/s²")
    if p == 10:
        return N(r, "Centre d'inertie de deux masses $%d$ kg en $x=0$ et $%d$ kg en $x=%d$ m : abscisse de $G$ (arrondie à $0{,}01$) :" % (m, m, 2 * a), a, "$x_G=\\frac{m_1x_1+m_2x_2}{m_1+m_2}$.", "m")
    if p == 11:
        return N(r, "Centre d'inertie de masses $%d$ kg en $x=0$ et $%d$ kg en $x=%d$ m (abscisse arrondie à $0{,}01$) :" % (m, 3 * m, 4 * a), 3 * a, "$\\frac{3m\\cdot4a}{4m}$.", "m")
    if p == 12:
        return T(r, "Un solide indéformable est caractérisé par…", "des distances entre points qui restent constantes", ["une masse nulle", "un mouvement toujours rectiligne", "une vitesse uniforme"], "Définition.")
    if p == 13:
        return N(r, "Combien de degrés de liberté a un solide libre dans l'espace ?", 6, "$3$ translations + $3$ rotations.")
    if p == 14:
        return T(r, "La relation de Varignon : $\\vec v_B=\\vec v_A+\\ldots$", "$\\vec\\Omega\\wedge\\overrightarrow{AB}$", ["$\\vec\\Omega\\cdot\\overrightarrow{AB}$", "$\\overrightarrow{AB}$", "$\\vec a_A$"], "Champ des vitesses d'un solide : $\\vec v_B=\\vec v_A+\\vec\\Omega\\wedge\\overrightarrow{AB}$.")
    if p == 15:
        return N(r, "Un solide roule sans glisser : $v=%d$ m/s, rayon $%d$ m. $\\omega=$ (arrondi à $0{,}01$) :" % (m * Rr, Rr), m, "$\\omega=\\frac{v}{R}$.", "rad/s")
    if p == 16:
        return N(r, "Énergie cinétique totale d'un cylindre ($I=\\frac12MR^2$) qui roule sans glisser avec $M=%d$ kg, $v=%d$ m/s ($\\frac12Mv^2+\\frac12I\\omega^2=\\frac34Mv^2$), arrondie à $0{,}01$ :" % (4 * M, w), round(0.75 * 4 * M * w * w, 2), "$\\frac34Mv^2$.", "J")
    return T(r, "Pour un solide en rotation autour d'un axe fixe, le théorème du moment cinétique s'écrit…", "$I\\ddot\\theta=\\sum\\mathcal M_\\Delta$", ["$m\\ddot x=\\sum F$", "$I\\dot\\theta=0$", "$\\theta=\\omega t$ toujours"], "Équation du mouvement de rotation.")


U("Mecanique du solide", sol, 18)
