# -*- coding: utf-8 -*-
"""
bepc_corrige.py — point d'entrée du correcteur BEPC : on lui donne la consigne telle qu'elle est écrite dans le sujet
(« Développer et factoriser : E = (2x − 3)² − (x + 1)² », « Calculer le PGDC de 238 et 255 », « A(−2 ; −1), B(2 ; −3) : calculer la distance AB »…)
et il renvoie la correction rédigée.

    from bepc_corrige import corriger
    print(corriger("Résoudre dans IR l'équation : (x − 4)(3x − 2) = 0").texte())

Le texte peut être collé depuis un PDF : les lettres mathématiques « 𝒙 𝟐 » sont normalisées. Les fractions s'écrivent a/b, les divisions ÷.
Si une consigne n'est pas reconnue, l'exception Incompris donne la liste des types de questions pris en charge.
"""
import re
import unicodedata
from fractions import Fraction as F

import bepc_geo as G
import bepc_num as N
from bepc_alg import MOINS, normaliser, parse, preparer

TYPES_PRIS_EN_CHARGE = [
    "PGCD / PGDC, fraction irréductible, fraction initiale", "calcul fractionnaire (A = 2/3 + 14/15 ÷ 7/25)", "notation scientifique, décimale, ingénieur",
    "radicaux (simplifier, a + b√c, sans radical au dénominateur, encadrement)", "développer / réduire / ordonner, factoriser, produit de facteurs",
    "équations (produit nul, 2ᵉ degré, fractionnaires), inéquations, doubles inégalités, systèmes d'inéquations", "systèmes 2×2 (addition, substitution, déterminant)",
    "application affine (deux points, un point, antécédent, variation)", "domaine de définition, simplification, valeur numérique d'une fraction rationnelle", "amplitude et centre d'un intervalle",
    "statistiques : mode, moyenne, médiane, étendue, fréquences, effectifs cumulés, classes", "problèmes mis en équation (somme/quotient/reste, figures et sommets, périmètre)",
    "Pythagore (direct et réciproque), Thalès (direct et réciproque), trigonométrie, hauteur d'un triangle rectangle",
    "repère : coordonnées de vecteurs, distance, milieu, centre de gravité, droites (réduite, cartésienne), médiatrice, médiane, translation, symétrie, nature d'un triangle",
    "solides : pyramide, cône, cylindre, tronc (réduction)", "relation de Chasles",
]


class Incompris(Exception):
    def __init__(self, msg="Je n'ai pas reconnu le type de question."):
        super().__init__(msg + " Types pris en charge : " + " ; ".join(TYPES_PRIS_EN_CHARGE) + ".")


def cle(t):
    """Version « mots-clés » : minuscules, sans accents, espaces simples."""
    t = unicodedata.normalize("NFKC", t).lower()
    t = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", t)


def nettoie_math(t):
    """Texte mathématique collé d'un PDF : lettres mathématiques, signes, exposants."""
    return normaliser(t).replace("IR", "R")


def nombres(t):
    return [F(x.replace(",", ".")) for x in re.findall(r"-?\d+(?:[.,]\d+)?", t.replace(MOINS, "-"))]


def points(t):
    """Tous les points « A(−2 ; −1) » d'un texte -> {nom: (x, y)}."""
    t = unicodedata.normalize("NFKC", t).replace(MOINS, "-")
    out = {}
    for m in re.finditer(r"([A-Z][’'′]?)\s*\(\s*(-?\d+(?:[.,]\d+)?(?:/\d+)?)\s*;\s*(-?\d+(?:[.,]\d+)?(?:/\d+)?)\s*\)", t):
        out[m.group(1).replace("’", "'")] = (F(m.group(2).replace(",", ".")), F(m.group(3).replace(",", ".")))
    # points donnés par un vecteur : « OC = −3 oi − 2 oj »
    for m in re.finditer(r"O([A-Z])\s*=\s*([+-]?\s*\d*(?:[.,]\d+)?)\s*(?:o\s*)?i\b\s*([+-]\s*\d*(?:[.,]\d+)?)\s*(?:o\s*)?j\b", t):
        num = lambda s: F(("1" if s.replace(" ", "") in ("", "+") else ("-1" if s.replace(" ", "") == "-" else s.replace(" ", "").replace(",", "."))))
        out[m.group(1)] = (num(m.group(2)), num(m.group(3)))
    return out


def apres_deux_points(t):
    """Partie qui suit la DERNIÈRE consigne « … : » (mais pas les « : » d'un rapport comme a:b)."""
    m = re.search(r"[:：]\s+(.+)$", t.strip(), re.S)
    return m.group(1).strip() if m else t.strip()


