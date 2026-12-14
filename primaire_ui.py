# -*- coding: utf-8 -*-
"""
primaire_ui.py — Maths du primaire : bannières défilantes en haut de l'accueil + missions d'algèbre (CP à CM2).

Réservé aux élèves du primaire : profil « Primaire » (classe CP, CE1, CE2, CM1 ou CM2). Les autres élèves ne voient rien de nouveau.
La page (missions, pavé numérique, étoiles, trophées) est dans primaire_page.py ; les exercices sont générés hors ligne.

Fichiers (user_data_dir, écriture atomique) :
  primaire.json          état complet de la page (étoiles, série, trophées, meilleurs scores)
  primaire_resume.json   petit résumé lu par l'accueil (série, étoiles, mission du jour faite ou non)
Les récompenses (RP/XP) passent par le même plafond quotidien que l'Espace Défis.
"""
import json
import os
import time

NIVEAUX_PRIMAIRE = ("CP", "CE1", "CE2", "CM1", "CM2")

# Bannières : (id, emoji, titre, accroche, couleur 1, couleur 2, famille d'exercices, titre de l'astuce, astuce)
BANNIERES = [
    ("table9", "🔮", "Le secret de la table de 9", "Tu vas être surpris(e) !", "#7b2ff7", "#f107a3", "case",
     "La table de 9", "Dans la table de 9, les deux chiffres du résultat font toujours 9 : 9 × 4 = 36 et 3 + 6 = 9. Magique, non ?"),
    ("zero", "0️⃣", "Zéro, le petit héros", "Sans lui, pas de 10, de 100 ni de 1000", "#00c6ff", "#0072ff", "suite",
     "Le zéro", "Grâce au zéro, on peut écrire 10, 100, 1000… Il garde la place quand il n'y a rien. Complète ces suites de nombres !"),
    ("balance", "⚖️", "Équilibre la balance", "Trouve le poids caché", "#f857a6", "#ff5858", "balance",
     "La balance", "Une balance équilibrée reste équilibrée si on enlève la même chose des deux côtés. C'est le secret des équations !"),
    ("fruits", "🍎", "Les fruits mystères", "Chaque fruit cache un nombre", "#f7971e", "#ffd200", "dessin",
     "Les fruits mystères", "Quand tu vois 🍎 + 🍎 = 8, c'est une équation : le fruit est un nombre caché. Tu fais de l'algèbre sans le savoir !"),
    ("detective", "🕵️", "Détective des nombres", "Je pense à un nombre…", "#11998e", "#38ef7d", "mystere",
     "Le nombre mystère", "Pour retrouver un nombre mystère, refais le chemin à l'envers, en commençant par la fin."),
    ("marche", "🧺", "Au marché de Moroni", "Mangues, bananes et KMF", "#ff9966", "#ff5e62", "histoire",
     "Les histoires du marché", "Les problèmes de tous les jours cachent des nombres à trouver : combien de paniers ? combien de cahiers ?"),
    ("formes", "📐", "Carrés, rectangles, triangles", "Trouve les côtés cachés", "#4facfe", "#00c2d4", "forme",
     "Le périmètre", "Le périmètre, c'est le tour d'une forme. Un carré a 4 côtés égaux, un triangle équilatéral a 3 côtés égaux."),
    ("temps", "⏰", "Le temps et les mesures", "Minutes, heures, mètres", "#fa709a", "#e0a800", "mesure",
     "Les mesures", "1 heure = 60 minutes, 1 mètre = 100 centimètres, 1 kilomètre = 1000 mètres. Retiens-les : ils servent partout !"),
    ("pair", "🎲", "Pair ou impair ?", "Les nombres ont des secrets", "#43e97b", "#1fb8a8", "suite",
     "Pair ou impair", "Un nombre pair finit par 0, 2, 4, 6 ou 8. Quand on compte de 2 en 2, on ne trouve que des nombres pairs."),
    ("dix", "🔟", "Multiplier par 10, facile !", "Un petit truc très utile", "#667eea", "#764ba2", "case",
     "Multiplier par 10", "Pour multiplier un nombre entier par 10, on ajoute un zéro à la fin : 7 × 10 = 70. Pour diviser par 10, on l'enlève : 70 ÷ 10 = 7."),
]


def _ecrire(chemin, texte):
    tmp = chemin + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(texte)
    os.replace(tmp, chemin)


