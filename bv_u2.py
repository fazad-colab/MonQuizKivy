# -*- coding: utf-8 -*-
"""Licence 1 — semestre 2 : Analyse 2, Algorithmique, Atomistique, Algèbre 2, Électricité, Algèbre linéaire 2, Optique géométrique, Informatique de base 2."""
from bv_core import *
from bv_c6c import Nn, rel_s
from bv_u1 import U


# ---------------------------------------------------------------- Analyse 2 (séries numériques, intégrales, équations différentielles)
def an2(r, p):
    a, b, k, n = ri(r, 2, 9), ri(r, 1, 9), ri(r, 2, 6), ri(r, 2, 6)
    q = Fraction(1, k + 1)
    if p == 0:
        return N(r, "Somme de la série géométrique $\\displaystyle\\sum_{n=0}^{+\\infty}\\left(\\frac{1}{%d}\\right)^n$ :" % (k + 1), Fraction(k + 1, k), "$\\frac{1}{1-q}$.")
    if p == 1:
        return N(r, "Somme de $\\displaystyle\\sum_{n=0}^{+\\infty}%d\\left(\\frac{1}{%d}\\right)^n$ :" % (a, k + 1), a * Fraction(k + 1, k), "$\\frac{a}{1-q}$.")
    if p == 2:
        return T(r, "La série $\\displaystyle\\sum\\frac{1}{n^{%s}}$ converge si et seulement si…" % fmt(Fraction(k, 2)), "$%s>1$ (ici : %s)" % (fmt(Fraction(k, 2)), "oui" if Fraction(k, 2) > 1 else "non"), ["l'exposant est $\\le1$", "l'exposant est négatif", "toujours"], "Série de Riemann : convergence $\\iff\\alpha>1$.") if False else \
            YN(r, "La série de Riemann $\\displaystyle\\sum_{n\\ge1}\\frac{1}{n^{%s}}$ converge-t-elle ?" % fmt(Fraction(k, 2)), Fraction(k, 2) > 1, "Convergence $\\iff\\alpha>1$ ; ici $\\alpha=%s$." % fmt(Fraction(k, 2)))
    if p == 3:
        return YN(r, "La série harmonique $\\displaystyle\\sum\\frac1n$ converge-t-elle ?", False, "Elle diverge.")
    if p == 4:
        return N(r, "Critère de d'Alembert pour $\\displaystyle\\sum\\frac{%d^n}{n!}$ : limite de $\\frac{u_{n+1}}{u_n}$ :" % a, 0, "$\\frac{%d}{n+1}\\to0<1$." % a)
    if p == 5:
        return Fraction and N(r, "Critère de d'Alembert pour $\\displaystyle\\sum\\frac{n}{%d^n}$ : limite de $\\frac{u_{n+1}}{u_n}$ :" % (k + 1), Fraction(1, k + 1), "$\\frac{n+1}{n}\\cdot\\frac{1}{%d}\\to\\frac{1}{%d}<1$." % (k + 1, k + 1))
    if p == 6:
        return T(r, "Si le terme général $u_n$ ne tend pas vers $0$, la série $\\sum u_n$…", "diverge", ["converge", "converge absolument", "est alternée"], "Condition nécessaire de convergence.")
    if p == 7:
        return N(r, "Primitive : $\\displaystyle\\int_0^1 %dx^{%d}\\,dx$ :" % (a, n), Fraction(a, n + 1), "$\\left[\\frac{%dx^{%d}}{%d}\\right]_0^1$." % (a, n + 1, n + 1))
    if p == 8:
        return T(r, "Une primitive de $\\dfrac{1}{x}$ sur $]0,+\\infty[$ est…", "$\\ln x$", ["$-\\dfrac1{x^2}$", "$e^x$", "$\\dfrac{x^2}{2}$"], "Classique.")
    if p == 9:
        return T(r, "Intégration par parties : $\\int u\\,v'=$", "$uv-\\int u'v$", ["$u'v-uv'$", "$uv+\\int u'v$", "$\\int u'\\int v'$"], "Formule d'IPP.")
    if p == 10:
        return N(r, "Calcule $\\displaystyle\\int_1^{+\\infty}\\frac{1}{x^{%d}}\\,dx$ :" % (k + 1), Fraction(1, k), "$\\left[-\\frac{1}{%d x^{%d}}\\right]_1^{+\\infty}=\\frac{1}{%d}$." % (k, k, k))
    if p == 11:
        return N(r, "Solution de $y'=%dy$ avec $y(0)=%d$ : valeur de $y(0)$ ... donne $y(1)/y(0)$ arrondi à $0{,}01$." % (1, b) if False else "L'équation $y'=y$, $y(0)=%d$ a pour solution $y(x)=%d\\,e^{x}$. Calcule $y(0)$." % (b, b), b, "$e^0=1$.")
    if p == 12:
        return T(r, "Les solutions de $y'+%dy=0$ sont…" % a, "$y=C\\,e^{-%dx}$" % a, ["$y=C\\,e^{%dx}$" % a, "$y=C\\,x^{%d}$" % a, "$y=C-%dx$" % a], "$y'=-ay$.")
    if p == 13:
        return T(r, "L'équation $y''+%dy=0$ ($%d>0$) a pour solutions de type…" % (k * k, k * k), "$A\\cos(%dx)+B\\sin(%dx)$" % (k, k), ["$Ae^{%dx}+Be^{-%dx}$" % (k, k), "$Ax+B$", "$Ae^{%dx}$" % k], "Équation caractéristique $r^2=-%d$." % (k * k))
    if p == 14:
        return N(r, "Équation caractéristique de $y''-%dy'+%dy=0$ : somme des racines :" % (a + b, a * b), a + b, "$r^2-%dr+%d=0$ : racines $%d$ et $%d$." % (a + b, a * b, a, b))
    if p == 15:
        return YN(r, "La série alternée $\\displaystyle\\sum\\frac{(-1)^n}{n}$ converge-t-elle ?", True, "Critère spécial des séries alternées.")
    if p == 16:
        return YN(r, "L'intégrale $\\displaystyle\\int_0^1\\frac{dx}{x}$ converge-t-elle ?", False, "Elle diverge en $0$.")
    if p == 17:
        return N(r, "Développement limité de $e^x$ à l'ordre $2$ : coefficient de $x^2$ (en fraction) :", Fraction(1, 2), "$\\frac{x^2}{2!}$.")
    return N(r, "Rayon de convergence de $\\displaystyle\\sum\\frac{x^n}{%d^n}$ :" % (k + 1), k + 1, "$R=\\lim\\left|\\frac{a_n}{a_{n+1}}\\right|=%d$." % (k + 1))


