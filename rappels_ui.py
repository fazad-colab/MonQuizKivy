# -*- coding: utf-8 -*-
"""
rappels_ui.py — notifications même quand l'application est fermée (Android).

Côté Android (dossier java/org/fazad/rappels/, WorkManager) :
  * rappel du soir (17 h à 20 h au choix), affiché SEULEMENT si la mission du jour n'est pas faite, avec la série en jeu ;
  * rappel 2 jours avant l'échéance conseillée d'un grand défi ou d'un problème de la semaine ;
  * surveillance (toutes les 6 h, avec Internet) des solutions partagées : vérifiée, retenue ou refusée.
Jamais de notification avant 8 h ni après 21 h 30. Tout est désactivé par défaut : l'élève choisit (écran « Rappels »).

Ce module ne fait que parler à Java (pyjnius) et mémoriser le choix dans rappels.json. Sur ordinateur ou avec une ancienne
version de l'application (sans le code Java), il ne fait rien et ne plante jamais.
"""
import json
import os
import re
import time

try:
    from kivy.utils import platform
except Exception:                       # tests hors Kivy
    platform = "linux"

CLASSE_JAVA = "org.fazad.rappels.Rappels"
HEURES = (17, 18, 19, 20)
PERMISSION = "android.permission.POST_NOTIFICATIONS"
DEFAUT = {"actif": False, "h": 18, "m": 0, "planifies": []}