MOT_FRANCAIS = re.compile(r"\s+(?:est|sont|sous|en|puis|et|où|ou|pour|avec|dans|sachant|que|donne|donner|calculer|calcule|montrer|montre|justifier|écrire|ecrire|écris|ecris|résoudre|resoudre|vérifier|verifier|on|si|alors|déduire|deduire|simplifier|simplifie|forme|notation|écriture)\b.*$", re.S | re.I)


def couper_prose(e):
    """Retire le texte français qui suit une expression mathématique (« … est une fraction irréductible », « . Calculer puis simplifier A »)."""
    e = re.split(r"\.\s+(?=[A-ZÉÈÀ])", e)[0]
    e = MOT_FRANCAIS.sub("", e)
    return e.strip().rstrip(".;,").strip()


def extraire_expression(t):
    """« E = (2x − 3)² … » -> (nom, expression) ; les étiquettes « a. » et le texte qui suit l'expression sont ignorés."""
    t = apres_deux_points(preparer(t))
    t = re.sub(r"^\s*(?:[a-z]|\d{1,2})\s*[.)]\s+", "", t)
    m = re.search(r"(?<![A-Za-z])([A-Za-z]\s*(?:\(\s*x\s*\))?)\s*=\s*(.+)$", t, re.S)
    if m:
        return m.group(1).replace(" ", "").replace("(x)", "") or "f", couper_prose(m.group(2))
    return "f", couper_prose(t)


def longueurs(t):
    """« AB = 4 cm ; AC = 5 » -> {'AB': 4, 'AC': 5}."""
    out = {}
    for m in re.finditer(r"([A-Z]{2})\s*=\s*(-?\d+(?:[.,]\d+)?)", unicodedata.normalize("NFKC", t)):
        out[m.group(1)] = F(m.group(2).replace(",", "."))
    return out


def corriger(texte):
    """Retourne la correction (objet Sol : .texte(), .blocs, .reponse) de la consigne donnée."""
    t0 = preparer(texte).strip()
    k = cle(t0)
    tm = nettoie_math(t0)

    # ---------- Chasles
    if "chasles" in k or re.search(r"(?:[A-Z]{2}\s*[-+−]\s*){2,}[A-Z]{2}", t0):
        m = re.search(r"((?:[-+−]?\s*[A-Z]{2}\s*){3,})", unicodedata.normalize("NFKC", apres_deux_points(t0)))
        if m:
            return G.chasles(m.group(1))

    # ---------- consignes de dessin (construire, placer, tracer, patron…) : méthode pas à pas
    if re.match(r"\s*(?:\d+\.?\s*)?(?:construi\w+|place\w*|trace\w*|dessin\w*|marqu\w+|represent\w+)\b", k) or re.search(r"\bpatron\b", k):
        r = _figure(t0, k)
        if r:
            return r

    # ---------- simplifier une fraction numérique (a)/(b)
    m = re.search(r"fraction\s+(?:irreductible|simplifiee?)[^()\d]*\(?\s*(\d+)\s*\)?\s*/\s*\(?\s*(\d+)\s*\)?\s*$", k) or re.search(r"simplifi\w*[^()\d]*\(\s*(\d+)\s*\)\s*/\s*\(\s*(\d+)\s*\)", k)
    if m:
        return N.pgcd_sol(int(m.group(1)), int(m.group(2)))

    # ---------- application affine h(x) = mx + 4 passant par un point (inconnue m, a, p, b, t…)
    m = re.search(r"([a-z])\s*\(\s*x\s*\)\s*=\s*([a-z])\s*x\s*([+-])\s*(\d+(?:[.,]\d+)?)", unicodedata.normalize("NFKC", t0).replace(MOINS, "-"))
    pts_ = points(t0)
    if m and pts_ and re.search(r"passe|graphe|representation", k):
        P_ = list(pts_.values())[0]
        c = F(m.group(4).replace(",", ".")) * (1 if m.group(3) == "+" else -1)
        return N.affine_un_point(c, P_, m.group(2), m.group(1), forme="a")
    m = re.search(r"([a-z])\s*\(\s*x\s*\)\s*=\s*(-?\d+(?:[.,]\d+)?)\s*x\s*\+\s*([a-z])\b", unicodedata.normalize("NFKC", t0).replace(MOINS, "-"))
    if m and pts_ and re.search(r"passe|graphe|representation", k):
        return N.affine_un_point(F(m.group(2).replace(",", ".")), list(pts_.values())[0], m.group(3), m.group(1), forme="b")

    # ---------- PGCD
    if re.search(r"pg[dc]c", k):
        nb = [int(x) for x in re.findall(r"\d+", re.sub(r"pg[dc]c", "", k))]
        if len(nb) >= 2:
            return N.pgcd_sol(nb[0], nb[1], valeur=nb[2] if len(nb) > 2 and re.search(r"montre|verifie|=\s*\d+\s*$", k) else None)

    # ---------- statistiques
    if re.search(r"\b(mode|mediane|moyenne|etendue|effectif|frequence|pourcentage|classe modale)\b", k) and re.search(r"x\s*i|caractere|notes?|valeurs", k) and re.search(r"n\s*i|effectifs?", k):
        return _stat(t0, k)

    # ---------- solides
    if re.search(r"pyramide|cone|cylindre", k):
        return _solide(t0, k)

    # ---------- repère
    pts = points(t0)
    if len(pts) >= 2 and re.search(r"distance|milieu|gravite|equation|mediatrice|mediane|translation|symetri|vecteur|orthogon|nature|parallelogramme|carre|circonscrit|coordonnee|colineaire|rectangle|isocele", k):
        return _repere(t0, k, pts)

    # ---------- triangles : Pythagore, Thalès, trigonométrie
    if re.search(r"pythagore|thales|cosinus|sinus|tangente|hauteur|triangle", k) and re.search(r"[A-Z]{2}\s*=", t0):
        r = _triangle(t0, k)
        if r:
            return r

    # ---------- algèbre / numérique
    return _algebre(t0, k, tm)


