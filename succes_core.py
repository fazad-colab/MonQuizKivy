# -*- coding: utf-8 -*-
"""
succes_core.py — 100 trophées, réalisations (points d'activité) et récompenses par paliers (comme dans Free Fire).

 * TROPHEES : 100 trophées = 20 « familles » × 5 niveaux (Bronze, Argent, Or, Platine, Diamant)
 * REALISATIONS : ~1 400 réalisations générées à partir des compteurs (bataille, collectionneur, carrière, événement, par chapitre / classe)
   chacune rapporte des POINTS D'ACTIVITÉ ; les points globaux et ceux de chaque catégorie débloquent des RÉCOMPENSES (xp, titres).
Les compteurs vivent dans un dict `data` sauvegardé avec la progression de l'élève :
    data = {"c": {compteur: n}, "chap": {"classe|chapitre": [bonnes, total]}, "classes": {classe: bonnes}, "dates": {id: "AAAA-MM-JJ"},
            "recl": ["glob:1000", ...], "titres": [...]}
"""
import datetime

NIVEAUX_TROPHEE = [("Bronze", "🥉"), ("Argent", "🥈"), ("Or", "🥇"), ("Platine", "💠"), ("Diamant", "💎")]

# (clé du compteur, nom, icône, description avec {n}, [5 seuils])
FAMILLES = [
    ("bonnes", "Calculateur", "🧮", "Réussir {n} bonnes réponses", [25, 100, 500, 2000, 10000]),
    ("total", "Infatigable", "💪", "Répondre à {n} questions", [50, 250, 1000, 4000, 20000]),
    ("combo_max", "Série de feu", "🔥", "Enchaîner {n} bonnes réponses d'affilée", [5, 10, 20, 35, 60]),
    ("rapides", "Éclair", "⚡", "Répondre juste en moins de 7 s, {n} fois", [10, 50, 200, 750, 3000]),
    ("examens", "Candidat", "📝", "Terminer {n} examens blancs", [1, 5, 15, 40, 100]),
    ("examens_16", "Mention très bien", "🎓", "Obtenir 16/20 ou plus à {n} examens", [1, 3, 8, 20, 50]),
    ("parfaits", "Sans faute", "🏅", "Réussir {n} examens parfaits (20/20)", [1, 2, 5, 10, 25]),
    ("sessions", "Assidu", "📚", "Lancer {n} sessions d'entraînement", [3, 15, 50, 150, 500]),
    ("jours", "Fidèle", "📅", "Jouer pendant {n} jours différents", [3, 10, 30, 100, 300]),
    ("serie_max", "Régulier", "🗓️", "Jouer {n} jours de suite", [3, 7, 14, 30, 100]),
    ("chapitres_vus", "Explorateur", "🧭", "Essayer {n} chapitres différents", [3, 10, 25, 50, 90]),
    ("classes_vues", "Voyageur", "🚀", "Étudier dans {n} classes différentes", [1, 2, 3, 5, 8]),
    ("cours_lus", "Studieux", "📖", "Ouvrir {n} cours dans Mes cours", [1, 5, 15, 40, 100]),
    ("niveau", "Ascension", "⛰️", "Atteindre le niveau de profil {n}", [3, 8, 15, 25, 40]),
    ("points_rang", "Gradé", "🎖️", "Cumuler {n} points de rang", [100, 1000, 5000, 20000, 80000]),
    ("defis", "Challenger", "🎯", "Terminer {n} défis et activités", [1, 5, 20, 60, 200]),
    ("multi_vict", "Duelliste", "⚔️", "Gagner {n} parties multijoueur", [1, 5, 15, 40, 100]),
    ("nuits", "Oiseau de nuit", "🦉", "Réviser {n} fois entre minuit et 5 h", [1, 3, 8, 20, 50]),
    ("avis", "Contributeur", "💬", "Envoyer {n} retours au développeur", [1, 3, 8, 20, 50]),
    ("recherches", "Curieux", "🔎", "Faire {n} recherches dans Mes cours", [1, 5, 20, 60, 200]),
]
POINTS_TROPHEE = [20, 50, 120, 300, 700]