class FonctionsRappels:

    # ------------------------------------------------------------------ réglage mémorisé
    def _rap_chemin(self):
        return os.path.join(self.user_data_dir, "rappels.json")

    def _rap_lire(self):
        try:
            with open(self._rap_chemin(), "r", encoding="utf-8") as f:
                d = json.load(f)
            cfg = dict(DEFAUT)
            if isinstance(d, dict):
                cfg.update({k: d[k] for k in DEFAUT if k in d})
            if cfg["h"] not in HEURES:
                cfg["h"] = 18
            return cfg
        except Exception:
            return dict(DEFAUT)

    def _rap_ecrire(self, cfg):
        try:
            tmp = self._rap_chemin() + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(cfg, f, ensure_ascii=False)
            os.replace(tmp, self._rap_chemin())
        except Exception:
            pass

    # ------------------------------------------------------------------ pont vers Java
    def _rap_java(self):
        """(classe Java, activité Android) ou None (ordinateur, ou APK sans le code Java)."""
        if platform != "android":
            return None
        try:
            from jnius import autoclass
            return autoclass(CLASSE_JAVA), autoclass("org.kivy.android.PythonActivity").mActivity
        except Exception:
            return None

    def rappels_pour_page(self):
        cfg = self._rap_lire()
        return {"actif": bool(cfg["actif"]), "h": cfg["h"], "dispo": self._rap_java() is not None}

    def _rap_pousser(self):
        ov = getattr(self, "locky_overlay", None)
        if ov is not None and getattr(ov, "mode", "") in ("atl", "prm"):
            try:
                ov.js("RAP.etat(%s)" % json.dumps(self.rappels_pour_page()))
            except Exception:
                pass

    # ------------------------------------------------------------------ textes (adaptés à l'élève)
    def _rap_textes(self):
        if getattr(self, "est_primaire", lambda: False)():
            return ("L'Arène des Maths",
                    "Ta série de {n} jour{s} est en jeu ! Une petite mission et c'est gardé 🔥",
                    "Ta mission du jour t'attend : 5 questions pour trouver le nombre caché 🌟")
        return ("L'Arène des Maths",
                "Ta série de {n} jour{s} est en jeu ! Un défi flash de 5 minutes et c'est gardé 🔥",
                "Ton défi flash du jour t'attend : 5 à 10 minutes pour progresser ⏱️")

    # ------------------------------------------------------------------ état du jour (série, mission faite)
    def rappels_maj_etat(self):
        """Dit à Java si la mission du jour est faite et quelle série est en jeu (appelé à chaque sauvegarde de défi)."""
        j = self._rap_java()
        if not j:
            return
        R, ctx = j
        auj = time.strftime("%Y-%m-%d")
        hier = time.strftime("%Y-%m-%d", time.localtime(time.time() - 86400))
        fait, serie = False, 0
        sources = []
        lire_a = getattr(self, "_atl_lire", None)
        lire_p = getattr(self, "_prm_lire", None)
        if lire_a:
            sources.append(lire_a("suivi_resume.json", {}))
        if lire_p:
            sources.append(lire_p("primaire_resume.json"))
        for r in sources:
            if not isinstance(r, dict):
                continue
            if r.get("maj") == auj and r.get("fait"):
                fait = True
            if r.get("maj") in (auj, hier):                  # une série plus ancienne est déjà perdue
                try:
                    serie = max(serie, int(r.get("serie", 0) or 0))
                except (TypeError, ValueError):
                    pass
        try:
            R.etat(ctx, auj if fait else "", serie)
        except Exception:
            pass

    # ------------------------------------------------------------------ application complète des réglages
    def rappels_appliquer(self):
        j = self._rap_java()
        if not j:
            return
        R, ctx = j
        cfg = self._rap_lire()
        try:
            if not cfg["actif"]:
                R.toutArreter(ctx)
                self._rap_echeances(R, ctx, cfg, vide=True)
                return
            titre, texte_serie, texte_neuf = self._rap_textes()
            R.quotidien(ctx, int(cfg["h"]), int(cfg["m"]), titre, texte_serie, texte_neuf)
            self.rappels_maj_etat()
            self._rap_echeances(R, ctx, cfg)
            jeton = getattr(self, "jeton_compte", "")
            url = getattr(self, "url_serveur", "")
            if jeton and url:
                R.verif(ctx, url, jeton)
            else:
                R.verifArreter(ctx)
        except Exception:
            pass

    def _rap_echeances(self, R, ctx, cfg, vide=False):
        """Un rappel 2 jours avant l'échéance conseillée de chaque défi en cours (18 h) ; annule ceux qui n'ont plus lieu d'être."""
        nouveaux = []
        if not vide:
            lire = getattr(self, "_atl_lire", None)
            defis = (lire("atelier.json", {}) if lire else {}).get("defis", [])
            for d in defis if isinstance(defis, list) else []:
                try:
                    if d.get("type") == "flash" or d.get("statut") != "en_cours" or not d.get("echeance"):
                        continue
                    quand = time.mktime(time.strptime(d["echeance"] + " 18:00", "%Y-%m-%d %H:%M")) - 2 * 86400
                    if quand < time.time() + 600:
                        continue
                    nom = "ech_" + re.sub(r"[^A-Za-z0-9]", "", str(d.get("id")))[:20]
                    etapes = d.get("etapes") or []
                    faites = sum(1 for e in etapes if e.get("ok"))
                    R.unique(ctx, nom, int(quand * 1000), "L'Arène des Maths",
                             "« %s » : il reste 2 jours conseillés. Tu en es à l'étape %d/%d." % (str(d.get("t", "Défi"))[:60], faites, len(etapes)))
                    nouveaux.append(nom)
                except Exception:
                    continue
        for nom in set(cfg.get("planifies", [])) - set(nouveaux):
            try:
                R.annuler(ctx, nom)
            except Exception:
                pass
        cfg["planifies"] = nouveaux
        self._rap_ecrire(cfg)

    # ------------------------------------------------------------------ permission Android 13+
    def _rap_demander_permission(self, suite):
        try:
            from android.permissions import request_permissions, check_permission
            if check_permission(PERMISSION):
                suite()
            else:
                request_permissions([PERMISSION], lambda permissions, grants: suite())
        except Exception:
            suite()

    # ------------------------------------------------------------------ événements venant de la page
    def rappels_evenement(self, e):
        if e.get("k") != "set":
            return
        cfg = self._rap_lire()
        try:
            h = int(e.get("h", cfg["h"]))
        except (TypeError, ValueError):
            h = cfg["h"]
        cfg["h"] = h if h in HEURES else 18
        cfg["actif"] = bool(e.get("actif"))
        self._rap_ecrire(cfg)
        if cfg["actif"]:
            self._rap_demander_permission(lambda: (self.rappels_appliquer(), self._rap_pousser()))
        else:
            self.rappels_appliquer()
        self._rap_pousser()