class FonctionsPrimaire:

    # ------------------------------------------------------------------ qui est « primaire » ?
    def est_primaire(self):
        return (getattr(self, "classe_utilisateur", "") == ""
                or getattr(self, "niveau_utilisateur", "") in NIVEAUX_PRIMAIRE)

    def primaire_calcul_niveau(self):
        """Index 0..4 (CP..CM2) si le PROFIL est de primaire — la calculatrice est alors remplacée par les bâtonnets (CP)
        ou les opérations posées (CE1..CM2). None pour tous les autres niveaux (calculatrice normale)."""
        n = getattr(self, "niveau_utilisateur", "")
        return NIVEAUX_PRIMAIRE.index(n) if n in NIVEAUX_PRIMAIRE else None

    def outil_calcul_info(self):
        """(libellé court, icône, description) de l'outil de calcul adapté au profil."""
        niv = self.primaire_calcul_niveau()
        if niv is None:
            return ("CALCULATRICE", "\U0001F9EE", "Scientifique, convertisseur et historique (interdite pendant les défis de calcul mental).")
        if niv == 0:
            return ("BÂTONNETS", "\U0001F308", "Ajoute et retire des bâtonnets colorés pour voir ce qui reste.")
        return ("OPÉRATIONS POSÉES", "\u270F\uFE0F", "Pose ton addition, ta soustraction, ta multiplication ou ta division et trouve la réponse.")

    def outil_calcul_carte(self):
        """Carte « Calculatrice / Bâtonnets / Opérations posées » de l'accueil : page plein écran pour le primaire."""
        if self.primaire_calcul_niveau() is not None:
            ok, raison = self.calculatrice_permise()
            if not ok:
                self.toast(raison)
                return
            if self.page_outil_calcul():
                return
        self.locky_ouvrir_calculatrice()

    def page_outil_calcul(self):
        """Ouvre l'outil de calcul du primaire (bâtonnets / opérations posées). False si le profil n'est pas de primaire."""
        niv = self.primaire_calcul_niveau()
        if niv is None:
            return False
        return self.page_primaire({"outil": "calc", "niv": niv})

    def primaire_niveau(self):
        n = getattr(self, "niveau_utilisateur", "")
        if n in NIVEAUX_PRIMAIRE:
            return NIVEAUX_PRIMAIRE.index(n)
        # élève de niveau supérieur qui garde le primaire visible (Paramètres généraux) : on propose CM2, il peut changer
        return len(NIVEAUX_PRIMAIRE) - 1 if not self.est_primaire() else None

    def _prm_chemin(self, nom):
        return os.path.join(self.user_data_dir, nom)

    def _prm_lire(self, nom):
        try:
            with open(self._prm_chemin(nom), "r", encoding="utf-8") as f:
                d = json.load(f)
            return d if isinstance(d, dict) else {}
        except Exception:
            return {}

    # ------------------------------------------------------------------ page des missions
    def page_primaire(self, cible=None):
        """Ouvre les missions du primaire. `cible` : None (accueil des jeux) ou {mission, titre, astuce, i} venant d'une bannière."""
        if not self.pages_pretes():
            return False
        ov = self.locky_overlay
        ov.regler_mode("prm")
        reseau = {"niv": self.primaire_niveau()}
        ov.js("RAP.etat(%s);PRM.charger(%s,%s,%s)" % (json.dumps(self.rappels_pour_page()), json.dumps(self._prm_lire("primaire.json")), json.dumps(cible), json.dumps(reseau)))
        self._page_ouverte = True                      # la page d'origine reste « en cours » : la flèche ‹ y ramène
        return True

    # ------------------------------------------------------------------ bannières de l'accueil
    def primaire_bannieres(self):
        """Bannières défilantes (la bannière du jour en premier, l'ordre tourne chaque jour). Garde les actions en mémoire."""
        n = len(BANNIERES)
        debut = int(time.strftime("%j")) % n
        ordre = [BANNIERES[(debut + k) % n] for k in range(n)]
        self._ban_cb = [(lambda b=b: self.page_primaire({"mission": b[6], "titre": b[7], "astuce": b[8], "i": b[1]})) for b in ordre]
        return [{"id": b[0], "i": b[1], "t": b[2], "d": b[3], "c1": b[4], "c2": b[5]} for b in ordre]

    def primaire_ouvrir_banniere(self, i):
        cbs = getattr(self, "_ban_cb", [])
        if 0 <= i < len(cbs):
            cbs[i]()

    def primaire_item_accueil(self):
        r = self._prm_lire("primaire_resume.json")
        auj = time.strftime("%Y-%m-%d")
        fait = bool(r.get("fait")) and r.get("maj") == auj
        serie = int(r.get("serie", 0) or 0)
        etoiles = int(r.get("etoiles", 0) or 0)
        tag = ("🔥 %d j" % serie) if serie > 0 else "NOUVEAU"
        if fait:
            d = "Mission du jour réussie ✔ Tu as %d ⭐. Rejoue pour en gagner plus !" % etoiles
        else:
            d = "Ta mission du jour t'attend : 5 questions pour trouver le nombre caché."
        return {"t": "Maths du primaire", "d": d, "i": "🌟", "col": "#ffd400", "tag": tag, "etat": "new" if not fait else "",
                "cb": lambda: self.page_primaire()}

    # ------------------------------------------------------------------ événements venant de la page
    def primaire_evenement(self, e):
        k = e.get("k")
        if k == "save":
            try:
                brut = e.get("d") or "{}"
                json.loads(brut)
                _ecrire(self._prm_chemin("primaire.json"), brut)
                r = json.loads(e.get("r") or "{}")
                if isinstance(r, dict):
                    _ecrire(self._prm_chemin("primaire_resume.json"), json.dumps(r, ensure_ascii=False))
                    self.rappels_maj_etat()
            except Exception:
                pass
        elif k == "outil":
            self._prm_outil_plein = bool(e.get("v"))
        elif k == "rec":
            donner = getattr(self, "_atelier_recompense", None)    # même plafond quotidien que l'Espace Défis
            if donner:
                donner({"rp": e.get("rp", 0), "xp": e.get("xp", 0)})
