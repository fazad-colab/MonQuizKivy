# -*- coding: utf-8 -*-
"""Exercices ENTIERS tels que le scanner les rend (fractions « (a)/(b) », une question par ligne numérotée) : sujets « Le Réveil du BEPC 2022 ».
   Chaque question doit être corrigée ET donner la bonne réponse. python tests/test_exercices.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bepc_exercice import corriger_exercice

echecs, total = [], 0
def exo(nom, texte, attendus):
    """attendus : {numéro de question: fragment(s) de la réponse} ; None = juste « corrigée »."""
    global total
    try:
        e = corriger_exercice(texte)
    except Exception as ex:
        echecs.append((nom, "exception", repr(ex))); return
    par = {q.num: q for q in e.questions}
    for num, att in attendus.items():
        total += 1
        q = par.get(num)
        if q is None:
            echecs.append((nom, num, "question non repérée (repérées : %s)" % list(par))); continue
        if not q.sol:
            echecs.append((nom, num, "non corrigée : %s | %s" % (q.erreur, q.texte[:60]))); continue
        for a in ([att] if isinstance(att, str) else (att or [])):
            if a not in q.sol.reponse:
                echecs.append((nom, num, "réponse « %s » sans « %s »" % (q.sol.reponse[:90], a)))

exo("S1 num ex2", """1. Développer et factoriser : E = (2x − 3)² − (x + 1)²
2. Résoudre dans IR l'équation suivante : (x − 4)(3x − 2) = 0
3. En utilisant la méthode d'addition, résoudre dans IR² le système suivant : x + 2y = 4 ; x + y = 3
4. Déterminer le domaine de définition de la fraction rationnelle : h(x) = (x² − 4)/((x − 2)(x + 1))
5. Simplifie h(x) et noté h'(x) la forme simplifiée
6. Résoudre dans IR l'équation suivante : (x + 2)/(x + 1) = 2/3""",
    {"1": ["3x² − 14x + 8", "(3x − 2)(x − 4)"], "2": "S = {2/3 ; 4}", "3": "(2 ; 1)", "4": "ℝ − {−1 ; 2}", "5": "(x + 2)/(x + 1)", "6": "S = {−4}"})
exo("S1 stat", """Le secrétaire de la coordination des écoles de Badjini a noté dans une liste de 15 élèves de la classe de TC les notes de mathématiques.
Caractères xi 3 5 9 13 14
Effectifs ni 6 3 1 4 1
1. Quelle est la population statistique ?
2. Quel est le mode de cette série statistique ?""", {"1": "effectif total : 15", "2": "mode = 3"})
exo("S1 géo repère", """Le plan est muni d'un repère orthonormé (O, i, j), l'unité est le centimètre
1. Placer les points suivants : A(−2 ; −1) ; B(2 ; −3) et C(3 ; 1)
2. Écrire le vecteur OA en fonction des vecteurs oi et oj
3. Montrer que la distance : AB = 2√5 cm
4. Calculer les coordonnées du point G centre de gravité du triangle ABC
5. Écrire l'équation réduite de la droite : (BC)""", {"1": "points", "2": "OA = −2 i − j", "3": "2√5", "4": "G(1 ; −1)", "5": "y = 4x − 11"})
exo("S1 géo triangle", """1. Construire un triangle ABC tels que : AB = 4cm ; AC = 5cm et BC = 3cm
2. En utilisant la réciproque de Pythagore, montré que le triangle ABC est rectangle et précise en quel point
3. Calcule le cosinus de l'angle C dans le triangle ABC puis déduire en degrés la mesure de l'angle ACB""",
    {"1": "Figure", "2": "rectangle en B", "3": "cos(C) = 0,6"})