# ======================================================================================== figures (méthode de construction)
def _figure(t0, k):
    s = N.Sol("Construction : %s" % t0.strip()[:70], t0)
    L = longueurs(t0)
    pts = points(t0)
    if re.search(r"construi\w+ un triangle", k) and len(L) >= 3 and not re.search(r"rectangle|isocele|equilateral", k):
        n = list(L)[:3]
        a, b, c = (L[x] for x in n)
        s.p("On construit un triangle dont on connaît les trois côtés à la règle graduée et au compas :")
        s.m("1) trace le segment [%s] de %s cm" % (n[0], G.nombre(a)), "2) pointe le compas sur l'extrémité de départ, ouvre-le de %s cm et trace un arc de cercle" % G.nombre(b),
            "3) pointe le compas sur l'autre extrémité, ouvre-le de %s cm et trace un second arc" % G.nombre(c), "4) le point d'intersection des deux arcs est le troisième sommet ; relie-le aux deux autres")
        carres = sorted([a * a, b * b, c * c])
        s.verif("avant de construire, vérifie l'inégalité triangulaire : le plus grand côté (%s) doit être plus petit que la somme des deux autres (%s)." % (G.nombre(max(a, b, c)), G.nombre(a + b + c - max(a, b, c))))
        if carres[0] + carres[1] == carres[2]:
            s.astuce("ce triangle est rectangle (%s² + %s² = %s²) : tu peux le vérifier avec l'équerre." % tuple(G.nombre(x) for x in (F(carres[0]) ** F(1, 2) if False else carres[0], carres[1], carres[2])))
        s.fin("Figure à tracer selon les 4 étapes ci-dessus.")
        return s
    if re.search(r"place\w* les points", k) and pts:
        s.p("Dans un repère orthonormé, chaque point est repéré par un couple (abscisse ; ordonnée). Pour le placer : on part de l'origine O, on se déplace horizontalement du nombre indiqué en premier (vers la droite si positif, vers la gauche si négatif), puis verticalement du second nombre (vers le haut si positif, vers le bas si négatif).")
        for nom, P in pts.items():
            s.m("%s(%s ; %s) : %s de %s, puis %s de %s" % (nom, G.fr(P[0]), G.fr(P[1]), "droite" if P[0] >= 0 else "gauche", G.fr(abs(P[0])), "haut" if P[1] >= 0 else "bas", G.fr(abs(P[1]))))
        s.fin("Figure à tracer : %d points à placer." % len(pts))
        return s
    if re.search(r"patron", k) and "cone" in k:
        r_ = re.search(r"rayon[^0-9]*(\d+(?:[.,]\d+)?)", cle(t0))
        l_ = re.search(r"apotheme[^0-9]*(\d+(?:[.,]\d+)?)|generatrice[^0-9]*(\d+(?:[.,]\d+)?)", cle(t0))
        s.p("Le patron d'un cône se compose de deux pièces : un disque (la base, de rayon r) et un secteur circulaire (la surface latérale) dont le rayon est l'apothème l.")
        if r_ and l_:
            r = F((r_.group(1)).replace(",", "."))
            l = F((l_.group(1) or l_.group(2)).replace(",", "."))
            s.m("angle du secteur = 360° × r / l = 360 × %s / %s = %s°" % (G.nombre(r), G.nombre(l), G.nombre(360 * r / l)))
            s.p("Pour tracer : le disque de rayon %s cm, puis un secteur de rayon %s cm et d'angle %s°." % (G.nombre(r), G.nombre(l), G.nombre(360 * r / l)))
        s.fin("Patron = disque (base) + secteur de rayon l et d'angle 360° × r/l.")
        return s
    if re.search(r"patron", k) and "pyramide" in k:
        s.p("Le patron d'une pyramide régulière à base carrée est formé d'un carré (la base) auquel on accole, sur chacun de ses 4 côtés, un triangle isocèle (une face latérale) ; il a 5 faces au total.")
        s.fin("Patron = 1 carré + 4 triangles isocèles de base c et de côtés égaux à l'arête latérale.")
        return s
    if re.search(r"diagramme circulaire|semi-circulaire", k):
        s.p("Pour un diagramme circulaire, l'angle de chaque secteur est proportionnel à l'effectif : angle = (effectif ÷ total) × 360° (×180° pour un diagramme semi-circulaire). Utilise la correction statistique pour obtenir les angles.")
        s.fin("angle = (effectif/total) × 360°")
        return s
    if re.search(r"diagramme en baton", k):
        s.p("Pour un diagramme en bâtons : en abscisse les valeurs du caractère, en ordonnée les effectifs ; on trace pour chaque valeur un trait vertical dont la hauteur est l'effectif.")
        s.fin("Un bâton par valeur, de hauteur égale à son effectif.")
        return s
    return None