def _trophees():
    out = []
    for cle, nom, ic, desc, seuils in FAMILLES:
        for k, (niv, em) in enumerate(NIVEAUX_TROPHEE):
            out.append({"id": "t_%s_%d" % (cle, k + 1), "famille": nom, "niveau": niv, "emoji": em, "icone": ic, "cle": cle, "seuil": seuils[k],
                        "titre": "%s %s" % (nom, niv), "desc": desc.format(n=seuils[k]), "points": POINTS_TROPHEE[k]})
    return out


TROPHEES = _trophees()                       # 100 exactement

# ---------------------------------------------------------------- réalisations (points d'activité)
PAL = [5, 15, 30, 60, 100]
NOMS_PAL = ["Initié", "Apprenti", "Confirmé", "Expert", "Maître"]


def _realisations(chapitres_par_classe):
    R = []

    def add(cat, rid, titre, desc, cle, seuil, pts):
        R.append({"id": rid, "cat": cat, "titre": titre, "desc": desc, "cle": cle, "seuil": seuil, "points": pts})

    # ---- BATAILLE : tout ce qui touche aux questions
    for i, n in enumerate([10, 25, 50, 100, 200, 300, 500, 750, 1000, 1500, 2000, 3000, 5000, 7500, 10000, 15000, 20000, 35000, 50000]):
        add("bataille", "b_bonnes_%d" % n, "Bonnes réponses ×%d" % n, "Réussir %d bonnes réponses au total" % n, "bonnes", n, 10 + 6 * i)
    for i, n in enumerate([20, 50, 100, 250, 500, 1000, 2500, 5000, 10000, 25000]):
        add("bataille", "b_total_%d" % n, "Questions ×%d" % n, "Répondre à %d questions au total" % n, "total", n, 8 + 5 * i)
    for i, n in enumerate([3, 5, 8, 10, 15, 20, 30, 40, 50, 75, 100, 150]):
        add("bataille", "b_combo_%d" % n, "Combo ×%d" % n, "Enchaîner %d bonnes réponses d'affilée" % n, "combo_max", n, 10 + 8 * i)
    for i, n in enumerate([10, 50, 100, 250, 500, 1000, 2500]):
        add("bataille", "b_rapide_%d" % n, "Réflexes ×%d" % n, "%d bonnes réponses en moins de 7 secondes" % n, "rapides", n, 12 + 8 * i)
    for i, n in enumerate([1, 3, 5, 10, 25, 50, 100, 200]):
        add("bataille", "b_exam_%d" % n, "Examens ×%d" % n, "Terminer %d examens blancs" % n, "examens", n, 15 + 10 * i)
    for i, n in enumerate([1, 3, 5, 10, 25, 50]):
        add("bataille", "b_ex16_%d" % n, "Mention ×%d" % n, "Obtenir 16/20 ou plus à %d examens" % n, "examens_16", n, 20 + 12 * i)
    for i, n in enumerate([1, 2, 3, 5, 10, 25]):
        add("bataille", "b_parf_%d" % n, "Perfection ×%d" % n, "Réussir %d examens à 20/20" % n, "parfaits", n, 40 + 25 * i)
    for i, n in enumerate([1, 3, 5, 10, 25, 50, 100, 250, 500]):
        add("bataille", "b_sess_%d" % n, "Sessions ×%d" % n, "Lancer %d sessions d'entraînement" % n, "sessions", n, 8 + 6 * i)
    for i, n in enumerate([1, 3, 5, 10, 25, 50, 100]):
        add("bataille", "b_multi_%d" % n, "Victoires ×%d" % n, "Gagner %d parties multijoueur" % n, "multi_vict", n, 15 + 10 * i)
    for i, n in enumerate([1, 5, 10, 25, 50, 100, 250]):
        add("bataille", "b_defis_%d" % n, "Défis ×%d" % n, "Terminer %d défis ou activités" % n, "defis", n, 12 + 9 * i)
    # par classe
    for cl in chapitres_par_classe:
        for i, n in enumerate([25, 75, 150, 300, 600, 1000, 2500]):
            add("bataille", "b_classe_%s_%d" % (cl, n), "%s : %d bonnes réponses" % (cl, n), "Réussir %d bonnes réponses en %s" % (n, cl), "classe:" + cl, n, 10 + 8 * i)
    # par chapitre (5 paliers) + précision
    for cl, chs in chapitres_par_classe.items():
        for ch in chs:
            kk = "%s|%s" % (cl, ch)
            for i, n in enumerate(PAL):
                add("bataille", "b_chap_%s_%d" % (kk, n), "%s — %s" % (ch, NOMS_PAL[i]), "%s : %d bonnes réponses dans « %s »" % (cl, n, ch), "chap:" + kk, n, 5 + 4 * i)
            add("bataille", "b_prec_%s" % kk, "%s — Précision" % ch, "%s : 80%% de réussite sur au moins 20 questions de « %s »" % (cl, ch), "prec:" + kk, 20, 40)

    # ---- COLLECTIONNEUR : explorer, lire, collectionner
    for i, n in enumerate([3, 5, 10, 20, 30, 40, 50, 60, 75, 90, 99]):
        add("collectionneur", "c_chap_%d" % n, "Explorateur ×%d" % n, "Essayer %d chapitres différents" % n, "chapitres_vus", n, 10 + 7 * i)
    for i, n in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9]):
        add("collectionneur", "c_classes_%d" % n, "Voyageur ×%d" % n, "Étudier dans %d classes différentes" % n, "classes_vues", n, 15 + 10 * i)
    for i, n in enumerate([1, 3, 5, 10, 20, 40, 75, 100, 200]):
        add("collectionneur", "c_cours_%d" % n, "Bibliothèque ×%d" % n, "Ouvrir %d cours dans Mes cours" % n, "cours_lus", n, 8 + 6 * i)
    for i, n in enumerate([1, 3, 5, 10, 25, 50, 100]):
        add("collectionneur", "c_rech_%d" % n, "Curieux ×%d" % n, "Faire %d recherches dans Mes cours" % n, "recherches", n, 5 + 5 * i)
    for i, n in enumerate([5, 10, 25, 50, 75, 100]):
        add("collectionneur", "c_troph_%d" % n, "Trophées ×%d" % n, "Obtenir %d trophées" % n, "trophees", n, 20 + 20 * i)
    for i, n in enumerate([1, 3, 8, 20, 50]):
        add("collectionneur", "c_avis_%d" % n, "Contributeur ×%d" % n, "Envoyer %d retours au développeur" % n, "avis", n, 10 + 10 * i)
    for cl, chs in chapitres_par_classe.items():            # « toutes les variantes d'un chapitre » : explorer les types de questions
        add("collectionneur", "c_cl_complet_%s" % cl, "%s complète" % cl, "Essayer chaque chapitre de %s" % cl, "complet:" + cl, len(chs), 60)

    # ---- CARRIÈRE : progression dans le temps
    for i, n in enumerate([1, 3, 7, 14, 30, 60, 100, 200, 365]):
        add("carriere", "k_jours_%d" % n, "Jours de jeu ×%d" % n, "Jouer pendant %d jours différents" % n, "jours", n, 10 + 12 * i)
    for i, n in enumerate([3, 7, 14, 30, 60, 100, 200]):
        add("carriere", "k_serie_%d" % n, "Série de %d jours" % n, "Jouer %d jours de suite" % n, "serie_max", n, 15 + 15 * i)
    for i, n in enumerate([2, 5, 8, 10, 15, 20, 25, 30, 40, 50]):
        add("carriere", "k_niv_%d" % n, "Niveau %d" % n, "Atteindre le niveau de profil %d" % n, "niveau", n, 10 + 10 * i)
    for i, n in enumerate([100, 500, 1000, 2500, 5000, 10000, 25000, 50000, 100000]):
        add("carriere", "k_rang_%d" % n, "%d points de rang" % n, "Cumuler %d points de rang" % n, "points_rang", n, 10 + 12 * i)

    # ---- ÉVÉNEMENT : moments particuliers
    for i, n in enumerate([1, 3, 8, 20, 50, 100]):
        add("evenement", "e_nuit_%d" % n, "Oiseau de nuit ×%d" % n, "Réviser %d fois entre minuit et 5 h" % n, "nuits", n, 10 + 10 * i)
    for i, n in enumerate([1, 5, 15, 40, 100]):
        add("evenement", "e_matin_%d" % n, "Lève-tôt ×%d" % n, "Réviser %d fois entre 5 h et 8 h" % n, "matins", n, 10 + 10 * i)
    for i, n in enumerate([1, 5, 15, 40, 100]):
        add("evenement", "e_we_%d" % n, "Week-end studieux ×%d" % n, "Réviser %d fois pendant un week-end" % n, "weekends", n, 10 + 10 * i)
    for cle, nom, desc in (("fetes", "Fêtes de fin d'année", "Jouer entre le 20 décembre et le 5 janvier"), ("rentree", "Rentrée des classes", "Jouer en septembre"),
                           ("independance", "Fête de l'indépendance", "Jouer le 6 juillet"), ("ramadan", "Mois de partage", "Jouer pendant le Ramadan (à la date de l'appareil)")):
        add("evenement", "e_%s" % cle, nom, desc, cle, 1, 30)
    return R


