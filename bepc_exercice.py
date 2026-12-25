# -*- coding: utf-8 -*-
"""
bepc_exercice.py — corrige un EXERCICE ENTIER lu par le scanner (ou tapé) : plusieurs questions numérotées, avec les données de l'énoncé
(points du repère, longueurs, tableau statistique, expression de f) réutilisées par chaque question.

    exo = corriger_exercice(texte_lu)        # -> Exercice : .intro, .questions [Question(num, texte, sol, erreur)], .texte(), .resume()

Étapes :
  1. reparer()      : erreurs classiques de l'OCR (O/0, l/1, × lu x, « 2 3 » = fraction aplatie, tirets, exposants perdus…)
  2. decouper()     : introduction + questions « 1. », « 2) », sous-questions « a. », « b) »
  3. contexte       : points A(…;…), longueurs AB = …, tableau xi / ni, classes [a ; b[, f(x) = … s'accumulent d'une question à l'autre
  4. chaque question est résolue par bepc_corrige.corriger(question + contexte) ; ce que le moteur ne sait pas faire est dit honnêtement
"""
import re
import unicodedata
from fractions import Fraction as F

import bepc_geo as G
import bepc_num as N
from bepc_alg import MOINS, preparer
from bepc_corrige import Incompris, cle, corriger, longueurs, points


# ======================================================================================== 1. réparer le texte lu
def reparer(t):
    t = preparer(t)
    t = t.replace("\u00a0", " ").replace("\u2009", " ").replace("’", "'")
    t = re.sub(r"[‒–—−]", MOINS, t)
    t = re.sub(r"(?<=\d)[Oo](?=\d)|(?<=\d)[Oo]\b|\b[Oo](?=\d)", "0", t)               # O lu à la place de 0
    t = re.sub(r"(?<=\d)[lI|](?=\d)|(?<=\d)[lI|]\b", "1", t)                          # l / I lu à la place de 1
    t = re.sub(r"(?<==)\s*[Oo]\b", " 0", t)                                           # « = O » lu à la place de « = 0 »
    t = re.sub(r"\bV(?=[\d(])", "√", t)
    t = t.replace("✓", "√").replace("¬", MOINS)
    t = re.sub(r"(?<=\d)\s*[xX]\s*(?=\d)", " × ", t)
    t = re.sub(r"\bPGDC\b|\bP\.G\.D\.C\b", "PGDC", t)
    t = re.sub(r"[ \t]+", " ", t)
    return "\n".join(l.strip() for l in t.split("\n") if l.strip())


def fractions_aplaties(expr):
    """Texte tiré d'un PDF ou d'un OCR sans barre de fraction : « 2 3 + 14 15 ÷ 7 25 » -> « 2/3 + 14/15 ÷ 7/25 » (deux entiers qui se suivent là où
    une opération était attendue forment un numérateur et son dénominateur). Sans effet si l'expression contient déjà des « / »."""
    if "/" in expr:
        return expr
    return re.sub(r"(?<![\d.,/^])(\d+)\s+(\d+)(?![\d.,])", r"\1/\2", expr)


# ======================================================================================== 2. découper
RE_NUM = re.compile(r"(?m)^\s*(?:Exercice\s*\d*\s*[:.]?\s*(?:«[^»]*»)?\s*)?(\d{1,2})\s*[.)]\s+(?=\S)")
RE_SOUS = re.compile(r"(?m)^\s*([a-h])\s*[.)]\s+(?=\S)")


class Question:
    def __init__(self, num, texte):
        self.num, self.texte = num, texte.strip()
        self.sol, self.erreur, self.consigne = None, None, ""


class Exercice:
    def __init__(self, intro, questions):
        self.intro, self.questions = intro, questions

    def resume(self):
        ok = sum(1 for q in self.questions if q.sol)
        return "%d question(s) corrigée(s) sur %d" % (ok, len(self.questions))

    def texte(self):
        out = []
        if self.intro:
            out += ["ÉNONCÉ : " + self.intro, ""]
        for q in self.questions:
            out += ["━━ Question %s ━━" % q.num, q.texte, ""]
            out.append(q.sol.texte() if q.sol else "(%s)" % q.erreur)
            out.append("")
        return "\n".join(out)