# ======================================================================================== statistiques
def _stat(t0, k):
    t = unicodedata.normalize("NFKC", t0).replace(",", ".")
    mx = re.search(r"xi\s*[:=]?\s*((?:-?\d+(?:\.\d+)?[\s;,]*)+)", t)
    mn = re.search(r"ni\s*[:=]?\s*((?:\d+[\s;,]*)+)", t)
    xs = [x for x in re.findall(r"-?\d+(?:\.\d+)?", mx.group(1))] if mx else []
    ns = [int(x) for x in re.findall(r"\d+", mn.group(1))] if mn else []
    if len(xs) != len(ns) or not xs:
        raise Incompris("Le tableau statistique n'est pas lisible (écris : xi = 3 5 9 ; ni = 6 3 1).")
    q = []
    if re.search(r"population|total|combien|effectif total", k):
        q.append("total")
    if "mode" in k or "modale" in k:
        q.append("mode")
    if "moyenne" in k:
        q.append("moyenne")
    if "mediane" in k:
        q.append("mediane")
    if "etendu" in k:
        q.append("etendue")
    if re.search(r"frequence", k):
        q.append("frequences")
    seuil = None
    m = re.search(r"(?:superieur(?:e)?\s+ou\s+egal(?:e)?\s+a|au moins|>=|≥)\s*(\d+(?:[.,]\d+)?)", k)
    if m and "pourcentage" in k:
        q.append("pct_ge")
        seuil = m.group(1).replace(",", ".")
    if "cumul" in k:
        q.append("cumul")
    return G.stat_discrete(xs, ns, "note", tuple(q or ["total", "mode", "moyenne"]), seuil)


# ======================================================================================== solides
def _veut(k):
    v = set()
    if "apotheme" in k or "generatrice" in k:
        v.add("apotheme")
    if "hauteur" in k and re.search(r"calcul\w* (?:la )?hauteur|hauteur de", k):
        v.add("hauteur")
    if "volume" in k:
        v.add("volume")
    if re.search(r"aire totale|surface totale", k):
        v.add("aire")
    return v


def _solide(t0, k):
    r = _solide_brut(t0, k)
    if "cylindre" in k:
        return r
    v = _veut(cle(t0.split(".")[-1] if t0.count(".") >= 1 and len(t0.split(".")[-1].strip()) > 12 else t0))
    return G.filtrer_parties(r, v) if v else r


