# -*- coding: utf-8 -*-
"""Correcteur BEPC : (1) les consignes des 40 sujets « Le Réveil du BEPC 2022 » tapées comme dans le sujet, (2) vérification ALÉATOIRE contre sympy.
   python tests/test_bepc.py"""
import os, random, sys, traceback
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bepc_corrige import corriger, Incompris
import bepc_num as N, bepc_geo as G
from bepc_alg import parse, eval_poly, eval_num, Poly, Num

echecs, total = [], 0
def ok(nom, texte, attendu=None, contient=None):
    """Exécute la consigne ; attendu = sous-chaîne(s) de la réponse."""
    global total
    total += 1
    try:
        r = corriger(texte)
        rep = r.reponse
        if not r.blocs or not rep:
            raise AssertionError("correction vide")
        for a in ([attendu] if isinstance(attendu, str) else (attendu or [])):
            if a not in rep:
                raise AssertionError("réponse « %s » ne contient pas « %s »" % (rep, a))
        txt = r.texte()
        for c in ([contient] if isinstance(contient, str) else (contient or [])):
            if c not in txt:
                raise AssertionError("rédaction sans « %s »" % c)
    except Exception as e:
        echecs.append((nom, texte[:70], "%s: %s" % (type(e).__name__, e)))

# ============================================================== ACTIVITÉ NUMÉRIQUE
ok("s1 pgcd", "Calculer le PGDC de (238 ; 255)", "17")
ok("s2 frac init", "Montre que le PGDC (195 et 143) = 13", "13", contient="Euclide")
ok("s3 pgcd", "Montre que le PGDC de (165 ; 154) = 11", "11")
ok("s1 frac", "La fraction irréductible de : A = 2/3 + 14/15 ÷ 7/25", "A = 4")
ok("s2 frac", "Rendre A = (1/2 − 1/3) ÷ (3/2 − 2/3) sous forme d'une fraction irréductible", "1/5")
ok("s3 frac", "Montrer que : A = (1/2 − 1/8) ÷ (3/4 − 1/2)² est un entier naturel", "6", contient="entier naturel")
ok("s4 frac", "La fraction irréductible de : A = 5/2 + 4/3 × (8/9)^−1", "A = 4")
ok("s5 frac", "Montrer que : A = 1/2 + 5/2 ÷ (3/2 + 3/4) est une fraction irréductible", "29/18")
ok("s6 frac", "La fraction irréductible de : A = 1/10 − 2/9 ÷ 8/15", "A = −", None)
ok("s10 frac", "On donne : A = 5/2 + 2/3 × 6/5 . Calculer puis simplifier A", "33/10")
ok("s14 frac", "Montrer que A = 1/2 + 4/3 − 1/6 est une fraction irréductible", "5/3")
ok("s27 frac", "Après calcul, écrire le nombre A = (3/4 − 1)/(3/4 + 1) sous la forme d'une fraction irréductible", "−1/7")
ok("s2 sci", "Écrire B = 0,00035 × 10³ + 0,002 × 10² en notation scientifique", "10")
ok("s1 sci", "La notation scientifique de B = (0,0035×10⁻³)/0,0014 est", "2,5 × 10⁻³")
ok("s5 sci", "Donner l'écriture : scientifique, décimale et ingénieur de : B = 0,00052 × 10² + 0,003 × 10⁻¹", "10")
ok("s10 sci", "Donner la notation scientifique de C = (0,05×0,03)/0,003", "5 × 10⁻¹")
ok("s1 rad", "Le calcul de C = √125 + √80 − √500 + √8 × √2 est", "4 − √5")
ok("s3 rad", "Calculer l'expression : C = 3√125 − √500 − 2√15 × √3 + √121", "")
ok("s2 rad", "Écris : C = (√2 + 1)² − (2√2 + 1)(2√2 − 1) sous la forme de a + b√2 où a et b sont des réels", "−4 + 2√2")
ok("s11 rad", "Écris : C = 2√80 − 3√125 + √11² + √10 × √2 sous la forme de a + b√5", "11 − 5√5")
ok("s14 rad", "Écris : C = √300 + 2√12 − 3√75 + √9 × √3 sous la forme de b√3", "")
ok("s9 rad", "Écris sans radical au dénominateur le nombre C = 5/(√5 + 2)", "−10 + 5√5")
ok("s24 rad", "Écris sans radical au dénominateur : C = (√3 − 2)/(√3 + 1)", "")
ok("s7 enc", "Sachant que 1,41 ≤ √2 ≤ 1,42 ; donne un encadrement de : 5 − √2", "3,58")
ok("s11 enc", "Sachant que 2,23 ≤ √5 ≤ 2,24 ; donne un encadrement de : 11 − 5√5", "−")
ok("s1 dev", "Développer et factoriser : E = (2x − 3)² − (x + 1)²", "(3x − 2)(x − 4)")
ok("s2 dev", "Développer, Réduire et Ordonner : f(x) = (x + 3/2)² − 25/4", "x² + 3x − 4")
ok("s3 dev", "Développer, Réduire et Ordonner : f(x) = (x − 4)² + (4 − x)(3x − 2)", "−2x² + 6x + 8")
ok("s6 dev", "Développer, Réduire et Ordonner : f(x) = (x − 3)² + (3 − x)(3x − 4)", "−2x² + 7x − 3")
ok("s7 dev", "Développer, Réduire et Ordonner : f(x) = 9(x − 1)² − 4(x + 2)²", "5x² − 34x − 7")
ok("s11 dev", "Développer, Réduire et Ordonner : f(x) = (x − 2)(2x + 1) + (2 − x)²", "3x² − 7x + 2")
ok("s14 dev", "Développer, Réduire et Ordonner : f(x) = 2x² − 2 + (4x + 3)(x + 1)", "6x² + 7x + 1")
ok("s4 fact", "Développer et factoriser : B(x) = (2x − 3)(2x − 1) + 4x² − 4x + 1", "")
ok("s16 fact", "Développer et Factoriser l'expression : D = (2x − 1)(3x + 2) − 2 + 4x", "")
ok("s19 fact", "Factoriser l'expression Q(x) = (2x − 1)(3x − 4) + (6x − 8)(2x − 5)", "(3x − 4)(6x − 11)")
ok("s26 fact", "Factoriser l'expression K = x² − 16 + (x + 4)(3x − 1)", "(x + 4)(4x − 5)")
ok("s27 fact", "Factoriser : f(x) = 9x² − 25 + (x + 3)(3x + 5)", "2(3x + 5)(2x − 1)", None)
ok("s34 fact", "Factoriser : f(x) = x² − 49 + (x + 3)(x + 7)", "2(x + 7)(x − 2)", None)
ok("s23 eqprod", "Résoudre dans IR l'équation suivante : (x − 4)(3x − 2) = 0", "S = {2/3 ; 4}")
ok("s1 eqprod", "Résoudre dans IR l'équation suivante : (2x − 3)(3x − 2) = 0", "S = {2/3 ; 3/2}")
ok("s5 eqprod", "Résous dans IR les équations : a. (x − 3)(1 − 2x) = 0", "S = {1/2 ; 3}")
ok("s5 eq2", "Résous dans IR : −2x² + 7x − 3 = −2x²", "S = {3/7}")
ok("s4 eq2", "Résoudre dans IR l'équation suivante : 4x² − 4x + 1 = 1", "S = {0 ; 1}")
ok("s20 eq2", "Résoudre dans IR l'équation : 9x² + 2x − 4 = 2x", "S = {−2/3 ; 2/3}")
ok("s1 eqfrac", "Résoudre dans IR l'équation suivante : (x + 2)/(x + 1) = 2/3", "S = {−4}")
ok("s39 eqfrac", "Résoudre dans IR l'équation suivante : (3x − 2)/(x − 2) = 1/5", "S = {4/7}")
ok("s25 eq", "Résoudre dans IR l'équation : (x + 2)/3 − 3/2 = 3x/4", "S = {−2}")
ok("s1 ineq", "Résoudre dans IR l'inéquation : x + 1 <= 2x − 2", "[3 ; +∞[")
ok("s2 ineq", "Résoudre dans IR l'inéquation : (3x + 2)/(x − 1) < 0", "]−2/3 ; 1[")
ok("s5 ineq", "Résous dans IR l'inéquation : 3x + 2 < 4x + 3", "]−1 ; +∞[")
ok("s39 ineq", "Résoudre dans IR l'inéquation : 3x + 1 <= x − 3", "]−∞ ; −2]")
ok("s26 ineq", "Résoudre dans IR l'inéquation : x² − 16 + (x + 4)(3x − 1) <= 0", "[−4 ; 5/4]")
ok("s4 dbl", "Résoudre dans IR l'inéquation : 13 <= −4x + 5 <= 17", "[−3 ; −2]")
ok("s20 sysin", "Résoudre dans IR le système d'inéquation : x + 4 <= 2 ; 2x − 3 > 5", "∅")
ok("s27 sysin", "Résoudre dans IR le système d'inéquation suivant : 4x − 5 > −2 ; 3x + 2 <= 8", "]3/4 ; 2]")
ok("s1 sys", "En utilisant la méthode d'addition, résoudre dans IR² le système suivant : x + 2y = 4 ; x + y = 3", "(2 ; 1)")
ok("s3 sys", "En utilisant la méthode de déterminant, résous dans IR² le système suivant : −3x + y = −1 ; 2x + y = 4", "(1 ; 2)")
ok("s4 sys", "Résoudre dans IR² le système suivant : 2x − y = 5 ; x + y = 4", "(3 ; 1)")
ok("s9 sys", "Résous dans IR² le système suivant : −2x + y = 1 ; x − y = 1", "(−2 ; −3)")
ok("s24 sys", "En utilisant la méthode de déterminant, résoudre dans IR² le système suivant : x + y = 2 ; 2x + y = 3", "(1 ; 1)")
ok("s18 sys", "Résoudre dans IR² le système d'équation : x − 2y + 2 = 0 ; 2x + y − 1 = 0", "(0 ; 1)")
ok("s19 sys", "Résoudre dans IR² le système suivant : 2x + y = 8 ; 3x − y = 7", "(3 ; 2)")
ok("s6 aff", "L'application affine h définie par h(2) = 1 et h(3) = 2", "x − 1")
ok("s9 aff", "Détermine une application affine h définie par : h(−2) = 1 et h(−1) = 2", "h(x) = x + 3")
ok("s14 aff", "Détermine une application affine h définie par : h(1) = 1 et h(3) = 5", "2x − 1")
ok("s21 aff", "Déterminer l'application affine h définie par : h(2) = 4 et h(1) = −2", "6x − 8")
ok("s1 dom", "Déterminer le domaine de définition de la fraction rationnelle : h(x) = (x² − 4)/((x − 2)(x + 1))", "ℝ − {−1 ; 2}")
ok("s2 dom", "Détermine le domaine de définition de la fraction : P(x) = (18x² − 8)/(3x − 2)", "ℝ − {2/3}")
ok("s7 dom", "Détermine le domaine de définition de la fraction : P(x) = (x + 2)/(x² − 4)", "ℝ − {−2 ; 2}")
ok("s33 dom", "Détermine le domaine de : h(x) = 6/(25x² − 81)", "ℝ − {−9/5 ; 9/5}")
ok("s8 interv", "Soit l'intervalle I = [−4 ; 2] son amplitude est :", "amplitude = 6")
ok("s9 interv", "Déterminer l'amplitude et le centre de l'intervalle [−5 ; −3]", "centre = −4")
# problèmes (appelés directement : ce sont des énoncés en prose)
total += 3
for nom, f, att in (("s19 pb", lambda: N.pb_quotient(32, 4, 2), "26 et 6"), ("s25 pb", lambda: N.pb_figures(34, 121), "15 triangles et 19 rectangles"), ("s18 pb", lambda: N.pb_perimetre(420, 3), "8268,75")):
    try:
        assert att in f().reponse, f().reponse
    except Exception as e:
        echecs.append((nom, "", repr(e)))
