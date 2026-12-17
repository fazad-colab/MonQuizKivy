# -*- coding: utf-8 -*-
"""
locky_core.py — logique de Locky, SANS dépendance à Kivy (donc testable partout).

 * progression quotidienne : +1 point par jour de connexion, 7 points = +1 niveau de Locky
 * analyse du joueur (réussite / échec, points forts / faibles)
 * messages contextuels (Locky réagit à ce que fait le joueur, plus de messages aléatoires)
 * règles d'autorisation de la calculatrice
 * petit évaluateur sûr (ast) pour la calculatrice de secours sur PC
"""
import base64
import datetime
import math
import os
import random
import time

JOURS_PAR_NIVEAU = 7
SEUIL_ANALYSE = 3                    # nb mini de réponses dans un chapitre pour le classer fort / faible
ACTIVITES_SANS_CALCULATRICE = ("Calcul Mental Éclair",)     # défis de calcul mental : interdite PAR LE SYSTÈME


def aujourd_hui():
    return datetime.date.today().isoformat()


# ------------------------------------------------------------------ progression
def maj_connexion(jours, dernier_jour, points, niveau, jour=None):
    """Enregistre la connexion du jour. Retourne (jours, dernier_jour, points, niveau, evenement).
    evenement : None (déjà compté aujourd'hui) | 'jour' | 'niveau'."""
    jour = jour or aujourd_hui()
    if dernier_jour == jour:
        return jours, dernier_jour, points, niveau, None
    jours += 1
    points += 1
    evt = "jour"
    if points >= JOURS_PAR_NIVEAU:
        points = 0
        niveau += 1
        evt = "niveau"
    return jours, jour, points, niveau, evt


# ------------------------------------------------------------------ analyse du joueur
def analyser(stats_chapitres):
    """stats_chapitres : {chapitre: [bonnes, total]} -> pourcentages + points forts / faibles."""
    total = bonnes = 0
    lignes = []
    for chap, v in (stats_chapitres or {}).items():
        try:
            b, t = int(v[0]), int(v[1])
        except Exception:
            continue
        total += t
        bonnes += b
        if t >= SEUIL_ANALYSE:
            lignes.append((chap, round(100.0 * b / t), t))
    reussite = round(100.0 * bonnes / total) if total else 0
    forts = sorted([x for x in lignes if x[1] >= 60], key=lambda x: (-x[1], -x[2]))[:3]
    faibles = sorted([x for x in lignes if x[1] < 60], key=lambda x: (x[1], -x[2]))[:3]
    return {"total": total, "reussite": reussite, "echec": (100 - reussite) if total else 0,
            "forts": [[c, p] for c, p, _ in forts], "faibles": [[c, p] for c, p, _ in faibles]}


# ------------------------------------------------------------------ calculatrice : qui a le droit ?
def calculatrice_permise(defi_actif=False, defi_genre="", defi_cle="", defi_titre="",
                         multi_actif=False, multi_autorisee=True, salle_active=False, salle_autorisee=True):
    """(autorisée, raison). Le système l'interdit dans les défis de calcul mental ;
    en session de groupe c'est le choix fait à la création de la session."""
    if defi_actif:
        if defi_cle in ACTIVITES_SANS_CALCULATRICE or "mental" in (defi_titre or "").lower() \
                or "mental" in (defi_cle or "").lower():
            return False, "Défi de calcul mental : calculatrice interdite par le système."
    if multi_actif and not multi_autorisee:
        return False, "Session de groupe : calculatrice non autorisée."
    if salle_active and not salle_autorisee:
        return False, "Salle en ligne : calculatrice non autorisée par l'hôte."
    return True, ""