exo("S2 num ex2", """1. Développer, Réduire et Ordonner : f(x) = (x + 3/2)² − 25/4
2. Factoriser f(x) puis résoudre dans IR l'équation f(x) = 0
3. Détermine le domaine de définition de la fraction : P(x) = (18x² − 8)/(3x − 2)
4. Simplifie P(x) et noté P'(x) la forme simplifié
5. Résoudre dans IR l'inéquation : (3x + 2)/(x − 1) < 0""",
    {"1": "x² + 3x − 4", "2": "(x + 4)(x − 1)", "3": "ℝ − {2/3}", "4": "(", "5": "]−2/3 ; 1["})
exo("S2 stat", """On a relevé les notes obtenues par les 25 élèves d'une classe de 3ème lors de l'examen du troisième trimestre.
Caractères xi 6 9 12 15 17
Effectifs ni 4 2 10 3 6
1. Quel est la note la plus fréquenté de cette série statistique ?
2. Calculer le pourcentage des élèves qui ont obtenu une note supérieur ou égale à 12
3. Calculer la moyenne de cette série statistique""", {"1": "mode = 12", "2": "76 %", "3": "moyenne = 12,36"})
exo("S3 num", """1. Montre que le PGDC de (165 ; 154) = 11
2. En déduire la fraction simplifié de (154)/(165)
3. Montrer que : A = ((1)/(2) − (1)/(8)) ÷ ((3)/(4) − (1)/(2))² est un entier naturel que l'on précisera
4. Écrire B = 0,000035 × 10³ + 0,02 × 10⁻¹ en notation scientifique
5. Calculer l'expression : C = 3√125 − √500 − 2√15 × √3 + √121""",
    {"1": "11", "2": "", "3": "A = 6", "4": "B = ", "5": "11 − √5"})
exo("S3 géo repère", """1. ABCD est un parallélogramme de centre O. En utilisant la relation de Chasles justifier que : AB + OD = AO
2. Dans un repère orthonormé (O, i, j) ; l'unité de longueur est le centimètre
a. Placer les points suivants : A(2 ; 3), B(0 ; 2) et C(4 ; 0)
b. Calculer la distance : AB
c. Calculer les coordonnées du point G milieu du segment [BC]
d. Écrire une équation cartésienne de la médiane issue du sommet A dans le triangle ABC.""", {"2.b": "AB = √5", "2.c": "G(2 ; 1)", "2.d": "x"})
exo("S4 num", """1. Développer et factoriser : B(x) = (2x − 3)(2x − 1) + 4x² − 4x + 1
3. Résoudre dans IR l'équation suivante : 4x² − 4x + 1 = 1
4. En utilisant une méthode de votre choix, résoudre dans IR² le système suivant : 2x − y = 5 ; x + y = 4
5. Déterminer l'application affine h définie par : h(x) = mx + 4, pour que sa représentation graphique passe par le point A(3 ; 1)
6. Déterminer le domaine de définition de la fraction rationnelle : g(x) = (4x² − 4x + 1)/((2x − 1)(x − 1))
7. Simplifie g(x) et noté g'(x) la forme simplifiée
8. Calculer la valeur numérique de g'(x) pour x = √2""",
    {"1": "", "3": "S = {0 ; 1}", "4": "(3 ; 1)", "5": "h(x) = −x + 4", "6": "ℝ − {1/2 ; 1}", "7": "(2x − 1)/(x − 1)", "8": "g'"})
exo("S4 géo", """1. Construis un triangle ABC tels que : AB = 4,8cm ; AC = 6cm et BC = 3,6cm
2. En appliquant la réciproque de Pythagore, démontre que le triangle ABC est rectangle en B
3. On désigne par H le pied de la hauteur issue de l'angle B. Calculer la valeur de BH""", {"2": "rectangle en B", "3": "BH = 2,88"})
exo("S5 num", """1. Développer, Réduire et Ordonner : f(x) = (x − 3)² + (3 − x)(3x − 4)
2. Écrire f(x) sous forme d'un produit des facteurs
3. Résous dans IR les équations :
a. (x − 3)(1 − 2x) = 0
b. −2x² + 7x − 3 = −2x²
4. Résous dans IR l'inéquation : 3x + 2 < 4x + 3""",
    {"1": "−2x² + 7x − 3", "2": "(2x − 1)(x − 3)", "3.a": "S = {1/2 ; 3}", "3.b": "S = {3/7}", "4": "]−1 ; +∞["})