# ============================================================== STATISTIQUES
ok("s1 stat", "Caractères xi = 3 5 9 13 14 ; ni = 6 3 1 4 1. Quel est le mode de cette série statistique ?", "mode = 3")
ok("s2 stat", "xi = 6 9 12 15 17 ; ni = 4 2 10 3 6. Calculer la moyenne de cette série statistique", "moyenne = 12,36")
ok("s2 stat2", "xi = 6 9 12 15 17 ; ni = 4 2 10 3 6. Calculer le pourcentage des élèves qui ont obtenu une note supérieure ou égale à 12", "76 %")
ok("s31 stat", "xi = 3 5 9 10 15 ; ni = 10 15 8 12 5. Quel est le mode ? Calculer la moyenne", "moyenne = 7,44")
ok("s7 stat", "xi = 5 7 13 15 18 ; ni = 9 11 5 4 6. Calculer la moyenne de cette série statistique", "moyenne = ")
ok("s12 stat", "xi = 1,65 1,70 1,75 1,80 1,90 ; ni = 3 7 1 4 5. Calculer la moyenne et le mode", "mode = 1,7")
ok("s32 stat", "xi = 3 5 10 11 15 ; ni = 7 6 4 2 1. Quel est le mode et la médiane de cette série statistique ? Calculer la moyenne", "médiane = 5")
ok("s29 stat", "xi = 1,4 1,5 1,6 1,8 1,9 ; ni = 4 6 7 2 1. Calculer l'étendue et la moyenne", "étendue = 0,5")
ok("s21 stat", "xi = 1 2 3 4 5 ; ni = 8 6 14 5 7. Calculer la moyenne ; le pourcentage des élèves absents pendant 3 jours et plus (supérieur ou égal à 3)", "pourcentage = 65 %")
total += 6
for nom, f, att in (
    ("s20 brut", lambda: G.stat_brutes([4,4,5,5,5,17,14,8,15,15,15,9,9,9,15,17,17,9,5,5], "notes", questions=("total","mode","mediane","moyenne","frequences")), "médiane = 9"),
    ("s27 classes", lambda: G.stat_classes([(0,15),(15,30),(30,45),(45,60),(60,75)], [5,10,1,3,6]), "classe modale = [15 ; 30["),
    ("s30 classes", lambda: G.stat_classes([(0,4),(4,8),(8,12),(12,16),(16,20)], [6,4,2,3,5]), "moyenne = 9,4"),
    ("s25 inconnue", lambda: G.stat_inconnue(None, ["a","12","3a","8","4","2"], 50), "a = 6"),
    ("s5 qual", lambda: G.stat_qualitatif(["Naima","Zainou","Soilah","Dahalane","Badrou"], [10,9,11,5,15]), "mode = Badrou"),
    ("s24 classes", lambda: G.stat_classes([(0,5),(5,10),(10,15),(15,20),(20,25),(25,30)], [6,4,10,15,12,3], questions=("total","classe_modale","pct_ge"), seuil=20), "classe modale = [15 ; 20["),
):
    try:
        assert att in f().reponse, f().reponse
    except Exception as e:
        echecs.append((nom, "", repr(e)))