# ------------------------------------------------------------------ messages contextuels
_T = {
    "menu": ["Salut {nom} ! Choisis ton activité.", "Prêt à grimper en grade, {nom} ?",
             "Un petit défi pour t'échauffer ?", "Je suis là si tu as besoin de moi !"],
    "choix_mode": ["{mode} : choisis ton cycle."],
    "choix_classe": ["Choisis ta classe, {nom}."],
    "entrainement": ["Entraînement : chaque erreur t'apprend quelque chose.", "Prends ton temps, la correction arrive après chaque réponse."],
    "examen": ["Examen : 10 questions, concentre-toi !", "Pas de correction avant la fin. Respire."],
    "defi": ["Défi « {titre} » : à toi de jouer !"],
    "defi_calcul_mental": ["Calcul mental : calculatrice interdite, tout dans la tête !"],
    "casse_tete": ["Choisis un casse-tête, ça muscle le cerveau."],
    "activites": ["Chaque activité débloque la suivante. Vise le grade requis !"],
    "multi": ["Session de groupe : bonne chance à tous !"],
    "hub_multi": ["Seul ou en groupe, c'est toi qui choisis."],
    "salle_attente": ["On attend les participants…"],
    "salle_question": ["Question {n} : lis bien avant de répondre."],
    "salle_fin": ["Session terminée, bravo à tous !"],
    "cours": ["Relis bien ces formules, elles reviendront !"],
    "stats": ["Voici ta progression, {nom}."],
    "evolution": ["Regarde ton évolution : tu avances !"],
    "ia": ["Pose ta question, je t'aide à comprendre."],
    "parametres": ["Ici tu règles l'appli. Touche-moi pour mon profil !"],
    "bonne": ["Bien joué !", "Exact !", "Parfait, continue !"],
    "bonne_rapide": ["Rapide et juste, bravo !"],
    "bonne_serie3": ["{combo} bonnes réponses d'affilée !"],
    "bonne_serie5": ["{combo} d'affilée ! Tu es en feu !"],
    "bonne_serie10": ["{combo} d'affilée ! Incroyable, {nom} !"],
    "fausse": ["Raté. Lis la démonstration, elle t'aidera.", "Pas grave, regarde l'explication."],
    "fausse2": ["Deux erreurs de suite : respire, relis l'énoncé."],
    "fausse3": ["Ça bloque ? Ouvre les Fiches Cours pour revoir la méthode."],
    "reponse_notee": ["Réponse enregistrée."],
    "bilan_examen_top": ["{note}/20 ! Excellent travail, {nom} !"],
    "bilan_examen_ok": ["{note}/20 : moyenne validée, continue !"],
    "bilan_examen_bas": ["{note}/20 : on retravaille ça ensemble."],
    "bilan_defi_top": ["{score}/{nb} : défi réussi !"],
    "bilan_defi_bas": ["{score}/{nb} : retente, tu vas y arriver."],
    "bilan_multi": ["Fin de partie ! Qui est le meilleur ?"],
    "niveau": ["Niveau {niveau} atteint ! Locky évolue !"],
    "promotion": ["Promotion ! Tu passes {rang} !", "{rang} ! Les autres joueurs ont du souci à se faire."],
    "jour": ["Jour {jours} ! +1 point de connexion ({pts}/7)."],
    "calc_interdite": ["Pas de calculatrice ici !"],
    "idle_question": ["Tu bloques ? Relis l'énoncé calmement.", "Élimine d'abord les réponses impossibles."],
    "idle_menu": ["Je m'ennuie… on fait un défi ?"],
}
_IMPORTANTS = {"promotion", "niveau", "jour", "calc_interdite", "bilan_examen_top", "bilan_examen_ok", "bilan_examen_bas",
               "bilan_defi_top", "bilan_defi_bas", "bilan_multi", "salle_fin"}
_ESPACEMENT = {"calme": 12.0, "normal": 4.0, "bavard": 2.0}
CTX_QUESTION = ("entrainement", "examen", "defi", "defi_calcul_mental", "salle_question", "multi")