def _solide_brut(t0, k):
    t = cle(t0).replace(",", ".").replace("π", "pi")
    def val(motifs):
        for mo in motifs:
            m = re.search(mo + r"\s*(?:=|de|est|mesure|:)?\s*(\d+(?:\.\d+)?)", t, re.I)
            if m:
                return m.group(1)
        return None
    pi = "3" if re.search(r"pi\s*=\s*3(?!\.)", t) else ("3.14" if re.search(r"pi\s*=\s*3\.14", t) else None)
    if "pyramide" in k:
        c = val([r"c[oô]t[eé]", r"carr[eé] de c[oô]t[eé]", r"AB"])
        h = val([r"hauteur\s*h", r"hauteur", r"SH", r"\bh"])
        ar = val([r"arr[eê]te(?: lat[eé]rale)?", r"SA"])
        vol = re.search(r"v\s*=\s*(\d+(?:\.\d+)?)", t)
        if not c:
            raise Incompris("Il me faut le côté du carré de base.")
        if re.search(r"calculer (?:le )?volume", k) and h:
            return G.pyramide(c, h=h, aire_totale=bool(re.search(r"aire totale|surface totale", k)))
        if vol:
            return G.pyramide(c, V=vol.group(1))
        if ar:
            return G.pyramide(c, arete=ar, aire_totale=bool(re.search(r"aire totale|surface totale", k)))
        return G.pyramide(c, h=h, aire_totale=bool(re.search(r"aire totale|surface totale|apotheme", k)))
    if "cone" in k:
        r = val([r"rayon(?: de la base)?\s*r", r"rayon", r"\br"])
        if not r:
            d = val([r"diametre"])
            r = str(F(d) / 2) if d else None
        h = val([r"hauteur\s*h", r"hauteur", r"\bh"])
        l = val([r"apotheme", r"generatrice"])
        vol = re.search(r"v\s*=\s*(\d+(?:\.\d+)?)", t)
        at = bool(re.search(r"aire totale|surface totale", k))
        if not r:
            raise Incompris("Il me faut le rayon (ou le diamètre) de la base du cône.")
        return G.cone(r, h=h, l=l if not h else None, V=vol.group(1) if vol and not h else None, pi=pi or 3, aire_totale=at)
    if "cylindre" in k:
        r = val([r"rayon\s*r", r"rayon", r"\br"])
        h = val([r"hauteur\s*h", r"hauteur", r"\bh"])
        return G.cylindre(r, h)
    raise Incompris()