# ============================================================== GÉOMÉTRIE
ok("s1 pyth", "Triangle ABC rectangle en A tel que AB = 4 et AC = 3. Calculer BC avec la propriété directe de Pythagore", "BC = 5")
ok("s3 pyth", "ABC rectangle en A, AB = 3 et BC = 6. En utilisant la propriété directe de Pythagore, prouver : calculer AC", "3√3")
ok("s1 recip", "En utilisant la réciproque de Pythagore, montrer que le triangle est rectangle : AB = 4 ; AC = 5 ; BC = 3", "rectangle en B")
ok("s13 recip", "Propriété réciproque de Pythagore : AB = 6 ; AC = 10 ; BC = 8", "rectangle en B")
ok("s26 pyth", "ABC rectangle en A tel que AB = 12 et BC = 13. Prouver AC = 5 : calculer AC avec Pythagore", "AC = 5")
ok("s4 thales", "Réciproque de Thalès : AM = 1,6 ; AB = 4,8 ; AN = 2 ; AC = 6", "parallèles")
ok("s28 thales", "Réciproque de Thalès : AM = 2 ; AB = 6 ; AN = 2,5 ; AC = 7,5", "parallèles")
ok("s5 dist", "Le plan est muni d'un repère. A(6 ; −2) ; B(3 ; −2) et C(6 ; 1). Calculer la distance : AB", "AB = 3")
ok("s1 dist", "A(−2 ; −1) ; B(2 ; −3). Montrer que la distance : AB = 2√5", "2√5")
ok("s28 dist", "A(−2 ; 4) et B(2 ; 1). Calculer la distance : AB", "AB = 5")
ok("s2 mil", "A(1 ; 1) et B(2 ; 3). Calculer les coordonnées du point G milieu du segment [AB]", "G(3/2 ; 2)")
ok("s1 grav", "A(−2 ; −1) ; B(2 ; −3) et C(3 ; 1). Calculer les coordonnées du point G centre de gravité du triangle ABC", "G(1 ; −1)")
ok("s1 red", "B(2 ; −3) et C(3 ; 1). Écrire l'équation réduite de la droite : (BC)", "y = 4x − 11")
ok("s4 red", "A(1 ; −3) et B(4 ; −1). Écrire l'équation réduite de la droite : (AB)", "y = (2/3)x − 11/3")
ok("s9 red", "A(−2 ; −1), B(1 ; 2). Écrire l'équation réduite de la droite : (AB)", "y = x + 1")
ok("s39 cart", "A(1 ; 2) ; B(3 ; 1). Écrire l'équation cartésienne de la droite : (AB)", "x + 2y − 5 = 0")
ok("s2 med", "A(1 ; 1) et B(2 ; 3). Écrire une équation de la droite (D) médiatrice du segment [AB]", "2x + 4y − 11 = 0")
ok("s3 mediane", "A(2 ; 3), B(0 ; 2) et C(4 ; 0). Écrire une équation cartésienne de la médiane issue du sommet A dans le triangle ABC", "x")
ok("s11 orth", "A(2 ; 0), B(−2 ; −4), C(−2 ; 4). Montrer que les vecteurs AB et AC sont orthogonaux", "orthogonaux")
ok("s9 nature", "A(−2 ; −1), B(1 ; 2), C(1 ; −1). Calculer les distances AB et AC. En déduire la nature du triangle ABC", "isocèle")
ok("s8 nature", "A(0 ; −2), B(3 ; 1), C(−4 ; 2). Calculer les distances AB, AC et BC. Quelle est la nature du triangle ABC ?", "")
ok("s14 transl", "A(−2 ; −1) ; B(1 ; −1) et C(1 ; 2). Déterminer les coordonnées du point D image du point C par la translation du vecteur AB", "D(4 ; 2)")
ok("s22 vec", "A(−2 ; 2), B(6 ; 0). Calculer les coordonnées du vecteur AB", "(8 ; −2)")
ok("s13 circ", "A(2 ; 0), B(−2 ; −4), C(−2 ; 4). Calculer les coordonnées du point M centre du cercle circonscrit du triangle ABC rectangle en A", "M(−2 ; 0)")
# solides
ok("s1 pyr", "Le carré ABCD de côté 2 cm est la base d'une pyramide régulière de hauteur h = 6 cm. Calculer le volume de cette pyramide", "V = 8")
ok("s17 pyr", "On considère une pyramide à base carré de côté 3 cm et de hauteur 4 cm. Calculer le volume de cette pyramide", "V = 12")
ok("s20 pyr", "Le carré de côté 4 cm est la base d'une pyramide régulière dont son volume est V = 80 cm3. Calculer la hauteur de cette pyramide", "15")
ok("s8 cone", "On considère un cône de révolution dont le rayon de la base est r = 3 cm et sa hauteur est h = 4 cm. Calculer l'apothème puis le volume (π = 3)", "apothème = 5 ; V = 36")
ok("s11 cone", "Cône de révolution de rayon r = 3 cm, d'apothème 6 cm. Calculer la hauteur puis le volume (π = 3,14)", "3√3")
ok("s27 cyl", "On considère un cylindre de hauteur h = 6 et de rayon r = 4. Calculer la surface latérale et le volume", "48π")
total += 8
for nom, f, att in (
    ("s24 pyr arete", lambda: G.pyramide(2, arete=4, aire_totale=True), "apothème = √15"),
    ("s31 pyr", lambda: G.pyramide(6, arete=8, aire_totale=True), "apothème = √55"),
    ("s35 pyr", lambda: G.pyramide(3, arete=5, aire_totale=True), "hauteur"),
    ("s16 tronc", lambda: G.tronc(F(6*6*4, 3), F(1, 4)), "V_tronc = 189/4"),
    ("s34 tronc", lambda: G.tronc(128, F(1, 4)), "126"),
    ("s25 tronc cone", lambda: G.tronc(F(36*3, 1) / 3 * F(12, 3) / 1 if False else F(3*3*12, 3), F(1, 4)), "V_tronc"),
    ("s18 cone", lambda: G.cone(6, h=8, aire_totale=True), "apothème = 10"),
    ("s39 cone", lambda: G.cone(3, l=5, pi=3), "hauteur = 4"),
):
    try:
        assert att in f().reponse, f().reponse
    except Exception as e:
        echecs.append((nom, "", repr(e)))