def decouper(texte):
    """-> (introduction, [(numéro, texte)]). Si rien n'est numéroté, tout est une seule question."""
    t = reparer(texte)
    marques = list(RE_NUM.finditer(t))
    if not marques:
        return "", [("1", t)]
    intro = t[:marques[0].start()].strip()
    qs = []
    for i, m in enumerate(marques):
        fin = marques[i + 1].start() if i + 1 < len(marques) else len(t)
        corps = t[m.end():fin].strip()
        subs = list(RE_SOUS.finditer(corps))
        if len(subs) >= 2:
            tete = corps[:subs[0].start()].strip()
            for j, sm in enumerate(subs):
                f2 = subs[j + 1].start() if j + 1 < len(subs) else len(corps)
                qs.append(("%s.%s" % (m.group(1), sm.group(1)), (tete + " " + corps[sm.end():f2]).strip()))
        else:
            qs.append((m.group(1), corps))
    return intro, qs


# ======================================================================================== 3. contexte
def tableau_stat(t):
    """Cherche dans le texte un tableau statistique ; retourne {"type": "discret"|"classes"|"qualitatif", ...} ou None."""
    k = t.replace(",", ".")
    mx = re.search(r"(?:xi|caract[eè]res?|notes?|valeurs?)\s*[:=|]?\s*((?:-?\d+(?:\.\d+)?[\s;,|]+){2,}-?\d+(?:\.\d+)?)", k, re.I)
    mn = re.search(r"(?:ni|effectifs?)\s*[:=|]?\s*((?:\d+[\s;,|]+){2,}\d+)", k, re.I)
    cl = re.findall(r"\[\s*(-?\d+(?:\.\d+)?)\s*[;.,]\s*(-?\d+(?:\.\d+)?)\s*\[", k)
    if len(cl) >= 3:
        ne = re.search(r"(?:effectifs?|nombre[^\n]*?)\s*[:=|]?\s*((?:[a0-9]+\s+)+[a0-9]+)", k[k.rfind("[") + 1:], re.I) or re.search(r"(?:effectifs?)[^\n0-9a]*((?:\d+[\s|]+){2,}\d+)", k, re.I)
        if ne:
            ns = [int(x) for x in re.findall(r"\d+", ne.group(1))]
            if len(ns) >= len(cl):
                return {"type": "classes", "bornes": [(F(a), F(b)) for a, b in cl], "ns": ns[:len(cl)]}
    if mx and mn:
        xs = re.findall(r"-?\d+(?:\.\d+)?", mx.group(1))
        ns = [int(x) for x in re.findall(r"\d+", mn.group(1))]
        if len(xs) == len(ns):
            return {"type": "discret", "xs": xs, "ns": ns}
    mq = re.search(r"(?:xi|caract[eè]res?)\s*[:=|]?\s*((?:[A-Za-zÀ-ÿ'’\-]{2,}[\s|]+){2,})\s*(?:effectifs?|ni)\s*[:=|]?\s*((?:\d+[\s|]+)+\d+)", t, re.I)
    if mq:
        mods = [w for w in re.findall(r"[A-Za-zÀ-ÿ'’\-]{2,}", mq.group(1)) if w.lower() not in ("xi", "ni", "effectifs", "effectif", "caractères", "caracteres")]
        ns = [int(x) for x in re.findall(r"\d+", mq.group(2))]
        if len(mods) == len(ns):
            return {"type": "qualitatif", "modalites": mods, "ns": ns}
    return None


def contexte(intro, questions_avant):
    """Données communes réutilisables : points, longueurs, tableau, phrase de l'énoncé."""
    brut = "\n".join([intro] + [q for q in questions_avant])
    ctx = {"points": points(brut), "longueurs": longueurs(brut), "tableau": tableau_stat(brut), "brut": brut, "defs": definitions(brut)}
    return ctx


def definitions(texte):
    """f(x) = expression  (la dernière définition rencontrée de chaque lettre gagne)."""
    from bepc_corrige import couper_prose
    out = {}
    for m in re.finditer(r"(?<![A-Za-z])([a-zA-Z])\s*\(\s*x\s*\)\s*=\s*([^\n]+)", texte):
        e = couper_prose(m.group(2))
        e = re.split(r"\s+(?:et|puis)\s+[a-z]\s*\(", e)[0].strip()
        if re.search(r"\d|x", e) and e.strip() not in ("0", "0.") and not re.search(r"=\s*0\s*$", e) and "forme" not in e:
            out[m.group(1)] = e
    return out