# ======================================================================================== repère
def _repere(t0, k, pts):
    A = pts.get("A"); B = pts.get("B"); C = pts.get("C")
    P = lambda x: pts.get(x)
    if re.search(r"nature|rectangle|isocele|equilateral|iso-rectangle|isorectangle", k) and len(pts) >= 3 and A and B and C and not re.search(r"image|milieu|gravite|equation|circonscrit", k):
        return G.nature_triangle(A, B, C)
    if re.search(r"parallelogramme|carre", k):
        m = re.search(r"point\s+([A-Z])\b.*?([A-Z]{4})\s+soit un\s+(?:parall[eé]logramme|carr[eé])", t0, re.S | re.I) or re.search(r"([A-Z]{4})\s+soit un\s+(?:parall[eé]logramme|carr[eé]).*?point\s+([A-Z])", t0, re.S)
        if m:
            nom, ordre = (m.group(1), m.group(2)) if len(m.group(1)) == 1 else (m.group(2), m.group(1))
            if all(c in pts for c in ordre if c != nom):
                autres = [c for c in ordre if c != nom]
                # sommets consécutifs : l'inconnu est l'opposé de celui qui n'est pas voisin ; on utilise AB = vecteur opposé
                i = ordre.index(nom)
                prec, suiv, opp = ordre[(i - 1) % 4], ordre[(i + 1) % 4], ordre[(i + 2) % 4]
                Pp, Ps, Po = pts[prec], pts[suiv], pts[opp]
                M = (Pp[0] + Ps[0] - Po[0], Pp[1] + Ps[1] - Po[1])
                s = G.Sol("Parallélogramme %s : coordonnées de %s" % (ordre, nom), t0)
                s.p("Dans un parallélogramme, les diagonales ont le même milieu : le milieu de [%s%s] est celui de [%s%s]. On en déduit %s = %s + %s − %s." % (prec, suiv, nom, opp, nom, prec, suiv, opp))
                s.m("x = %s + %s − %s = %s" % (G.fr(Pp[0], True), G.fr(Ps[0], True), G.fr(Po[0], True), G.fr(M[0])), "y = %s + %s − %s = %s" % (G.fr(Pp[1], True), G.fr(Ps[1], True), G.fr(Po[1], True), G.fr(M[1])))
                if "carre" in k:
                    s.astuce("pour un carré, il faut en plus que les côtés soient égaux et que l'angle soit droit : on peut le vérifier avec la nature du triangle formé par trois sommets.")
                s.fin("%s(%s ; %s)" % (nom, G.fr(M[0]), G.fr(M[1])), point=M)
                return s
    m = re.search(r"distances?\s*:?\s*((?:[A-Z]{2}\s*(?:,|et)?\s*)+)", t0)
    if m and "distance" in k:
        paires = re.findall(r"[A-Z]{2}", m.group(1))
        paires = [p_ for p_ in paires if p_[0] in pts and p_[1] in pts]
        if len(paires) >= 2:
            s0 = None
            for p_ in paires:
                r = G.distance(pts[p_[0]], pts[p_[1]], p_[0], p_[1])
                if s0 is None:
                    s0 = r
                    s0.titre = "Distances %s" % ", ".join(paires)
                    s0.blocs = [b for b in r.blocs if b[0] != "rep"]
                    s0.reponses = [r.reponse]
                else:
                    s0.blocs += [("h", "Distance %s" % p_)] + [b for b in r.blocs if b[0] != "rep"]
                    s0.reponses.append(r.reponse)
            s0.fin(" ; ".join(s0.reponses))
            return s0
    if "distance" in k:
        m = re.search(r"distance\s*:?\s*([A-Z])([A-Z])(?:\s*=\s*([^\n.;]+))?", t0)
        if m and m.group(1) in pts and m.group(2) in pts:
            att = m.group(3).replace("cm", "").strip() if m.group(3) else None
            return G.distance(pts[m.group(1)], pts[m.group(2)], m.group(1), m.group(2), attendu=att)
    if "milieu" in k:
        m = re.search(r"milieu\s+du\s+segment\s*\[?\s*([A-Z])([A-Z])", t0)
        if m and m.group(1) in pts and m.group(2) in pts:
            nom = re.search(r"point\s+([A-Z])\s+milieu", t0) or re.search(r"\b([A-Z])\s+milieu", t0)
            return G.milieu(pts[m.group(1)], pts[m.group(2)], m.group(1), m.group(2), nom.group(1) if nom else "K")
    if "gravite" in k and A and B and C:
        nom = re.search(r"point\s+([A-Z])\s+centre de gravit", t0)
        return G.centre_gravite(A, B, C, nom.group(1) if nom else "G")
    if "mediatrice" in k:
        m = re.search(r"\[\s*([A-Z])([A-Z])\s*\]", t0)
        if m and m.group(1) in pts and m.group(2) in pts:
            return G.mediatrice(pts[m.group(1)], pts[m.group(2)], m.group(1), m.group(2))
    if "mediane" in k and A and B and C:
        return G.mediane(A, B, C)
    if re.search(r"perpendiculaire", k):
        m = re.search(r"passant par\s*([A-Z]).*?perpendiculaire.*?\(\s*([A-Z])([A-Z])\s*\)", t0, re.S)
        if m and all(x in pts for x in m.groups()):
            return G.perpendiculaire(pts[m.group(1)], pts[m.group(2)], pts[m.group(3)], m.group(1), m.group(2), m.group(3))
    if re.search(r"equation (?:reduite|cartesienne)|equation de la droite", k):
        m = re.search(r"droite\s*(?:\(\s*[A-Z]\s*\))?\s*:?\s*\(\s*([A-Z])([A-Z])\s*\)", t0)
        if m and m.group(1) in pts and m.group(2) in pts:
            return G.droite_equation(pts[m.group(1)], pts[m.group(2)], m.group(1), m.group(2), "reduite" if "reduite" in k else "cartesienne")
    if "translation" in k:
        m = re.search(r"point\s+([A-Z])\s+image\s+(?:du point\s+|de\s+)?([A-Z])\s+par\s+la\s+translation\s+(?:du\s+vecteurs?|de)\s*:?\s*([A-Z])([A-Z])", t0)
        if m and m.group(2) in pts and m.group(3) in pts and m.group(4) in pts:
            Pa, Qa = pts[m.group(3)], pts[m.group(4)]
            return G.translation(pts[m.group(2)], (Qa[0] - Pa[0], Qa[1] - Pa[1]), m.group(1), m.group(3) + m.group(4), m.group(2))
    if "symetri" in k and "centre" in k:
        m = re.search(r"point\s+([A-Z][’']?)\s+image\s+(?:du point\s+|de\s+)?([A-Z])\s+par\s+la\s+symetrie\s+de\s+centre\s+([A-Z])", unicodedata.normalize("NFKD", t0).encode("ascii", "ignore").decode())
        if not m:
            m = re.search(r"point\s+([A-Z][’']?)\s+image\s+(?:du point\s+)?([A-Z])\s+par\s+la\s+sym[eé]trie\s+de\s+centre\s+([A-Z])", t0)
        if m and m.group(2) in pts and m.group(3) in pts:
            return G.symetrie_centrale(pts[m.group(2)], pts[m.group(3)], m.group(1), m.group(2), m.group(3))
    if "orthogon" in k and A and B and C:
        return G.orthogonaux(A, B, C)
    if "circonscrit" in k and A and B and C:
        m = re.search(r"rectangle en ([A-Z])", t0)
        return G.centre_circonscrit_rectangle(A, B, C, m.group(1) if m else "A")
    if re.search(r"coordonnees? (?:du |des )?vecteurs?", k):
        m = re.search(r"vecteurs?\s*:?\s*([A-Z])([A-Z])", t0)
        if m and m.group(1) in pts and m.group(2) in pts:
            return G.vecteur(pts[m.group(1)], pts[m.group(2)], m.group(1), m.group(2))
    raise Incompris("Je vois des points mais pas ce qu'il faut calculer.")


