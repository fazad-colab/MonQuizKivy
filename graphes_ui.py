# -*- coding: utf-8 -*-
"""
graphes_ui.py — Traceur de graphes : ouverture de la page et sauvegarde de la session (graphes.json).
La page (graphes_page.py) fait tout le calcul et le dessin ; Python mémorise seulement les courbes, la vue et les curseurs.
"""
import json
import os

TAILLE_MAX = 60000          # une session de graphes est toujours petite : au-delà, on refuse d'écrire


class FonctionsGraphes:

    def _gra_chemin(self):
        return os.path.join(self.user_data_dir, "graphes.json")

    def _gra_lire(self):
        try:
            with open(self._gra_chemin(), "r", encoding="utf-8") as f:
                d = json.load(f)
            return d if isinstance(d, dict) else {}
        except Exception:
            return {}

    def page_graphes(self):
        """Ouvre le traceur. Renvoie False si la surcouche n'est pas prête (l'appelant garde son menu)."""
        if not self.pages_pretes():
            return False
        ov = self.locky_overlay
        ov.regler_mode("gra")
        ov.js("GRA.charger(%s)" % json.dumps(self._gra_lire()))
        self._page_ouverte = True                    # la flèche ‹ ramène à la page d'origine
        return True

    def graphes_evenement(self, e):
        if e.get("k") != "save":
            return
        try:
            brut = e.get("d") or "{}"
            if len(brut) > TAILLE_MAX or not isinstance(json.loads(brut), dict):
                return
            tmp = self._gra_chemin() + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(brut)
            os.replace(tmp, self._gra_chemin())      # écriture atomique
        except Exception:
            pass