exo("S5 stat", """L'association Tsidjé-Ulanga procède à l'élection de son président. Cinq candidats se présentent. Les résultats sont présentés dans le tableau suivant :
Caractères xi Naima Zainou Soilah Dahalane Badrou
Effectifs ni 10 9 11 5 15
1. Combien d'adhérent y-a-t-il dans cette association ?
3. Qui est élu président de cette association ? Justifier votre réponse""", {"1": "effectif total = 50", "3": "mode = Badrou"})
exo("S5 géo", """Le plan est muni d'un repère orthonormé (O, i, j) l'unité est le centimètre
1. Placer les points suivants : A(6 ; −2) ; B(3 ; −2) et C(6 ; 1)
2. Calculer les distances : AB, AC et BC. Quelle est la nature triangle ABC ?
5. Écrire l'équation réduite de la droite (BC)""", {"2": "isocèle rectangle en A", "5": "y = x − 5"})
exo("S7 géo", """Le plan est muni d'un repère orthonormé (O, i, j) l'unité est le centimètre
1. Placer les points suivants : A(3 ; 1) et B(−1 ; 1)
2. Calculer les coordonnées du point B' image de B par la symétrie de centre A
3. Écrire l'équation cartésienne de la droite (D) passant par B et perpendiculaire à la droite : (AB)""", {"2": "B'(7 ; 1)", "3": "x + 1 = 0"})
exo("S9 géo", """Le plan est muni d'un repère orthonormé (O, i, j)
1. Placer les points suivant : A(−2 ; −1), C(1 ; −1) et B(1 ; 2)
2. Écrire le vecteur OA en fonction des vecteurs oi et oj
3. Calculer les distances AB et AC. En déduire la nature du triangle ABC
4. Calculer les coordonnées du point K milieu du segment [BC]
5. Écrire l'équation réduite de la droite : (AB)""", {"2": "OA = −2 i − j", "3": "AB", "4": "K(1 ; 1/2)", "5": "y = x + 1"})
exo("S14 géo", """Le plan est muni d'un repère orthonormé (O, i, j) l'unité est le centimètre
1. Placer les points suivants : A(−2 ; −1) ; B(1 ; −1) et C(1 ; 2)
2. Calculer les distances : AB, AC et BC. Démontrer que le triangle ABC est rectangle
3. Calculer les coordonnées du point D image du point C par la translation de AB
4. Écrire l'équation cartésienne de la droite (AC)""", {"2": "rectangle", "3": "D(4 ; 2)", "4": "x − y + 1 = 0"})
exo("S15 géo", """Le plan est muni d'un repère orthonormé (O, i, j) l'unité est le centimètre
1. Placer les points suivants : A(1 ; 2) ; B(−3 ; 1) et C(−1 ; 3)
2. Calculer les coordonnées du point K centre de gravité du triangle ABC
3. Calculer les coordonnées du point M pour que le quadrilatère ABMC soit un parallélogramme
5. Écrire l'équation réduite de la droite : (AB)
6. Écrire l'équation cartésienne de la droite (D) passant par B et perpendiculaire : (AB)""", {"2": "K(−1 ; 2)", "3": "M(", "5": "y = (1/4)x + 7/4", "6": "4x + y + 11 = 0"})
exo("S20 géo", """Le plan est muni d'un repère orthonormé (O, i j). L'unité est le centimètre
1. Placer les points : A(3 ; −1), B(4 ; 3) et C(8 ; 2)
2. Calculer les coordonnées du vecteur : AB
3. Calculer la distance : AB
4. Construit le point D image du point C par la translation du vecteurs : AB. Calculer les coordonnées de D""", {"2": "(1 ; 4)", "3": "AB = √17", "4": "D(9 ; 6)"})
exo("S21 géo", """L'unité de longueur est le centimètre, dans un repère orthonormé (O, i j)
1. Placer les points suivants : A(−2 ; 2) ; B(0 ; −1) et C(3 ; 1)
2. Calculer les distances : AB, AC et BC puis déduire que BAC est iso-rectangle.
4. Déterminer les coordonnées du point M image de C par la translation du vecteur : AB
5. Calculer les coordonnées du point G centre de gravité du triangle ABC
6. Écrire l'équation cartésienne de la droite (AB)""", {"2": "isocèle rectangle", "4": "M(5 ; −2)", "5": "G(1/3 ; 2/3)", "6": "3x + 2y + 2 = 0"})
exo("S22 géo", """1. En utilisant la relation de Chasles, calcule la somme : AB − CB + EA + CD − ED + AC
2. Le plan est muni d'un repère orthonormé (O, i, j) l'unité est le centimètre
a. Placer les points suivants : A(−2 ; 2), B(6 ; 0) et C tels que OC = −3oi − 2oj
b. Démontrer que le triangle ABC est rectangle en A
c. Calculer les coordonnées du point K milieu du segment [AB]""", {"1": "AC", "2.b": "rectangle en A", "2.c": "K(2 ; 1)"})
exo("S37 géo", """Le plan est muni d'un repère orthonormé (O, i, j) l'unité est le centimètre
1. Placer les points suivants : A(3 ; 0) et B(1 ; −2)
3. Calculer les coordonnées du vecteur AB
4. Calculer les coordonnées du point K milieu du segment [BA]
5. Écrire l'équation de la médiatrice du segment [BA]""", {"3": "(−2 ; −2)", "4": "K(2 ; −1)", "5": "x + y − 1 = 0"})
exo("S8 solides", """On considère un cône de révolution dont le rayon de la base est r = 3cm et sa hauteur est h = 4cm
1. Calculer l'apothème de ce cône de révolution
2. Calculer le volume de ce cône de révolution (π = 3)""", {"1": "apothème = 5", "2": "36"})
exo("S29 stat", """Lors d'une compétition de basket de l'école Privé KARTHALA, le prof de sport a noté les tailles (en cm) des élèves de la classe de terminales.
Caractères xi 1,4 1,5 1,6 1,8 1,9
Effectifs ni 4 6 7 2 1
1. Quelle est la population statistique ? Préciser l'individu
2. Quel est le caractère étudié ? Préciser sa nature
3. Quel est le mode de cette série statistique ?
4. Calculer : L'étendu et la moyenne""", {"1": "effectif total : 20", "3": "mode = 1,6", "4": "étendue = 0,5"})
exo("S25 stat classes", """Le tableau ci-dessous montre les résultats d'une enquête sur la quantité de lait vendu.
Quantité du lait en litre [20; 22[ [22; 24[ [24; 26[ [26; 28[ [28; 30[ [30; 32[
Effectifs 6 12 18 8 4 2
2. Quelle est la classe modale de cette série statistique ?""", {"2": "classe modale = [24 ; 26["})
exo("bruit OCR 1", """1. Résoudre dans IR l'équation : (x − 4)(3x − 2) = O
2. Développer : f(x) = (2x - 3)^2 - (x + 1)^2
3. Calculer A = (2)/(3) + (14)/(15) ÷ (7)/(25)""", {"1": "S = {2/3 ; 4}", "2": "3x² − 14x + 8", "3": "A = 4"})
exo("bruit OCR 2", """Exercice 2 : « 4 points »
1) Résoudre dans IR² le système suivant : 2x − y = 5 ; x + y = 4
2) Déterminer le domaine de définition de : g(x) = (4x² − 4x + 1)/((2x − 1)(x − 1))""", {"1": "(3 ; 1)", "2": "ℝ − {1/2 ; 1}"})
print("%d questions vérifiées, %d échec(s)" % (total, len(echecs)))
for e in echecs:
    print("  ✘", e)
sys.exit(1 if echecs else 0)