def consigne_complete(texte_q, ctx):
    """La question plus ce qu'on sait déjà : points (« A(1 ; 2) »), longueurs, tableau."""
    extra = []
    qp = points(texte_q)
    for nom, P in ctx["points"].items():
        if nom not in qp:
            extra.append("%s(%s ; %s)" % (nom, G.fr(P[0]), G.fr(P[1])))
    ql = longueurs(texte_q)
    for nom, v in ctx["longueurs"].items():
        if nom not in ql:
            extra.append("%s = %s" % (nom, G.nombre(v)))
    for n, e in (ctx.get("defs") or {}).items():
        if re.search(r"(?<![A-Za-z])%s'?\s*\(" % n, texte_q) and not re.search(r"%s\s*\(\s*x\s*\)\s*=\s*[^0\s]" % n, texte_q):
            extra.append("%s(x) = %s" % (n, e))
    tb = ctx.get("tableau")
    if tb and not tableau_stat(texte_q):
        if tb["type"] == "discret":
            extra.append("xi = %s ; ni = %s" % (" ".join(tb["xs"]), " ".join(map(str, tb["ns"]))))
    return (texte_q.rstrip(". ") + " . " + " ; ".join(extra)) if extra else texte_q


# ======================================================================================== 4. résoudre
def _stat_question(q, ctx, intro):
    k = cle(q)
    tb = ctx.get("tableau")
    if not tb:
        return None
    if re.search(r"population|individu|caractere|nature|modalite", k) and not re.search(r"mode\b|moyenne|mediane", k):
        return _vocabulaire(q, ctx, intro, tb)
    if tb["type"] == "classes":
        qs = ["total"]
        if re.search(r"modale", k):
            qs.append("classe_modale")
        if re.search(r"moyenne|centre", k):
            qs.append("moyenne")
        if re.search(r"frequence|pourcentage", k):
            qs.append("frequences")
        seuil = None
        m = re.search(r"(?:au moins|plus de|superieur\w* ou egal\w* a|>=|≥)\s*(\d+(?:[.,]\d+)?)", k)
        if m:
            qs.append("pct_ge")
            seuil = m.group(1).replace(",", ".")
        if re.search(r"cumul", k):
            qs.append("cumul")
        return G.stat_classes(tb["bornes"], tb["ns"], "caractère", tuple(qs), seuil)
    if tb["type"] == "qualitatif":
        return G.stat_qualitatif(tb["modalites"], tb["ns"])
    qs = []
    if re.search(r"effectif total|combien|total", k):
        qs.append("total")
    if re.search(r"\bmode\b|modal|plus frequent|plus fréquent", k):
        qs.append("mode")
    if "moyenne" in k:
        qs.append("moyenne")
    if "mediane" in k:
        qs.append("mediane")
    if "etendu" in k:
        qs.append("etendue")
    if re.search(r"frequence", k):
        qs.append("frequences")
    if re.search(r"cumul", k):
        qs.append("cumul")
    seuil = None
    m = re.search(r"(?:au moins|superieur\w* ou egal\w* a|>=|≥|plus de)\s*(\d+(?:[.,]\d+)?)", k)
    if m and re.search(r"pourcentage|proportion", k):
        qs.append("pct_ge")
        seuil = m.group(1).replace(",", ".")
    if not qs:
        return None
    return G.stat_discrete(tb["xs"], tb["ns"], "note", tuple(qs), seuil)


def _vocabulaire(q, ctx, intro, tb):
    k = cle(q)
    s = N.Sol("Vocabulaire de la statistique", q)
    phrase = intro or ctx["brut"][:200]
    m = re.search(r"(?:par|de|d')\s*(?:les|des|l')\s*([^.,:\n]{4,60})", phrase)
    pop = m.group(1).strip() if m else "l'ensemble des individus étudiés"
    car = re.search(r"(?:les|des)\s+(notes?|moyennes?|[a-zéèêàç]+s?)\s+(?:obtenu\w*|relev\w*|not\w*)", phrase, re.I)
    nat = {"discret": "quantitatif discret (des nombres isolés)", "classes": "quantitatif continu (valeurs regroupées en classes)", "qualitatif": "qualitatif (ce ne sont pas des nombres)"}[tb["type"]]
    total = sum(tb["ns"])
    s.p("La population statistique est l'ensemble des individus sur lesquels on a fait l'étude ; l'individu est un élément de cette population ; le caractère est ce qu'on observe sur chaque individu.")
    s.m("Population : %s (effectif total %d)" % (pop, total), "Caractère étudié : %s" % (car.group(1) if car else "voir l'énoncé"), "Nature du caractère : %s" % nat)
    if tb["type"] == "qualitatif":
        s.m("Modalités : %s" % ", ".join(tb["modalites"]))
    s.fin("population : %s ; effectif total : %d ; nature : %s" % (pop, total, nat.split(" (")[0]))
    return s