# ======================================================================================== triangles
def _triangle(t0, k):
    L = longueurs(t0)
    t = unicodedata.normalize("NFKC", t0)
    droit = re.search(r"rectangle en\s*([A-Z])", t)
    if re.search(r"reciproque", k) and "pythagore" in k and len(L) >= 3:
        n = list(L)
        return G.pythagore_reciproque(L[n[0]], L[n[1]], L[n[2]], tuple(n[:3]))
    if re.search(r"reciproque", k) and "thales" in k:
        g = lambda a: L.get(a)
        return G.thales_reciproque(g("AM"), g("AB"), g("AN"), g("AC"))
    if "thales" in k:
        cherche = re.search(r"calcul\w*\s*:?\s*(?:la valeur de\s*:?\s*)?([A-Z]{2})", t)
        return G.thales(AM=L.get("AM"), AB=L.get("AB"), AN=L.get("AN"), AC=L.get("AC"), MN=L.get("MN"), BC=L.get("BC"), cherche=cherche.group(1) if cherche else "MN")
    if "hauteur" in k and len(L) >= 2 and re.search(r"pied de la hauteur|BH|AH", t):
        m = re.search(r"([A-Z]H)", t)
        n = list(L)
        return G.hauteur_triangle_rectangle(L[n[0]], L[n[1]], L[n[2]] if len(L) > 2 else F(0)) if len(L) > 2 else None
    if "pythagore" in k and len(L) >= 2:
        n = list(L)
        cherche = re.search(r"(?:calculer|calcule|prouver)\s*:?\s*(?:la valeur (?:exacte )?de\s*:?\s*)?([A-Z]{2})", t)
        c = cherche.group(1) if cherche else None
        sommet = droit.group(1) if droit else None
        if sommet:
            hyp = [x for x in ("AB", "AC", "BC") if sommet not in x]
            hyp = hyp[0] if hyp else "BC"
            if hyp in L:
                autre = [x for x in L if x != hyp][0]
                return G.pythagore_cote(L[hyp], L[autre], (n[0], n[1], hyp), c or [x for x in ("AB", "AC", "BC") if x not in L][0])
            return G.pythagore_hypotenuse(L[n[0]], L[n[1]], (n[0], n[1], hyp), sommet)
    return None


# ======================================================================================== algèbre / numérique
def _expr_math(tm):
    return tm.strip().rstrip(".")


