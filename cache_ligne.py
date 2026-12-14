# -*- coding: utf-8 -*-
"""
cache_ligne.py — tout ce qui est reçu EN LIGNE reste consultable HORS LIGNE (mixin pour FixedDynamicQuizApp)

  * Messages de la boîte (annonces, mises à jour, réponses du développeur) : déjà gardés dans mathquiz.json ; on ajoute ici
    le bandeau « hors ligne » et la mise à jour automatique dès le retour du réseau.
  * Mur des solutions, classement : copie locale dans cache_en_ligne.json (une entrée par page).
  * Dès que la connexion revient (ou que le joueur appuie sur Actualiser), tout est remis à jour.
  * À la déconnexion du compte, le cache est effacé (il appartient au compte).

    self.cache_set("mur:lycee", donnees)         # après une réponse du serveur
    donnees, date = self.cache_get("mur:lycee")  # hors ligne
    self.bandeau_hors_ligne("mur:lycee")         # "📴 Hors ligne · données du 14/12 à 09:30 …" ou "" si en ligne
"""
import json
import os
import time


class FonctionsCacheLigne:

    def cache_init(self):
        self._cache = {}
        self._cache_chemin = None

    def _cache_fichier(self):
        if self._cache_chemin is None:
            try:
                self._cache_chemin = os.path.join(self.user_data_dir, "cache_en_ligne.json")
                if os.path.exists(self._cache_chemin):
                    with open(self._cache_chemin, "r", encoding="utf-8") as f:
                        brut = json.load(f)
                    if isinstance(brut, dict):
                        self._cache = brut
            except Exception:
                self._cache = {}
        return self._cache_chemin

    def cache_set(self, cle, donnees):
        self._cache_fichier()
        self._cache[str(cle)] = {"t": time.time(), "d": donnees}
        try:
            with open(self._cache_chemin, "w", encoding="utf-8") as f:
                json.dump(self._cache, f, ensure_ascii=False)
        except Exception:
            pass

    def cache_get(self, cle):
        """(données, horodatage) ou (None, 0.0)."""
        self._cache_fichier()
        e = self._cache.get(str(cle))
        return (e.get("d"), float(e.get("t", 0))) if isinstance(e, dict) else (None, 0.0)

    def cache_effacer(self):
        self._cache = {}
        try:
            ch = self._cache_fichier()
            if ch and os.path.exists(ch):
                os.remove(ch)
        except Exception:
            pass

    @staticmethod
    def _date_courte(t):
        return time.strftime("%d/%m à %H:%M", time.localtime(t)) if t else ""

    def bandeau_hors_ligne(self, cle=None, t=None):
        """Texte à afficher en haut d'une page quand l'appareil est hors ligne ; chaîne vide en ligne."""
        if getattr(self, "en_ligne", True) is not False and not getattr(self, "serveur_panne", False):
            return ""
        if t is None and cle:
            t = self.cache_get(cle)[1]
        d = self._date_courte(t)
        return "📴 Hors ligne : tu consultes ce qui a été enregistré%s. Tout se met à jour dès que tu te reconnectes." % ((" le " + d) if d else "")

    # ------------------------------------------------------------------ requête avec copie locale
    def api_cache(self, chemin, cle, ok, err=None, timeout=8):
        """GET du serveur : réponse enregistrée dans le cache ; en cas d'échec, la dernière copie est utilisée.
        ok(reponse, hors_ligne:bool, horodatage) ; err(message) seulement s'il n'y a ni réseau ni copie."""
        def succes(res):
            self.cache_set(cle, res)
            ok(res, False, time.time())

        def echec(msg):
            d, t = self.cache_get(cle)
            if d is not None:
                ok(d, True, t)
            elif err:
                err(msg)
        self.api(chemin, ok=succes, err=echec, timeout=timeout)

    # ------------------------------------------------------------------ retour du réseau : tout est remis à jour
    def cache_rafraichir_tout(self):
        if not getattr(self, "jeton_compte", ""):
            return
        for f, kw in ((self.boite_sync, {"force": True}), (self.rangs_charger_classement, {"force": True})):
            try:
                f(**kw)
            except Exception:
                pass
        if getattr(self, "profil_a_envoyer", False):
            try:
                self.synchroniser_identite()
            except Exception:
                pass
