# -*- coding: utf-8 -*-
"""
reglages_ui.py — « Paramètres généraux » : interrupteurs pour activer / désactiver les fonctions de l'appli.

 * Les réglages sont mémorisés dans reglages.json (user_data_dir, écriture atomique), indépendamment de mathquiz.json :
   un fichier absent, abîmé ou plus ancien ne casse rien, chaque réglage retombe sur sa valeur par défaut.
 * Tout est ACTIVÉ par défaut (sauf les notifications, qui demandent une autorisation Android).
 * La page « Paramètres › Paramètres généraux » (param_page.py) lit reglages_payload() et envoie {a:'reglage', k, v}.
 * Utilisation ailleurs dans l'appli :  if self.reglage("carte_scanner"): ...
"""
import json
import os
import time

try:
    from kivy.metrics import dp
except Exception:                       # tests hors Kivy
    dp = lambda v: v

# (clé, groupe, icône, titre, description, défaut)
REGLAGES = [
    ("primaire_permanent", "Accueil", "🌟", "Maths du primaire en permanence",
     "Garde les bannières défilantes et les missions du primaire sur l'accueil, même si ton niveau est plus élevé. "
     "Désactivé : elles n'apparaissent que si ton profil est de niveau primaire.", True),
    ("carte_suivi", "Accueil", "🎯", "Défis & suivi", "Carte « Mon suivi » (défis, série de jours).", True),
    ("carte_scanner", "Accueil", "📷", "Scanner-correcteur d'énoncés", "Photographier (ou écrire) un exercice entier : lu sans Internet, puis corrigé question par question. Inclut l'étude de fonctions.", True),
    ("carte_graphes", "Accueil", "📈", "Graphes", "Traceur de courbes, racines, extremums.", True),
    ("carte_atelier", "Accueil", "✍️", "Atelier de calcul", "Tes calculs ligne par ligne avec clavier mathématique.", True),
    ("carte_labo3d", "Accueil", "🧊", "Laboratoire 3D", "Fonctions, dérivées, intégrales en 3D animée.", True),
    ("carte_calculatrice", "Accueil", "🧮", "Calculatrice",
     "Carte de l'accueil, menu de Locky et raccourci. En CP : bâtonnets ; du CE1 au CM2 : opérations posées. Désactivée : plus aucun accès.", True),
    ("carte_avis", "Accueil", "💬", "Avis au développeur", "Carte pour écrire au développeur.", True),
    ("locky_messages", "Locky", "🦊", "Messages de Locky", "Les bulles de conseils et d'encouragements de la mascotte.", True),
    ("raccourci_calc", "Confort & batterie", "🔥", "Raccourci calculatrice (icône colorée)",
     "Petite icône qui brille sur le bord gauche de l'écran. Un toucher ouvre la calculatrice ; en primaire, une fenêtre flottante (bâtonnets en CP, opérations posées du CE1 au CM2) s'ouvre PAR-DESSUS ton défi, sans le quitter.", True),
    ("bouton_id", "Confort & batterie", "🆔", "Bouton « ID copier » en haut", "Raccourci pour copier ton identifiant.", True),
    ("musique_contexte", "Audio", "🎼", "Musique selon l'écran", "Une musique différente pour les casse-tête, l'atelier, les défis, la classe en ligne, les questions de collège, lycée ou université… Désactivé : la musique de fond habituelle reste en place.", True),
    ("fanfares", "Audio", "🎺", "Fanfares et sons de récompense", "Fanfare de promotion de rang (de plus en plus grandiose), son de récompense et de montée de niveau.", True),
    ("animations_rang", "Audio", "🎆", "Animations de promotion de rang", "Scène plein écran différente pour chaque palier (feu, pièces, foudre, aurore, feux d'artifice…). Désactivé : simple bandeau.", True),
    ("bugs_auto", "Confidentialité", "🐞", "Signaler automatiquement les bugs", "Quand l'application plante, un rapport technique (modèle du téléphone, version d'Android, mémoire, écran affiché) est envoyé au développeur pour réparer le problème. Aucune donnée personnelle, aucun texte saisi.", True),
    ("alerte_reseau", "Réseau", "📶", "Alerte « Pas de connexion Internet »",
     "Bandeau rouge quand le téléphone est hors ligne. Les fonctions en ligne restent désactivées sans Internet.", True),
    ("rappels", "Notifications", "🔔", "Rappels quotidiens",
     "Notification du soir si ta mission du jour n'est pas faite (Android uniquement, autorisation demandée).", False),
]
DEFAUTS = {k: d for k, _, _, _, _, d in REGLAGES}
CLES_FICHIER = {k for k, *_ in REGLAGES if k not in ("locky_messages", "rappels")}   # ces deux-là ont déjà leur propre stockage


