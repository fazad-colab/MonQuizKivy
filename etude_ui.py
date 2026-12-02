# -*- coding: utf-8 -*-
"""
etude_ui.py — Étude de fonctions : ouverture de la page, historique des énoncés (etude.json) et liens avec le traceur de graphes.
Tout le calcul, la rédaction et l'animation sont dans etude_page.py (hors ligne) ; Python ne fait que mémoriser et ouvrir les pages.
"""
import json
import os

MAX_HIST = 10
MAX_TEXTE = 500


class FonctionsEtude:

    def _etu_chemin(self):
        return os.path.join(self.user_data_dir, "etude.json")

    def _etu_lire(self):
        try:
            with open(self._etu_chemin(), "r", encoding="utf-8") as f:
                d = json.load(f)
            h = d.get("hist") if isinstance(d, dict) else None
            return [t for t in h if isinstance(t, str)][:MAX_HIST] if isinstance(h, list) else []
        except Exception:
            return []

    def page_etude(self, texte=None):
        """Ouvre l'Étude de fonctions. `texte` (facultatif) : énoncé analysé tout de suite (ex. depuis le traceur)."""
        if not self.pages_pretes():
            return False
        ov = self.locky_overlay
        ov.regler_mode("etu")
        init = {"texte": str(texte)[:MAX_TEXTE]} if texte else None
        ov.js("ETP.charger(%s,%s)" % (json.dumps({"hist": self._etu_lire()}), json.dumps(init)))
        self._page_ouverte = True                    # la flèche ‹ ramène à la page d'origine
        return True

    def etude_evenement(self, e):
        k = e.get("k")
        if k == "save":
            try:
                brut = json.loads(e.get("d") or "{}")
                h = [t[:MAX_TEXTE] for t in brut.get("hist", []) if isinstance(t, str)][:MAX_HIST]
                tmp = self._etu_chemin() + ".tmp"
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump({"hist": h}, f, ensure_ascii=False)
                os.replace(tmp, self._etu_chemin())          # écriture atomique
            except Exception:
                pass
        elif k == "scanner":                                 # bouton 📷 de l'Étude de fonctions
            self.page_scanner()
        elif k == "etudier":                                 # depuis le traceur : « 📐 Étude » sur la courbe choisie
            expr = str(e.get("expr") or "")[:300].strip()
            if expr:
                self.page_etude("Étudier la fonction f(x) = " + expr)
        elif k == "graphe":                                  # depuis l'étude : « Tracer la courbe »
            expr = str(e.get("expr") or "")[:300].strip()
            if expr and self.page_graphes():
                self.locky_overlay.js("GRA.ajouterTexte(%s)" % json.dumps(expr))