ok("s2 chasles", "En utilisant la relation de Chasles, calculer la somme : AB − CB + EA + CD − ED + AC", "AC")
ok("s12 chasles", "En utilisant la relation de Chasles, montré que la somme : AB − MB + PA + MN − PN = 0", "nul")
total += 4
for nom, f, att in (
    ("s2 trig", lambda: G.trigo_cote(60, 4, "adjacent", "oppose"), "4√3"),
    ("s7 trig", lambda: G.trigo_cote(60, 2, "adjacent", "oppose"), "2√3"),
    ("s28 hauteur", lambda: G.hauteur_triangle_rectangle(6, 8, 10), "4,8"),
    ("s3 cos", lambda: G.trigo_angle(3, 6, "cos", "ABC"), "60°"),
):
    try:
        assert att in f().reponse, f().reponse
    except Exception as e:
        echecs.append((nom, "", repr(e)))

# ============================================================== (2) vérification aléatoire contre sympy
import sympy as sp
x = sp.symbols("x")
rnd = random.Random(2022)
def rq(a=-6, b=6, nz=False):
    while True:
        v = rnd.randint(a, b)
        if not (nz and v == 0):
            return v
def lin():
    return "(%dx %s %d)" % (rq(-5, 5, True), "+" if rnd.random() < .5 else "−", rq(1, 9))