U("Analyse 2", an2, 19)


# ---------------------------------------------------------------- Algorithmique (TD d'algorithmique MM1/PC1)
def algo(r, p):
    a, b, c, n = ri(r, 5, 60), ri(r, 2, 9), ri(r, 1, 9), ri(r, 3, 12)
    if p == 0:
        return N(r, "Algorithme : `a ← %d Div %d`. Que vaut `a` ?" % (a, b), a // b, "`Div` est la division entière.")
    if p == 1:
        return N(r, "Algorithme : `a ← %d Mod %d`. Que vaut `a` ?" % (a, b), a % b, "`Mod` donne le reste.")
    if p == 2:
        return T(r, "`'t' < 'w'` vaut…", "Vrai", ["Faux", "0", "Erreur"], "Comparaison alphabétique : t avant w.")
    if p == 3:
        return T(r, "`'A' < 'a'` vaut…", "Vrai", ["Faux", "Erreur", "indéfini"], "Code ASCII de 'A' = 65 < 97.")
    if p == 4:
        return T(r, "Expression équivalente à `0 < x < 3` :", "`x > 0 Et x < 3`", ["`x > 0 Ou x < 3`", "`Non (x > 0)`", "`x < 0 Et x > 3`"], "Les deux conditions à la fois.")
    if p == 5:
        return T(r, "Expression équivalente à `Non (x >= 0)` :", "`x < 0`", ["`x > 0`", "`x <= 0`", "`x = 0`"], "Négation de $\\ge$ : $<$.")
    if p == 6:
        return T(r, "`Non (Note < 0 Ou Note > 20)` équivaut à…", "`Note >= 0 Et Note <= 20`", ["`Note >= 0 Ou Note <= 20`", "`Note < 0 Et Note > 20`", "`Note > 20`"], "Lois de De Morgan.")
    if p == 7:
        return N(r, "Un algorithme calcule `S ← 0 ; Pour i de 1 à %d faire S ← S + i`. Que vaut `S` ?" % n, n * (n + 1) // 2, "$\\frac{n(n+1)}{2}$.")
    if p == 8:
        return N(r, "`Pour i de 1 à %d faire Afficher(\"Bonjour\")` : combien d'affichages ?" % n, n, "Une fois par itération.")
    if p == 9:
        return N(r, "`i ← 1 ; Tant que i <= %d faire i ← i + 1` : quelle est la valeur de `i` à la fin ?" % n, n + 1, "On sort quand `i > n`.")
    if p == 10:
        return N(r, "Montant HT $%d$ KMF > $200\\,000$ ? Réduction 15 %% puis TVA 20 %% : TTC pour HT $=%d$ (réponse entière, HT multiple de $100$)." % (300000, 300000) if False else "Un montant HT de $%d\\,000$ KMF dépasse $200\\,000$ : réduction de $15\\%%$ puis TVA de $20\\%%$. Quel est le TTC ? (en KMF)" % (n * 100 + 100), (n * 100000 + 100000) * 0.85 * 1.2, "$HT\\times0{,}85\\times1{,}2$.", "KMF")
    if p == 11:
        return T(r, "L'algorithme `Si note > 10 alors Afficher(\"validé\") sinon Afficher(\"non validé\")` affiche pour `note = 10` :", "non validé", ["validé", "rien", "erreur"], "$10>10$ est faux.")
    if p == 12:
        return T(r, "Pour permuter A et B on utilise…", "une variable auxiliaire", ["l'opérateur Mod", "une boucle Pour", "une division"], "`T ← A ; A ← B ; B ← T`.")
    if p == 13:
        x = ri(r, -9, 9) or 4
        return N(r, "Algorithme de la valeur absolue : `Si x < 0 alors x ← -x`. Pour `x = %d`, le résultat vaut :" % x, abs(x), "On inverse le signe si négatif.")
    if p == 14:
        return N(r, "Le plus grand de $%d$, $%d$, $%d$ :" % (a, b * 7, c * 5), max(a, b * 7, c * 5), "On compare les trois.")
    if p == 15:
        return N(r, "Catégorie d'un enfant : « poussin » de 6 à 7 ans, « pupille » de 8 à 9 ans, « minime » de 10 à 11 ans. Pour $%d$ ans, quel est l'âge limite haut de sa catégorie ? (réponse : borne haute)" % (6 + (n % 6)), [7, 7, 9, 9, 11, 11][n % 6], "Selon la tranche d'âge.")
    if p == 16:
        return N(r, "Mois en lettres : si l'utilisateur tape $%d$, quel est le numéro du mois suivant ?" % (n % 12 + 1), (n % 12 + 1) % 12 + 1, "Numéro suivant (après 12 on revient à 1).")
    if p == 17:
        return N(r, "`Tant que` : `n ← %d ; s ← 0 ; Tant que n > 0 faire s ← s + n ; n ← n - 2`. Que vaut `s` ? (n pair)" % (2 * (n // 2) or 2), sum(range(2 * (n // 2) or 2, 0, -2)), "On additionne $n, n-2,\\dots,2$.")
    if p == 18:
        return N(r, "Combien de fois la boucle `Répéter … jusqu'à x > %d` s'exécute-t-elle si `x` part de $1$ et augmente de $1$ ?" % n, n + 1, "Elle s'arrête quand $x=%d$ après $%d$ passages." % (n + 1, n)) if False else N(r, "Une boucle `Répéter … Jusqu'à i > %d` avec `i` partant de $1$ et augmentant de $1$ s'exécute combien de fois ?" % n, n, "Tant que $i\\le%d$ : $%d$ passages." % (n, n))
    return N(r, "Nombre de comparaisons pour trouver le maximum de $%d$ nombres :" % n, n - 1, "On compare chaque élément au maximum courant.")


U("Algorithmique", algo, 20)


# ---------------------------------------------------------------- Atomistique
SYMB = ["H", "He", "Li", "Be", "B", "C", "N", "O", "F", "Ne", "Na", "Mg", "Al", "Si", "P", "S", "Cl", "Ar", "K", "Ca"]
SOUS = [("1s", 2), ("2s", 2), ("2p", 6), ("3s", 2), ("3p", 6), ("4s", 2), ("3d", 10), ("4p", 6)]


def config(Z):
    out, rest = [], Z
    for nm, cap in SOUS:
        t = min(cap, rest)
        if t:
            out.append((nm, t))
        rest -= t
        if rest <= 0:
            break
    return out


def atom(r, p):
    Z = ri(r, 3, 20)
    n, l = ri(r, 1, 5), ri(r, 0, 3)
    cf = config(Z)
    txt = " ".join("%s^{%d}" % (a, b) for a, b in cf)
    val = sum(e for nm, e in cf if int(nm[0]) == max(int(x[0]) for x, _ in cf))
    if p == 0:
        return T(r, "Configuration électronique de l'élément de numéro atomique $Z=%d$ :" % Z, M(txt), [M(" ".join("%s^{%d}" % (a, min(b + 1, 2 if a.endswith("s") else 6)) for a, b in cf[:-1]) + " %s^{%d}" % (cf[-1][0], cf[-1][1] + 1)), M(" ".join("%s^{%d}" % (a, b) for a, b in cf[:-1]) + " %s^{%d}" % (cf[-1][0], max(1, cf[-1][1] - 1))), M("1s^{%d}" % Z)], "On remplit : 1s, 2s, 2p, 3s, 3p, 4s, 3d… (règle de Klechkowski).")
    if p == 1:
        return N(r, "Combien d'électrons de valence pour $Z=%d$ ? (électrons de la couche la plus externe)" % Z, val, "Couche externe : $n=%d$." % max(int(x[0]) for x, _ in cf))
    if p == 2:
        return N(r, "Nombre maximal d'électrons sur la couche $n=%d$ :" % min(n, 4), 2 * min(n, 4) ** 2, "$2n^2$.")
    if p == 3:
        return N(r, "Nombre maximal d'électrons dans une sous-couche $l=%d$ :" % l, 2 * (2 * l + 1), "$2(2l+1)$.")
    if p == 4:
        return N(r, "Pour $n=%d$, combien de valeurs de $l$ sont possibles ?" % n, n, "$l=0,\\dots,n-1$.")
    if p == 5:
        return N(r, "Pour $l=%d$, combien de valeurs de $m_l$ ?" % l, 2 * l + 1, "$m_l=-l,\\dots,+l$.")
    if p == 6:
        n2 = ri(r, 1, 5)
        return N(r, "Énergie de l'atome d'hydrogène au niveau $n=%d$ (en eV, arrondie à $0{,}01$) :" % n2, round(-13.6 / n2 ** 2, 2), "$E_n=-\\frac{13{,}6}{n^2}$.", "eV")
    if p == 7:
        n2 = ri(r, 1, 5)
        return N(r, "Rayon de Bohr de l'orbite $n=%d$ en Å ($a_0=0{,}529$ Å, arrondi à $0{,}001$) :" % n2, round(0.529 * n2 * n2, 3), "$r_n=a_0n^2$.", "Å")
    if p == 8:
        return N(r, "Énergie du photon émis entre les niveaux $n=%d$ et $n=%d$ de l'hydrogène (en eV, arrondie à $0{,}01$) :" % (3, 2), round(13.6 * (1 / 4 - 1 / 9), 2), "$\\Delta E=13{,}6\\left(\\frac1{n_f^2}-\\frac1{n_i^2}\\right)$.", "eV")
    if p == 9:
        return N(r, "Un noyau a $%d$ protons et $%d$ neutrons. Quel est son nombre de masse $A$ ?" % (Z, Z + 1), 2 * Z + 1, "$A=Z+N$.")
    if p == 10:
        return N(r, "Un atome a $A=%d$ et $Z=%d$. Combien de neutrons ?" % (2 * Z + 3, Z), Z + 3, "$N=A-Z$.")
    if p == 11:
        return N(r, "Un ion $X^{%d+}$ de numéro atomique $Z=%d$ possède combien d'électrons ?" % (2, Z), Z - 2, "On enlève $2$ électrons.")
    if p == 12:
        return T(r, "L'élément $Z=%d$ appartient à la période…" % Z, str(max(int(x[0]) for x, _ in cf)), [str(max(int(x[0]) for x, _ in cf) + 1), str(max(1, max(int(x[0]) for x, _ in cf) - 1)), "0"], "Période = $n$ de la couche externe.")
    if p == 13:
        return T(r, "Le principe de Pauli dit que…", "deux électrons d'un atome n'ont pas les mêmes 4 nombres quantiques", ["les électrons occupent d'abord les sous-couches vides", "l'énergie est minimale toujours", "$n$ peut valoir $0$"], "Principe d'exclusion.")
    if p == 14:
        return T(r, "La règle de Hund dit que…", "dans une sous-couche, on place d'abord un électron par case avec des spins parallèles", ["on remplit d'abord les couches externes", "tous les électrons ont le même spin ", "la configuration est toujours $ns^2$"], "Multiplicité maximale.")
    if p == 15:
        return N(r, "Longueur d'onde d'un photon de $%d$ eV (en nm, $\\lambda=\\frac{1240}{E}$, arrondie à $0{,}1$) :" % (n + 1), round(1240 / (n + 1), 1), "$\\lambda(\\text{nm})=\\frac{1240}{E(\\text{eV})}$.", "nm")
    if p == 16:
        return N(r, "Les isotopes d'un élément ont le même nombre de…", 0, "") if False else T(r, "Des isotopes ont le même nombre de…", "protons", ["neutrons", "nucléons", "masse"], "Même $Z$, $A$ différent.")
    return T(r, "L'électronégativité augmente généralement…", "de gauche à droite dans une période", ["de droite à gauche dans une période", "de haut en bas dans un groupe", "avec le numéro de période"], "Tendance du tableau périodique.")


U("Atomistique", atom, 18)


# ---------------------------------------------------------------- Algèbre 2 (polynômes, structures)
def alg2(r, p):
    a, b, c, n = ri(r, 1, 6), ri(r, 1, 6), ri(r, 1, 9), ri(r, 3, 15)
    r1, r2 = ri(r, -4, 5), ri(r, -4, 5)
    if r1 == r2:
        r2 += 1
    P = "X^{2}%s%s" % (("-%d" % (r1 + r2) if r1 + r2 > 0 else "+%d" % -(r1 + r2)) + "X" if r1 + r2 else "", ("+%d" % (r1 * r2) if r1 * r2 > 0 else "-%d" % -(r1 * r2)) if r1 * r2 else "")
    if p == 0:
        return N(r, "Quel est le reste de la division euclidienne de $X^{2}+%d$ par $X-%d$ ?" % (c, a), a * a + c, "Reste $=P(%d)$." % a)
    if p == 1:
        return Nn(r, "Quel est le reste de la division de $%s$ par $X-%d$ ?" % (P, r1), r1 * r1 - (r1 + r2) * r1 + r1 * r2, "Reste $=P(%d)=0$ car $%d$ est racine." % (r1, r1)) if False else N(r, "Quel est le reste de la division de $%s$ par $X-%d$ ?" % (P, r1), 0, "$%d$ est racine, donc le reste est nul." % r1)
    if p == 2:
        return Nn(r, "Quelle est la somme des racines de $%s$ ?" % P, r1 + r2, "$-\\frac ba$.")
    if p == 3:
        return Nn(r, "Quel est le produit des racines de $%s$ ?" % P, r1 * r2, "$\\frac ca$.")
    if p == 4:
        return N(r, "Quel est l'ordre de $\\bar 1$ dans $(\\mathbb Z/%d\\mathbb Z,+)$ ?" % n, n, "$\\bar1$ engendre le groupe.")
    if p == 5:
        d = math.gcd(a + 1, n)
        return N(r, "Quel est l'ordre de $\\bar{%d}$ dans $(\\mathbb Z/%d\\mathbb Z,+)$ ?" % (a + 1, n), n // d, "Ordre $=\\frac{n}{\\operatorname{PGCD}(k,n)}$.")
    if p == 6:
        return N(r, "Combien de générateurs a $(\\mathbb Z/%d\\mathbb Z,+)$ ? (indicatrice d'Euler $\\varphi(%d)$)" % (n, n), sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1), "Les $k$ premiers avec $n$.")
    if p == 7:
        return YN(r, "$\\bar{%d}$ est-il inversible dans $\\mathbb Z/%d\\mathbb Z$ ?" % (a + 1, n), math.gcd(a + 1, n) == 1, "Inversible $\\iff\\operatorname{PGCD}=1$.")
    if p == 8:
        return N(r, "Un groupe fini $G$ est d'ordre $%d$. Quel est l'ordre maximal d'un sous-groupe propre ? (Lagrange : plus grand diviseur strict)" % (2 * n), n, "Plus grand diviseur strict de $%d$ : $%d$." % (2 * n, n)) 
    if p == 9:
        return YN(r, "$(\\mathbb Z,\\times)$ est-il un groupe ?", False, "$2$ n'a pas d'inverse dans $\\mathbb Z$.")
    if p == 10:
        return YN(r, "$(\\mathbb Z/%d\\mathbb Z,+,\\times)$ est-il un corps ?" % n, premier(n), "Corps $\\iff n$ premier.")
    if p == 11:
        return N(r, "Quel est le degré de $(X^{2}+X)(X^{3}+%d)$ ?" % c, 5, "$\\deg(PQ)=\\deg P+\\deg Q$.")
    if p == 12:
        return N(r, "Combien de racines (réelles ou complexes, comptées avec multiplicité) a un polynôme de degré $%d$ ?" % n, n, "Théorème de d'Alembert-Gauss.")
    if p == 13:
        return N(r, "Calcule $\\operatorname{PGCD}(X^{2}-1,\\ X-1)$ (évalué en $X=2$, polynôme unitaire) :", 1, "$X-1$ divise $X^2-1$ : PGCD $=X-1$, valeur en $2$ : $1$.")
    if p == 14:
        return T(r, "La décomposition en éléments simples de $\\dfrac{1}{X(X+1)}$ est…", "$\\dfrac1X-\\dfrac1{X+1}$", ["$\\dfrac1X+\\dfrac1{X+1}$", "$\\dfrac{1}{X^2}-\\dfrac1{X}$", "$\\dfrac{2}{X}-\\dfrac1{X+1}$"], "Par identification.")
    if p == 15:
        return N(r, "Combien d'éléments a le groupe symétrique $S_{%d}$ ?" % min(a + 2, 6), math.factorial(min(a + 2, 6)), "$|S_n|=n!$.")
    if p == 16:
        return T(r, "Un morphisme de groupes $f:G\\to H$ est injectif si et seulement si…", "$\\ker f=\\{e\\}$", ["$\\operatorname{Im}f=H$", "$f$ est constant", "$G=H$"], "Critère du noyau.")
    return Nn(r, "Valeur de $%s$ en $X=%d$ :" % (P, r1 + r2), (r1 + r2) ** 2 - (r1 + r2) * (r1 + r2) + r1 * r2, "$X^2-SX+P$ en $X=S$ vaut $P=%d$." % (r1 * r2)) if False else Nn(r, "Valeur de $%s$ en $X=0$ :" % P, r1 * r2, "On lit le terme constant.")


U("Algebre 2", alg2, 18)


# ---------------------------------------------------------------- Électricité
def elec(r, p):
    R1, R2, U_, I, C, L = ri(r, 2, 50), ri(r, 2, 50), ri(r, 3, 48), ri(r, 1, 10), ri(r, 1, 100), ri(r, 1, 100)
    if p == 0:
        return N(r, "Une résistance de $%d\\ \\Omega$ est parcourue par $%d$ A. Quelle est la tension ?" % (R1, I), R1 * I, "$U=RI$.", "V")
    if p == 1:
        return N(r, "Résistance équivalente de $%d\\ \\Omega$ et $%d\\ \\Omega$ en série :" % (R1, R2), R1 + R2, "On additionne.", "Ω")
    if p == 2:
        return N(r, "Résistance équivalente de deux résistances de $%d\\ \\Omega$ en parallèle :" % (2 * R1), R1, "$\\frac{R}{2}$.", "Ω")
    if p == 3:
        return N(r, "Puissance dissipée par $%d\\ \\Omega$ sous $%d$ A :" % (R1, I), R1 * I * I, "$P=RI^2$.", "W")
    if p == 4:
        return N(r, "Un diviseur de tension : $E=%d$ V, $R_1=%d\\ \\Omega$, $R_2=%d\\ \\Omega$. Tension aux bornes de $R_2$ (en V, arrondi à $0{,}01$) :" % (U_, R1, R2), round(U_ * R2 / (R1 + R2), 2), "$U_2=E\\frac{R_2}{R_1+R_2}$.", "V")
    if p == 5:
        return N(r, "Constante de temps d'un circuit RC avec $R=%d\\ \\text{k}\\Omega$ et $C=%d\\ \\mu\\text{F}$ (en ms) :" % (R1, C), R1 * C, "$\\tau=RC=%d\\times10^3\\times%d\\times10^{-6}$ s." % (R1, C), "ms")
    if p == 6:
        return N(r, "Constante de temps d'un circuit RL avec $L=%d$ mH et $R=%d\\ \\Omega$ (en ms, arrondi à $0{,}01$) :" % (L, R1), round(L / R1, 2), "$\\tau=\\frac{L}{R}$.", "ms")
    if p == 7:
        return N(r, "Valeur efficace d'une tension sinusoïdale d'amplitude $%d$ V (en V, arrondie à $0{,}01$) :" % (U_ * 2), round(U_ * 2 / math.sqrt(2), 2), "$U_{eff}=\\frac{U_{max}}{\\sqrt2}$.", "V")
    if p == 8:
        return N(r, "Impédance (module) d'une bobine de $%d$ mH à $f=\\frac{1000}{2\\pi}$ Hz ($\\omega=1000$ rad/s), en $\\Omega$ :" % L, L, "$Z_L=L\\omega=%d\\times10^{-3}\\times1000$." % L, "Ω")
    if p == 9:
        return N(r, "Impédance (module) d'un condensateur de $%d$ µF à $\\omega=1000$ rad/s, en $\\Omega$ (arrondie à $0{,}1$) :" % C, round(1e6 / (C * 1000), 1), "$Z_C=\\frac{1}{C\\omega}$.", "Ω")
    if p == 10:
        return N(r, "Fréquence de résonance d'un circuit LC avec $L=1$ H et $C=\\frac{1}{4\\pi^2}$ F :", 1, "$f_0=\\frac{1}{2\\pi\\sqrt{LC}}=1$ Hz.", "Hz")
    if p == 11:
        return T(r, "Loi des nœuds : en un nœud…", "la somme des courants entrants égale la somme des courants sortants", ["la somme des tensions est nulle", "le courant est nul", "la tension est maximale"], "Loi de Kirchhoff.")
    if p == 12:
        return T(r, "Loi des mailles : dans une maille…", "la somme algébrique des tensions est nulle", ["la somme des courants est nulle", "la puissance est nulle", "les résistances sont égales"], "Loi de Kirchhoff.")
    if p == 13:
        return N(r, "Énergie dissipée par un récepteur de $%d$ W pendant $%d$ s :" % (R1, I), R1 * I, "$E=Pt$.", "J")
    if p == 14:
        return N(r, "Un générateur de f.é.m. $%d$ V et de résistance interne $%d\\ \\Omega$ débite $%d$ A. Tension à ses bornes :" % (U_ + 30, 1, I), U_ + 30 - I, "$U=E-rI$.", "V")
    if p == 15:
        return N(r, "Théorème de Thévenin : $E_{th}=%d$ V et $R_{th}=%d\\ \\Omega$ ; courant dans une charge de $%d\\ \\Omega$ (arrondi à $0{,}01$ A) :" % (U_, R1, R2), round(U_ / (R1 + R2), 2), "$I=\\frac{E_{th}}{R_{th}+R}$.", "A")
    if p == 16:
        return N(r, "Un condensateur de $%d$ µF est chargé sous $%d$ V. Charge en µC :" % (C, I), C * I, "$Q=CU$.", "µC")
    return T(r, "Dans un circuit RLC série à la résonance, le courant est…", "maximal", ["nul", "minimal", "déphasé de $90^\\circ$"], "À la résonance $Z=R$ (minimale).")


U("Electricite", elec, 18)


# ---------------------------------------------------------------- Algèbre linéaire 2 (cours : réduction des endomorphismes)
def al2(r, p):
    l1, l2, l3 = ri(r, -4, 6), ri(r, -4, 6), ri(r, -4, 6)
    if l1 == l2:
        l2 += 1
    a, b = ri(r, 1, 5), ri(r, 1, 5)
    Mdiag = "\\begin{pmatrix}%d&%d\\\\0&%d\\end{pmatrix}" % (l1, a, l2)
    if p == 0:
        return Nn(r, "Valeurs propres de $%s$ : quelle est la plus grande ?" % Mdiag, max(l1, l2), "Matrice triangulaire : valeurs propres sur la diagonale.")
    if p == 1:
        return Nn(r, "La trace de $%s$ vaut :" % Mdiag, l1 + l2, "Somme des valeurs propres.")
    if p == 2:
        return Nn(r, "Le déterminant de $%s$ vaut :" % Mdiag, l1 * l2, "Produit des valeurs propres.")
    if p == 3:
        return YN(r, "La matrice $%s$ (avec $%d\\ne%d$) est-elle diagonalisable ?" % (Mdiag, l1, l2), True, "Deux valeurs propres distinctes en dimension $2$.")
    if p == 4:
        return YN(r, "La matrice $\\begin{pmatrix}%d&1\\\\0&%d\\end{pmatrix}$ est-elle diagonalisable ?" % (l1, l1), False, "Une seule valeur propre $%d$ avec $\\dim E=1<2$ : non diagonalisable." % l1)
    if p == 5:
        return Nn(r, "Polynôme caractéristique de $\\begin{pmatrix}%d&0\\\\0&%d\\end{pmatrix}$ évalué en $X=0$ :" % (l1, l2), l1 * l2, "$\\chi(0)=\\det(A)=%d$." % (l1 * l2))
    if p == 6:
        return N(r, "Pour une matrice $3\\times3$ de polynôme caractéristique $-(X-2)^3$, quelle est la multiplicité algébrique de la valeur propre $2$ ?", 3, "Exposant de $(X-2)$.")
    if p == 7:
        return T(r, "On a toujours : $1\\le\\dim E_\\lambda\\le$…", "la multiplicité algébrique $m_\\lambda$", ["$\\det A$", "la trace de $A$", "$n^2$"], "Encadrement fondamental.")
    if p == 8:
        return T(r, "Le théorème de Cayley-Hamilton affirme que…", "$\\chi_A(A)=0$", ["$\\chi_A(0)=0$", "$A$ est toujours diagonalisable", "$\\det A=\\operatorname{tr}A$"], "Le polynôme caractéristique annule la matrice.")
    if p == 9:
        return YN(r, "Le polynôme minimal divise-t-il toujours le polynôme caractéristique ?", True, "Conséquence de Cayley-Hamilton.")
    if p == 10:
        return N(r, "Si $A=PDP^{-1}$ avec $D=\\operatorname{diag}(%d,%d)$, que vaut la trace de $A^{2}$ ?" % (l1, l2), l1 * l1 + l2 * l2, "$\\operatorname{tr}A^2=\\lambda_1^2+\\lambda_2^2$.")
    if p == 11:
        k = ri(r, 2, 5)
        return N(r, "Si $A=PDP^{-1}$ avec $D=\\operatorname{diag}(%d,%d)$, la plus grande valeur propre de $A^{%d}$ est :" % (abs(l1) + 1, abs(l2) + 1 + 7, k), (abs(l2) + 8) ** k if abs(l2) + 8 > abs(l1) + 1 else (abs(l1) + 1) ** k, "$D^k=\\operatorname{diag}(\\lambda_i^k)$.")
    if p == 12:
        return N(r, "Un bloc de Jordan $J_3(\\lambda)$ a combien de $1$ sur la surdiagonale ?", 2, "Un bloc de taille $p$ a $p-1$ uns.")
    if p == 13:
        return N(r, "Un endomorphisme nilpotent $N$ de $\\mathbb R^3$ vérifie $N^3=0$ et $N^2\\ne0$. Quel est son indice de nilpotence ?", 3, "Plus petit $k$ tel que $N^k=0$.")
    if p == 14:
        return YN(r, "Un endomorphisme de $\\mathbb C^n$ est-il toujours trigonalisable ?", True, "Le polynôme caractéristique est scindé sur $\\mathbb C$.")
    if p == 15:
        return N(r, "$u$ vérifie $(u-%d\\,\\mathrm{id})(u-%d\\,\\mathrm{id})=0$ avec $%d\\ne%d$. Quel est le nombre de valeurs propres possibles ?" % (l1, l2, l1, l2), 2, "Racines du polynôme annulateur : $%d$ et $%d$." % (l1, l2))
    if p == 16:
        return Nn(r, "Racines de $X^{2}-%dX+%d$ : la plus petite est :" % (l1 + l2, l1 * l2), min(l1, l2), "Somme $%d$, produit $%d$." % (l1 + l2, l1 * l2))
    return N(r, "Somme des dimensions des sous-espaces propres d'une matrice diagonalisable $n\\times n$ ($n=%d$) :" % (a + 2), a + 2, "$=n$.")


U("Algebre lineaire 2", al2, 18)


# ---------------------------------------------------------------- Optique géométrique
def opt(r, p):
    n1, n2 = r.choice([1.0, 1.0, 1.33, 1.5]), r.choice([1.5, 1.33, 1.7, 2.0])
    f, d = ri(r, 5, 40), ri(r, 6, 100)
    if p == 0:
        return N(r, "Vitesse de la lumière dans un milieu d'indice $n=%s$ ($c=3\\times10^8$ m/s) en $10^8$ m/s (arrondi à $0{,}01$) :" % fmt(n2), round(3 / n2, 2), "$v=\\frac cn$.", "10^8 m/s")
    if p == 1:
        return T(r, "Loi de Snell-Descartes pour la réfraction :", "$n_1\\sin i_1=n_2\\sin i_2$", ["$n_1\\cos i_1=n_2\\cos i_2$", "$i_1=i_2$", "$n_1 i_1=n_2 i_2$"], "Deuxième loi de Descartes.")
    if p == 2:
        return N(r, "Un rayon passe de l'air ($n=1$) à un milieu d'indice $2$ avec $i_1=30^\\circ$. Quel est $\\sin i_2$ ?", 0.25, "$\\sin i_2=\\frac{1\\times0{,}5}{2}$.")
    if p == 3:
        return N(r, "Angle limite verre-air ($n=2$) : $\\sin\\theta_\\ell=\\frac{1}{n}$. Quelle est la valeur de $\\theta_\\ell$ en degrés ?", 30, "$\\sin\\theta=\\frac12$.", "°")
    if p == 4:
        return N(r, "Vergence d'une lentille de distance focale $f'=%d$ cm (en dioptries, arrondie à $0{,}01$) :" % f, round(100 / f, 2), "$V=\\frac1{f'}$ avec $f'$ en m.", "δ")
    if p == 5:
        return N(r, "Distance focale d'une lentille de vergence $%d$ δ (en cm, arrondie à $0{,}1$) :" % (f // 4 + 1), round(100 / (f // 4 + 1), 1), "$f'=\\frac{1}{V}$.", "cm")
    if p == 6:
        dd = f * 2
        return N(r, "Lentille mince convergente de $f'=%d$ cm. Objet à $%d$ cm devant elle. Position de l'image $\\overline{OA'}$ (en cm) :" % (f, dd), dd, "$\\frac{1}{OA'}-\\frac{1}{OA}=\\frac1{f'}$ avec $OA=-%d$ : $OA'=%d$." % (dd, dd), "cm")
    if p == 7:
        return N(r, "Un objet est à $2f'$ d'une lentille convergente. Le grandissement vaut :", -1, "$\\gamma=\\frac{OA'}{OA}=\\frac{2f'}{-2f'}$.") 
    if p == 8:
        return T(r, "Un objet placé entre le foyer objet et une lentille convergente donne une image…", "virtuelle, droite et agrandie", ["réelle, renversée et agrandie", "réelle, droite et réduite", "virtuelle, renversée et réduite"], "Principe de la loupe.")
    if p == 9:
        return N(r, "Une lentille divergente de $f'=-%d$ cm a une vergence de (en dioptries, arrondie à $0{,}01$) :" % f, round(-100 / f, 2), "$V=1/f'<0$.", "δ")
    if p == 10:
        return N(r, "Un miroir plan donne l'image d'un objet situé à $%d$ cm devant lui à quelle distance derrière le miroir ?" % d, d, "Symétrie par rapport au miroir.", "cm")
    if p == 11:
        return N(r, "Angle de réflexion d'un rayon arrivant sous $%d^\\circ$ sur un miroir (par rapport à la normale) :" % (d % 80 + 5), d % 80 + 5, "Première loi de Descartes : $r=i$.", "°")
    if p == 12:
        return N(r, "Grandissement : $\\overline{A'B'}=%d$ cm et $\\overline{AB}=%d$ cm (même sens). $\\gamma=$" % (2 * f, f), 2, "$\\gamma=\\frac{\\overline{A'B'}}{\\overline{AB}}$.")
    if p == 13:
        return N(r, "Deux lentilles minces accolées de vergences $%d$ δ et $%d$ δ ont pour vergence :" % (f // 5 + 1, f // 10 + 1), f // 5 + f // 10 + 2, "Les vergences s'ajoutent.", "δ")
    if p == 14:
        return T(r, "Le phénomène de réflexion totale se produit quand la lumière passe…", "d'un milieu plus réfringent à un milieu moins réfringent avec $i>\\theta_\\ell$", ["de l'air au verre", "dans le vide", "sous incidence normale"], "Condition $n_1>n_2$ et $i>\\theta_\\ell$.")
    return N(r, "L'angle d'incidence est $0^\\circ$ (incidence normale). Quel est l'angle de réfraction ?", 0, "Le rayon n'est pas dévié.", "°")


U("Optique Geometrique", opt, 16, 5)


# ---------------------------------------------------------------- Informatique de base 2
def ib2(r, p):
    n, k = ri(r, 5, 250), ri(r, 3, 12)
    if p == 0:
        return T(r, "Convertis $%d$ (décimal) en binaire." % n, "$%s$" % bin(n)[2:], ["$%s$" % bin(n + 1)[2:], "$%s$" % bin(n - 1 if n > 1 else 3)[2:], "$%s$" % bin(n * 2)[2:]], "Divisions successives par $2$.")
    if p == 1:
        return N(r, "Convertis $%s$ (binaire) en décimal." % bin(n)[2:], n, "On additionne les puissances de $2$.")
    if p == 2:
        return T(r, "Convertis $%d$ (décimal) en hexadécimal." % n, "$%s$" % format(n, "X"), ["$%s$" % format(n + 1, "X"), "$%s$" % format(n + 16, "X"), "$%s$" % format(n * 2 if n * 2 != n else n + 3, "X")], "Divisions par $16$.")
    if p == 3:
        return N(r, "Convertis l'hexadécimal $%s$ en décimal." % format(n, "X"), n, "$\\sum d_i\\,16^i$.")
    if p == 4:
        return N(r, "Combien de valeurs peut-on coder avec $%d$ bits ?" % k, 2 ** k, "$2^n$.")
    if p == 5:
        return N(r, "Combien de bits faut-il au minimum pour coder $%d$ valeurs distinctes ?" % (2 ** k + 1), k + 1, "$\\lceil\\log_2N\\rceil$.")
    if p == 6:
        return N(r, "$%d$ Ko valent combien d'octets (base $1024$) ?" % k, k * 1024, "$1$ Ko $=1024$ octets.", "octets")
    if p == 7:
        return N(r, "$%d$ octets contiennent combien de bits ?" % k, 8 * k, "$1$ octet $=8$ bits.", "bits")
    if p == 8:
        return T(r, "Quelle porte logique donne $1$ seulement si les deux entrées valent $1$ ?", "ET (AND)", ["OU (OR)", "NON (NOT)", "OU exclusif (XOR)"], "Table de vérité du ET.")
    if p == 9:
        return N(r, "$1\\ \\text{XOR}\\ 1$ vaut :", 0, "Le XOR vaut $1$ si les entrées sont différentes.")
    if p == 10:
        return N(r, "Quel est le code ASCII (décimal) du caractère `a` ?", 97, "`a` $=97$, `A` $=65$.")
    if p == 11:
        return T(r, "Quel composant exécute les instructions d'un programme ?", "le processeur (CPU)", ["la RAM", "le disque dur", "la carte son"], "Unité centrale de traitement.")
    if p == 12:
        return T(r, "La mémoire vive (RAM) est…", "volatile", ["permanente", "en lecture seule", "optique"], "Elle s'efface à l'extinction.")
    if p == 13:
        return T(r, "Quelle extension désigne un fichier exécutable Windows ?", ".exe", [".txt", ".png", ".docx"], "Fichier exécutable.")
    if p == 14:
        return N(r, "Le complément à $2$ sur $8$ bits de $%d$ donne le nombre négatif… Quelle est la plus petite valeur représentable sur $8$ bits (complément à 2) ?" % k, -128, "$-2^{7}$.")
    if p == 15:
        return T(r, "Un octet est…", "un groupe de $8$ bits", ["un groupe de $4$ bits", "$1000$ bits", "un caractère Unicode"], "Définition.")
    if p == 16:
        return N(r, "Débit : $%d$ Mo à $%d$ Mo/s : temps de transfert (en s, arrondi à $0{,}1$) :" % (k * 10, k), 10, "$\\frac{%d}{%d}$." % (k * 10, k), "s")
    return T(r, "Le protocole utilisé pour afficher les pages web est…", "HTTP", ["FTP", "SMTP", "SSH"], "HyperText Transfer Protocol.")


U("Informatique de base 2", ib2, 18)