def definir(chapitres_par_classe):
    """Construit le catalogue des réalisations à partir du programme (dict classe -> chapitres)."""
    return _realisations(chapitres_par_classe)


# ---------------------------------------------------------------- paliers de récompenses
PALIERS_GLOBAUX = [1000, 2000, 4000, 6000, 8000, 10000, 15000, 20000, 30000, 40000]
PALIERS_CAT = {"bataille": [1000, 2000, 3000, 6000, 10000, 15000], "collectionneur": [300, 600, 1000, 1500, 2200],
               "carriere": [300, 600, 1000, 1500, 1900], "evenement": [100, 200, 350, 500]}
TITRES = ["Recrue", "Challenger", "Stratège", "Prodige", "Légende des Maths", "Mythe", "Titan", "Oracle", "Maître des nombres", "Grand Sage"]


def recompense(portee, seuil):
    """-> {'xp': n, 'titre': 'xxx' ou ''}  (portee = 'glob' ou une catégorie)."""
    base = {"glob": 60}.get(portee, 40)
    k = (PALIERS_GLOBAUX if portee == "glob" else PALIERS_CAT[portee]).index(seuil)
    r = {"xp": base * (k + 1), "titre": ""}
    if portee == "glob":
        r["titre"] = TITRES[min(k, len(TITRES) - 1)]
    return r