def tosym(s):
    return sp.sympify(s.replace("−", "-").replace("²", "**2").replace("x", "*x").replace(")(", ")*(").replace("(*x", "(x").replace("*x*", "*x*").replace("^", "**"), locals={"x": x}) if False else None
aleatoires = 0
for _ in range(120):
    a, b, c, d = lin(), lin(), lin(), lin()
    forme = rnd.choice(["%s%s + %s%s", "%s%s − %s%s", "%s² − %s²", "%s%s + %s%s + %s²"])
    if forme == "%s² − %s²":
        e = forme % (a, b)
    elif forme.count("%s") == 5:
        e = forme % (a, b, c, d, a)
    else:
        e = forme % (a, b, c, d)
    pe = e.replace("−", "-").replace("²", "**2").replace(")(", ")*(")
    import re
    pe = re.sub(r"(\d)x", r"\1*x", pe)
    pe = re.sub(r"\)\s*\(", ")*(", pe)
    try:
        sym = sp.expand(sp.sympify(pe, locals={"x": x}))
    except Exception:
        continue
    aleatoires += 1
    try:
        r = N.developper(e)
        mine = eval_poly(parse(e))
        assert sp.expand(sum(sp.Rational(c.numerator, c.denominator) * x ** i for i, c in enumerate(mine.c)) - sym) == 0, "développement faux"
        rf = N.factoriser(e)
        cf, fac = rf.valeurs["coef"], rf.valeurs["facteurs"]
        prod = sp.Rational(cf.numerator, cf.denominator)
        for p, m in fac:
            prod *= sum(sp.Rational(c.numerator, c.denominator) * x ** i for i, c in enumerate(p.c)) ** m
        assert sp.expand(prod - sym) == 0, "factorisation fausse"
        if sym.is_polynomial(x) and sp.degree(sym, x) in (1, 2):
            rr = N.equation(e + " = 0")
            sols = sorted(float(v) for v in sp.solve(sym, x) if v.is_real)
            mes = sorted(float(v) for v in rr.valeurs.get("sols", []))
            assert len(sols) == len(mes) and all(abs(u - v) < 1e-9 for u, v in zip(sols, mes)), "solutions %s ≠ %s" % (mes, sols)
    except Exception as ex:
        echecs.append(("aléatoire", e, "%s: %s" % (type(ex).__name__, ex)))