def _repere_vecteur_ij(q, ctx):
    """« Écrire le vecteur OA en fonction des vecteurs oi et oj »."""
    m = re.search(r"vecteur\s*([O])([A-Z])\s+en fonction", q)
    if m and m.group(2) in ctx["points"]:
        return G.vec_decomp(ctx["points"][m.group(2)], m.group(2))
    return None


def resoudre_question(q, ctx, intro):
    """Retourne (Sol, erreur)."""
    k = cle(q)
    try:
        r = _vecteur_special(q, ctx) or _avec_fonctions(q, ctx) or _triangle_contexte(q, ctx)
        if r:
            return r, None
        if ctx.get("tableau") and re.search(r"population|individu|caractere|nature|mode\b|moyenne|mediane|etendue|effectif|frequence|pourcentage|cumul|classe|modale|centre|frequent|combien|elu|qui est|nombre total|adherent", k) and not points(q):
            r = _stat_question(q, ctx, intro)
            if r:
                return r, None
        if re.search(r"(?:cette|cet|ce)\s+(?:pyramide|cone|cône|cylindre|solide)", q) and re.search(r"pyramide|cone|cylindre", cle(ctx["brut"])):
            return corriger(re.sub(r"^\s*", "", " ".join(l for l in ctx["brut"].split("\n") if not re.match(r"\s*\d+[.)]", l)) + " . " + q)), None
        return corriger(consigne_complete(q, ctx)), None
    except Incompris as e:
        return None, "Je n'ai pas su corriger cette question automatiquement."
    except Exception as e:
        return None, "Cette question dépasse ce que je sais faire pour l'instant (%s)." % type(e).__name__


def _avec_fonctions(q, ctx):
    """Questions qui parlent d'une fonction définie plus haut : « Simplifie h(x) », « Factoriser f », « Calculer h'(√3) », « f(x) ≥ 0 »."""
    from bepc_corrige import _separer_fraction, nettoie_math
    k = cle(q)
    defs = ctx.get("defs") or {}
    noms = [n for n in re.findall(r"(?<![A-Za-z])([a-zA-Z])'?\s*\(\s*[^)]*\)", q) if n in defs]
    if not noms:
        return None
    n = noms[0]
    expr = nettoie_math(defs[n])
    a_expr_dans_q = re.search(r"(?<![A-Za-z])%s\s*\(\s*x\s*\)\s*=\s*[^0\s]" % n, q)
    if re.search(r"simplifi|domaine", k) and "/" in expr and not a_expr_dans_q:
        mm = _separer_fraction(expr)
        if mm:
            return N.domaine_fraction(mm[0], mm[1], n)
    v = re.search(r"%s'\s*\(\s*([^)]+?)\s*\)" % n, q)
    pv = re.search(r"pour\s+x\s*=\s*(\S+)", q)
    if pv and re.search(r"calcul|valeur", k) and "/" in expr:
        mm = _separer_fraction(expr)
        if mm:
            return N.domaine_fraction(mm[0], mm[1], n, valeur=nettoie_math(pv.group(1).rstrip(".")))
    if v and re.search(r"calcul|valeur", k) and "/" in expr:
        mm = _separer_fraction(expr)
        if mm:
            return N.domaine_fraction(mm[0], mm[1], n, valeur=nettoie_math(v.group(1)))
    if re.search(r"factoris", k) and re.search(r"resou|resoud", k) and re.search(r"%s\s*\(\s*x\s*\)\s*=\s*0" % n, q):
        a = N.factoriser(expr, n)
        b = N.equation_produit(_produit_apres(a, n) + " = 0")
        a.blocs = a.blocs[:-1] + [("h", "Résolution de %s(x) = 0" % n)] + b.blocs + [("rep", a.reponse + "   ;   " + b.reponse)]
        a.reponse = a.reponse + "   ;   " + b.reponse
        a.valeurs.update(b.valeurs)
        return a
    if re.search(r"factoris|produit (?:de|des) facteurs|forme factoris|peut s'ecrire", k) and not a_expr_dans_q or re.search(r"montre que la forme factoris", k):
        return N.factoriser(expr, n)
    if re.search(r"resou|resoud", k) and re.search(r"%s\s*\(\s*x\s*\)\s*(?:=\s*0|[<>≤≥])" % n, q.replace("<=", "≤").replace(">=", "≥")):
        m = re.search(r"%s\s*\(\s*x\s*\)\s*(=|<=|>=|<|>|≤|≥)\s*(-?\d+)" % n, q)
        if m:
            op = m.group(1)
            corps = "%s %s %s" % (expr, op, m.group(2))
            return N.equation(corps) if op == "=" else N.inequation(corps)
    return None