def _algebre(t0, k, tm):
    nom, expr = extraire_expression(t0)
    expr_m = nettoie_math(expr)
    # notation scientifique / décimale / ingénieur
    if re.search(r"scientifique|ingenieur|ecriture decimale|notation decimale", k) and "=" in t0:
        return N.notation_scientifique(expr_m, nom if len(nom) == 1 else "B")
    # sans radical au dénominateur
    if re.search(r"sans radical", k):
        m = re.match(r"(.+?)/(.+)$", expr_m.replace("÷", "/"))
        if m:
            return N.sans_radical(m.group(1).strip("() "), m.group(2).strip("() "), nom if len(nom) == 1 else "C")
    if re.search(r"encadrement", k):
        m = re.search(r"(\d+[.,]\d+)\s*[≤<=]+\s*√\s*(\d+)\s*[≤<=]+\s*(\d+[.,]\d+)", unicodedata.normalize("NFKC", t0))
        if m:
            ex = re.search(r"encadrement\s+de\s*[:]?\s*(.+)$", unicodedata.normalize("NFKC", t0))
            return N.encadrement(nettoie_math(ex.group(1)) if ex else expr_m, int(m.group(2)), m.group(1).replace(",", "."), m.group(3).replace(",", "."))
    # domaine de définition / simplification d'une fraction rationnelle
    if re.search(r"domaine de definition|domaine de|simplifi", k) and "/" in expr_m and re.search(r"\(?\s*x", expr_m):
        mm = _separer_fraction(expr_m)
        if mm:
            val = re.search(r"(?:calculer|valeur numerique).*?(?:pour x\s*=\s*|\(\s*)([^)\s]+)", unicodedata.normalize("NFKC", t0))
            return N.domaine_fraction(mm[0], mm[1], nom if len(nom) == 1 else "h", valeur=nettoie_math(val.group(1)) if val else None)
    # application affine
    if re.search(r"application affine", k) and re.search(r"\(\s*[-−]?\d", t0):
        pts = re.findall(r"\(\s*(-?\d+(?:[.,]\d+)?)\s*\)\s*=\s*(-?\d+(?:[.,]\d+)?)", unicodedata.normalize("NFKC", t0).replace(MOINS, "-"))
        if len(pts) >= 2:
            (x1, y1), (x2, y2) = pts[0], pts[1]
            return N.affine_deux_points(F(x1.replace(",", ".")), F(y1.replace(",", ".")), F(x2.replace(",", ".")), F(y2.replace(",", ".")), "h")
    if "amplitude" in k:
        m = re.search(r"([\[\]])\s*(-?\d+(?:[.,]\d+)?)\s*;\s*(-?\d+(?:[.,]\d+)?)\s*([\[\]])", unicodedata.normalize("NFKC", t0).replace(MOINS, "-"))
        if m:
            return N.intervalle_info(F(m.group(2).replace(",", ".")), F(m.group(3).replace(",", ".")), m.group(1) == "[", m.group(4) == "]")
    # systèmes
    if re.search(r"systeme", k) and "inequation" not in k:
        eqs = re.findall(r"([^;{}\n]+?=[^;{}\n]+)", apres_deux_points(unicodedata.normalize("NFKC", t0)))
        eqs = [e.strip() for e in eqs if "y" in e]
        if len(eqs) >= 2:
            meth = "determinant" if "determinant" in k else ("substitution" if "substitution" in k else ("addition" if "addition" in k else "auto"))
            return N.systeme(eqs[0], eqs[1], meth)
    # inéquations
    if re.search(r"inequation", k):
        corps = nettoie_math(apres_deux_points(t0)).replace("R", "")
        if re.search(r"systeme", k) or "{" in corps or corps.count(";") >= 1 and re.search(r"[<>≤≥]", corps):
            parts = [p.strip() for p in re.split(r"[;\n{}]", corps) if re.search(r"[<>≤≥]", p)]
            if len(parts) >= 2:
                return N.systeme_inequations(parts)
        if len(re.findall(r"[<>≤≥]", corps)) >= 2:
            return N.double_inequation(corps)
        return N.inequation(corps)
    # équations
    if re.search(r"equation", k) or ("resoudre" in k or "resous" in k):
        corps = nettoie_math(apres_deux_points(t0))
        corps = re.sub(r"^\s*(?:[a-z]|\d{1,2})\s*[.)]\s+", "", corps)
        corps = couper_prose(re.sub(r"^\s*[a-zA-Z]\s*\(\s*x\s*\)\s*:?\s*", "", corps))
        if "=" in corps:
            g, d = corps.split("=", 1)
            if d.strip() in ("0",) and re.search(r"\)\s*\(|\)\s*x|x\s*\(", g) and _est_produit(g):
                return N.equation_produit(corps)
            return N.equation(corps)
    # factorisation / développement
    if re.search(r"develop", k) and re.search(r"factoris", k):
        nm = nom if len(nom) == 1 else "f"
        a, b = N.developper(expr_m, nm), N.factoriser(expr_m, nm)
        a.titre = "Développer puis factoriser %s(x)" % nm
        rep = a.reponse + "   ;   " + b.reponse
        a.blocs = a.blocs[:-1] + [("h", "Factorisation")] + b.blocs[:-1] + [("rep", rep)]
        a.reponse = rep
        a.valeurs.update(b.valeurs)
        return a
    if re.search(r"factoris|produit de(?:s)? facteurs|produit des facteurs", k):
        return N.factoriser(expr_m, nom if len(nom) == 1 else "f")
    if re.search(r"develop", k):
        return N.developper(expr_m, nom if len(nom) == 1 else "f")
    # radicaux
    if "√" in expr_m or "sqrt" in expr_m:
        return N.radicaux(expr_m, nom if len(nom) == 1 else "C")
    # calcul numérique avec fractions
    if re.search(r"fraction|irreductible|calcul|entier|montre", k):
        corps = expr_m
        qual = "entier" if re.search(r"entier", k) else ("irreductible" if re.search(r"irreductible", k) else None)
        return N.calcul_fraction(corps, nom if len(nom) == 1 else "A", montre_que=qual)
    raise Incompris()


def _est_produit(g):
    a = parse(g)
    return a[0] in ("mul",) or (a[0] == "neg" and a[1][0] == "mul")


def _separer_fraction(e):
    """« (x²−4)/((x−2)(x+1)) » ou « x²−4 sur … » -> (numérateur, dénominateur). Cherche la barre de fraction de plus bas niveau."""
    e = e.replace(" ", "")
    prof, pos = 0, None
    for i, c in enumerate(e):
        if c == "(":
            prof += 1
        elif c == ")":
            prof -= 1
        elif c == "/" and prof == 0:
            pos = i
    if pos is None:
        return None
    num, den = e[:pos], e[pos + 1:]
    strip = lambda s: s[1:-1] if s.startswith("(") and s.endswith(")") and _equilibre(s[1:-1]) else s
    return strip(num), strip(den)


def _equilibre(s):
    p = 0
    for c in s:
        p += (c == "(") - (c == ")")
        if p < 0:
            return False
    return p == 0