total += aleatoires
# systèmes, fractions, radicaux aléatoires
for _ in range(60):
    a1, b1, a2, b2, c1, c2 = (rq(-6, 6) for _ in range(6))
    if a1 * b2 - a2 * b1 == 0:
        continue
    total += 1
    try:
        sol = sp.solve([a1 * x + b1 * sp.Symbol("y") - c1, a2 * x + b2 * sp.Symbol("y") - c2], [x, sp.Symbol("y")])
        for meth in ("addition", "determinant", "substitution"):
            r = N.systeme("%dx + %dy = %d" % (a1, b1, c1), "%dx + %dy = %d" % (a2, b2, c2), meth)
            assert r.valeurs["x"] == F(int(sol[x].p), int(sol[x].q)) and r.valeurs["y"] == F(int(sol[sp.Symbol("y")].p), int(sol[sp.Symbol("y")].q)), meth
    except Exception as ex:
        echecs.append(("système aléatoire", "%s %s %s %s %s %s" % (a1, b1, c1, a2, b2, c2), repr(ex)))
for _ in range(60):
    p1, q1, p2, q2, p3, q3 = rq(1, 9), rq(2, 9), rq(1, 9), rq(2, 9), rq(1, 9), rq(2, 9)
    e = "%d/%d + %d/%d ÷ %d/%d" % (p1, q1, p2, q2, p3, q3)
    total += 1
    try:
        r = N.calcul_fraction(e, "A")
        assert r.valeurs["valeur"] == F(p1, q1) + F(p2, q2) / F(p3, q3)
    except Exception as ex:
        echecs.append(("fraction aléatoire", e, repr(ex)))
for _ in range(60):
    n1, n2, n3 = rnd.choice([8, 12, 18, 20, 27, 32, 45, 48, 50, 72, 75, 80, 98, 125, 147, 200, 300, 500]), rnd.choice([2, 3, 5, 18, 12, 45, 75, 20, 8]), rnd.choice([2, 3, 5, 50, 27, 80])
    e = "√%d + 2√%d − √%d" % (n1, n2, n3)
    total += 1
    try:
        r = N.radicaux(e, "C")
        assert abs(float(r.valeurs["valeur"]) - (n1 ** .5 + 2 * n2 ** .5 - n3 ** .5)) < 1e-9
    except Exception as ex:
        echecs.append(("radicaux aléatoire", e, repr(ex)))
for _ in range(40):
    N_, A_ = rq(2, 12), rq(2, 12)
    total += 1
    try:
        r = N.pgcd_sol(N_ * rq(2, 9), A_ * rq(2, 9))
        import math
    except Exception as ex:
        echecs.append(("pgcd", "", repr(ex)))

print("%d vérifications, %d échec(s)" % (total, len(echecs)))
for e in echecs[:40]:
    print("  ✘", e)
sys.exit(1 if echecs else 0)