def _triangle_contexte(q, ctx):
    """Triangle dont les trois côtés sont donnés plus haut (AB = 4 ; AC = 5 ; BC = 3) : sommet de l'angle droit, cos/sin/tan d'un angle, hauteur."""
    L = ctx.get("longueurs") or {}
    cotes = {frozenset(k): v for k, v in L.items() if len(k) == 2}
    if len(cotes) < 3:
        return None
    sommets = sorted(set("".join("".join(sorted(k)) for k in cotes)))
    if len(sommets) != 3:
        return None
    carres = sorted((v * v, "".join(sorted(k))) for k, v in cotes.items())
    if carres[0][0] + carres[1][0] != carres[2][0]:
        return None
    hyp = carres[2][1]
    droit = [s for s in sommets if s not in hyp][0]
    k = cle(q)
    lg = lambda a, b: cotes[frozenset(a + b)]
    m = re.search(r"(cosinus|sinus|tangente)\s+de\s+l'angle\s+([A-Z]{1,3})", q)
    if m:
        ang = m.group(2)
        sommet = ang if len(ang) == 1 else ang[1]
        if sommet == droit:
            return None
        autre = [s for s in sommets if s not in (sommet, droit)][0]
        adj, opp, h = lg(sommet, droit), lg(autre, droit), lg(sommet, autre)
        fn = {"cosinus": "cos", "sinus": "sin", "tangente": "tan"}[m.group(1)]
        c1, c2 = {"cos": (adj, h), "sin": (opp, h), "tan": (opp, adj)}[fn]
        return G.trigo_angle(c1, c2, fn, ang if len(ang) == 3 else "%s%s%s" % (autre, sommet, droit) if False else ang)
    m = re.search(r"hauteur issue (?:de l'angle |du sommet |de )\s*([A-Z])", q)
    if m and m.group(1) == droit:
        pied = re.search(r"pied de la hauteur[^.]*?\bpar\b|H", q)
        a, b = [s for s in sommets if s != droit]
        return G.hauteur_triangle_rectangle(lg(droit, a), lg(droit, b), lg(a, b), "%sH" % droit, droit)
    return None


def _produit_apres(sol, nom):
    """« f(x) = 2(x + 3)(x − 1) » -> « 2(x + 3)(x − 1) » (texte du produit factorisé obtenu)."""
    return sol.reponse.split("=", 1)[1].strip().split("   ;")[0]


def _vecteur_special(q, ctx):
    m = re.search(r"vecteur\s*([O])([A-Z])\s+en fonction", q) or re.search(r"coordonn[ée]es? (?:du point|de)\s*([A-Z]).{0,30}fonction des vecteurs", q)
    if m:
        nom = m.group(2) if m.lastindex and m.lastindex >= 2 else m.group(1)
        if nom in ctx["points"]:
            return G.vec_decomp(ctx["points"][nom], nom)
    return None


def corriger_exercice(texte):
    intro, qs = decouper(texte)
    exo_qs, vus = [], []
    for num, corps in qs:
        ctx = contexte(intro, vus + [corps])
        qobj = Question(num, corps)
        qobj.sol, qobj.erreur = resoudre_question(corps, ctx, intro)
        exo_qs.append(qobj)
        vus.append(corps)
    return Exercice(intro, exo_qs)