def _sain(data):
    data.setdefault("c", {})
    data.setdefault("chap", {})
    data.setdefault("classes", {})
    data.setdefault("dates", {})
    data.setdefault("recl", [])
    data.setdefault("titres", [])
    data.setdefault("jours_liste", [])
    return data


def valeur(data, cle, ctx=None):
    """Valeur courante du compteur `cle` (certains sont calculés)."""
    c = data["c"]
    if ":" in cle:
        t, k = cle.split(":", 1)
        if t == "classe":
            return data["classes"].get(k, 0)
        if t == "chap":
            return data["chap"].get(k, [0, 0])[0]
        if t == "prec":
            b, n = data["chap"].get(k, [0, 0])
            return n if (n >= 20 and b / float(n) >= 0.8) else 0
        if t == "complet":
            return sum(1 for kk in data["chap"] if kk.startswith(k + "|") and data["chap"][kk][1] > 0)
    if cle == "chapitres_vus":
        return sum(1 for v in data["chap"].values() if v[1] > 0)
    if cle == "classes_vues":
        return sum(1 for v in data["classes"].values() if v > 0) if False else len({k.split("|")[0] for k, v in data["chap"].items() if v[1] > 0})
    if cle == "trophees":
        return sum(1 for t in TROPHEES if t["id"] in data["dates"])
    if cle in ("niveau", "points_rang") and ctx:
        return ctx.get(cle, 0)
    return c.get(cle, 0)


def evaluer(data, catalogue, ctx=None, aujourdhui=None):
    """Débloque tout ce qui est atteint. Renvoie la liste des nouveautés [(type, dict)] (type = 'trophee' ou 'realisation')."""
    _sain(data)
    jour = (aujourdhui or datetime.date.today()).isoformat()
    nouveaux = []
    for t in TROPHEES:
        if t["id"] not in data["dates"] and valeur(data, t["cle"], ctx) >= t["seuil"]:
            data["dates"][t["id"]] = jour
            nouveaux.append(("trophee", t))
    for r in catalogue:
        if r["id"] not in data["dates"] and valeur(data, r["cle"], ctx) >= r["seuil"]:
            data["dates"][r["id"]] = jour
            nouveaux.append(("realisation", r))
    return nouveaux