class MessagesLocky:
    """Choisit le message selon l'événement ; limite la cadence (Locky ne parle plus n'importe quand)."""

    def __init__(self):
        self.dernier = 0.0
        self.serie_ko = 0
        self.dernier_texte = ""

    def choisir(self, evt, freq="normal", **kw):
        if evt == "bonne":
            self.serie_ko = 0
            combo = int(kw.get("combo", 0))
            evt = ("bonne_serie10" if combo >= 10 and combo % 5 == 0 else
                   "bonne_serie5" if combo >= 5 and combo % 5 == 0 else
                   "bonne_serie3" if combo == 3 else
                   "bonne_rapide" if kw.get("rapide") else "bonne")
        elif evt == "fausse":
            self.serie_ko += 1
            evt = "fausse3" if self.serie_ko == 3 else "fausse2" if self.serie_ko == 2 else "fausse"
        if evt.startswith("idle") and freq == "calme":
            return None
        modeles = _T.get(evt)
        if not modeles:
            return None
        now = time.time()
        if evt not in _IMPORTANTS and now - self.dernier < _ESPACEMENT.get(freq, 4.0):
            return None
        pool = [m for m in modeles if m != self.dernier_texte] or modeles
        texte = random.choice(pool)
        try:
            texte = texte.format(**{"nom": "", "mode": "", "titre": "", "n": "", "combo": "", "note": "", "score": "",
                                    "nb": "", "niveau": "", "jours": "", "pts": "", "rang": "", **kw}).replace("  ", " ").replace(" !", " !")
        except Exception:
            pass
        self.dernier, self.dernier_texte = now, texte
        return texte


# ------------------------------------------------------------------ évaluateur sûr (calculatrice de secours PC)
_FONCTIONS = {n: getattr(math, n) for n in
              ("sqrt", "sin", "cos", "tan", "asin", "acos", "atan", "sinh", "cosh", "tanh", "log10", "log2", "exp",
               "floor", "ceil", "factorial", "fabs")}
_FONCTIONS.update({"ln": math.log, "log": math.log10, "abs": abs, "cbrt": lambda x: math.copysign(abs(x) ** (1 / 3), x),
                   "C": math.comb, "P": math.perm})
_CONST = {"pi": math.pi, "e": math.e, "phi": (1 + 5 ** 0.5) / 2}


# ------------------------------------------------------------------ image de Locky (png, webp, jpg, jpeg)
_DOSSIER = os.path.dirname(os.path.abspath(__file__))
_EXTS = (".jpg", ".jpeg", ".webp", ".png")                  # ordre de préférence : le JPEG d'abord (léger)
_MIMES = {".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}


def chemin_locky():
    """Chemin de l'image de Locky : badges/locky.(png|webp|jpg|jpeg), sinon locky.* à côté du programme. '' si absente."""
    trouves = {}
    for dossier in (os.path.join(_DOSSIER, "badges"), _DOSSIER):
        try:
            noms = os.listdir(dossier)
        except Exception:
            continue
        for nom in noms:
            base, ext = os.path.splitext(nom)
            if base.lower() == "locky" and ext.lower() in _EXTS:
                trouves.setdefault(ext.lower(), os.path.join(dossier, nom))
        if trouves:
            break
    for ext in _EXTS:
        if ext in trouves:
            return trouves[ext]
    return ""


def locky_data_uri():
    """(data_uri, a_fond) : l'image de Locky intégrée à la page (aucun accès fichier nécessaire dans la WebView).
    a_fond = True pour un JPEG (pas de transparence : la page retire alors le fond uni). ('', False) si introuvable."""
    chemin = chemin_locky()
    if not chemin:
        return "", False
    try:
        with open(chemin, "rb") as f:
            brut = f.read()
    except Exception:
        return "", False
    ext = os.path.splitext(chemin)[1].lower()
    return "data:%s;base64,%s" % (_MIMES[ext], base64.b64encode(brut).decode("ascii")), ext in (".jpg", ".jpeg")