def _ecrire(chemin, texte):
    tmp = chemin + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(texte)
    os.replace(tmp, chemin)


class FonctionsReglages:

    # ------------------------------------------------------------------ stockage
    def _reg_chemin(self):
        return os.path.join(self.user_data_dir, "reglages.json")

    def _reg_charger(self):
        d = {}
        try:
            with open(self._reg_chemin(), "r", encoding="utf-8") as f:
                brut = json.load(f)
            if isinstance(brut, dict):
                d = {k: v for k, v in brut.items() if k in CLES_FICHIER and isinstance(v, bool)}
        except Exception:
            pass
        self._reg = d
        return d

    def _reg_sauver(self):
        try:
            _ecrire(self._reg_chemin(), json.dumps(getattr(self, "_reg", {}), ensure_ascii=False))
        except Exception:
            pass

    # ------------------------------------------------------------------ lecture
    def reglage(self, cle):
        """True / False. Valeur par défaut si le réglage n'a jamais été touché."""
        if cle == "locky_messages":
            return bool((getattr(self, "locky_cfg", None) or {}).get("messages", True))
        if cle == "rappels":
            return self._reg_rappels()[0]
        d = getattr(self, "_reg", None)
        if d is None:
            d = self._reg_charger()
        return bool(d.get(cle, DEFAUTS.get(cle, True)))

    def _reg_rappels(self):
        """(actif, disponible) — mis en cache 5 s : locky_donnees() est appelée chaque seconde."""
        c = getattr(self, "_reg_rap_cache", None)
        if c and time.time() - c[0] < 5:
            return c[1], c[2]
        actif, dispo = False, False
        try:
            actif = bool(self._rap_lire().get("actif"))
            dispo = self._rap_java() is not None
        except Exception:
            pass
        self._reg_rap_cache = (time.time(), actif, dispo)
        return actif, dispo

    def primaire_visible(self):
        """Bannières et missions du primaire visibles sur l'accueil ?"""
        return bool(self.est_primaire() or self.reglage("primaire_permanent"))

    # ------------------------------------------------------------------ données pour la page
    def reglages_payload(self):
        groupes, index = [], {}
        _, dispo = self._reg_rappels()
        for cle, groupe, ic, titre, desc, _ in REGLAGES:
            if cle == "rappels" and not dispo:
                continue
            if groupe not in index:
                index[groupe] = {"g": groupe, "items": []}
                groupes.append(index[groupe])
            index[groupe]["items"].append({"k": cle, "i": ic, "t": titre, "d": desc, "on": self.reglage(cle)})
        return groupes

    # ------------------------------------------------------------------ changement d'un réglage
    def reglage_evenement(self, e):
        cle, v = e.get("k"), e.get("v")
        ov = getattr(self, "locky_overlay", None)
        if cle == "__defaut__":
            self._reg = {}
            self._reg_sauver()
            self.locky_cfg["messages"] = True
            self.sauvegarder_donnees_locales()
            self.reglages_appliquer()
            self.toast("Paramètres généraux remis par défaut")
        elif cle in DEFAUTS:
            self.regler(cle, bool(v))
        if ov is not None:
            ov.pousser(self.locky_donnees())

    def regler(self, cle, valeur):
        valeur = bool(valeur)
        if cle == "locky_messages":
            self.locky_cfg["messages"] = valeur
            if not valeur:
                self.locky_dire("")
            self.sauvegarder_donnees_locales()
        elif cle == "rappels":
            cfg = self._rap_lire()
            self.rappels_evenement({"k": "set", "actif": valeur, "h": cfg.get("h", 18)})
            self._reg_rap_cache = None
        else:
            if getattr(self, "_reg", None) is None:
                self._reg_charger()
            self._reg[cle] = valeur
            self._reg_sauver()
        self.reglages_appliquer()

    # ------------------------------------------------------------------ effets immédiats (sans redémarrer)
    def reglages_appliquer(self):
        b = getattr(self, "btn_copy_id", None)
        if b is not None:
            on = self.reglage("bouton_id")
            b.opacity = 1 if on else 0
            b.disabled = not on
            b.width = dp(52) if on else 0
        if hasattr(self, "banner_reseau") and hasattr(self, "_montrer_banner"):
            try:
                self._montrer_banner(getattr(self, "en_ligne", None) is False)
            except Exception:
                pass