def points(data, catalogue, cat=None):
    tot = 0
    for r in catalogue:
        if r["id"] in data["dates"] and (cat is None or r["cat"] == cat):
            tot += r["points"]
    if cat is None:
        tot += sum(t["points"] for t in TROPHEES if t["id"] in data["dates"])
    return tot


def paliers(data, catalogue, portee):
    """[(seuil, reclame, atteint, recompense)] pour 'glob' ou une catégorie."""
    pts = points(data, catalogue, None if portee == "glob" else portee)
    L = PALIERS_GLOBAUX if portee == "glob" else PALIERS_CAT[portee]
    return [(s, ("%s:%d" % (portee, s)) in data["recl"], pts >= s, recompense(portee, s)) for s in L]


def reclamer(data, catalogue, portee, seuil):
    """-> (ok, recompense) ; ne donne la récompense qu'une seule fois."""
    cle = "%s:%d" % (portee, seuil)
    if cle in data["recl"]:
        return False, None
    if points(data, catalogue, None if portee == "glob" else portee) < seuil:
        return False, None
    rec = recompense(portee, seuil)
    data["recl"].append(cle)
    if rec["titre"] and rec["titre"] not in data["titres"]:
        data["titres"].append(rec["titre"])
    return True, rec


# ---------------------------------------------------------------- enregistrement des événements de jeu
def noter_reponse(data, classe, chapitre, correct, rapide=False, combo=0, maintenant=None):
    _sain(data)
    c = data["c"]
    c["total"] = c.get("total", 0) + 1
    kk = "%s|%s" % (classe, chapitre)
    ch = data["chap"].setdefault(kk, [0, 0])
    ch[1] += 1
    if correct:
        c["bonnes"] = c.get("bonnes", 0) + 1
        ch[0] += 1
        data["classes"][classe] = data["classes"].get(classe, 0) + 1
        if rapide:
            c["rapides"] = c.get("rapides", 0) + 1
    c["combo_max"] = max(c.get("combo_max", 0), int(combo or 0))
    now = maintenant or datetime.datetime.now()
    noter_jour(data, now)


def noter_jour(data, now=None):
    """Met à jour jours de jeu, série de jours consécutifs et compteurs d'événements (nuit, matin, week-end, fêtes…)."""
    _sain(data)
    now = now or datetime.datetime.now()
    c = data["c"]
    jour = now.date().isoformat()
    L = data["jours_liste"]
    if not L or L[-1] != jour:
        if L:
            prec = datetime.date.fromisoformat(L[-1])
            c["serie"] = c.get("serie", 1) + 1 if (now.date() - prec).days == 1 else 1
        else:
            c["serie"] = 1
        L.append(jour)
        del L[:-400]
        c["jours"] = c.get("jours", 0) + 1
        c["serie_max"] = max(c.get("serie_max", 0), c["serie"])
        h = now.hour
        if h < 5:
            c["nuits"] = c.get("nuits", 0) + 1
        elif h < 8:
            c["matins"] = c.get("matins", 0) + 1
        if now.weekday() >= 5:
            c["weekends"] = c.get("weekends", 0) + 1
        m, d = now.month, now.day
        if (m == 12 and d >= 20) or (m == 1 and d <= 5):
            c["fetes"] = 1
        if m == 9:
            c["rentree"] = 1
        if m == 7 and d == 6:
            c["independance"] = 1


def noter_session(data):
    _sain(data)
    data["c"]["sessions"] = data["c"].get("sessions", 0) + 1


def noter_examen(data, note_sur_20):
    _sain(data)
    c = data["c"]
    c["examens"] = c.get("examens", 0) + 1
    if note_sur_20 >= 16:
        c["examens_16"] = c.get("examens_16", 0) + 1
    if note_sur_20 >= 20:
        c["parfaits"] = c.get("parfaits", 0) + 1


def incrementer(data, cle, n=1):
    _sain(data)
    data["c"][cle] = data["c"].get(cle, 0) + n
