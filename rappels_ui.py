# -*- coding: utf-8 -*-
"""
rappels_ui.py — notifications même quand l'application est fermée (Android).

Côté Android (dossier java/org/fazad/rappels/, WorkManager), SIX types de notifications, chacun dans son canal Android :
  quotidien  rappel du défi du jour à l'heure choisie, répété N fois (1 à 5, une heure d'écart) tant que la mission n'est pas faite
             -> SEUL type dont l'élève règle l'heure et le nombre de répétitions
  opp        « plus que 2 flashs pour le trophée… » : un trophée ou une récompense est à portée de main, au bon moment
             (l'heure où l'élève joue d'habitude, calculée à partir de son historique)
  retour     rappel de se connecter après 1, 2, 3, 5, 7… jours sans connexion
  duel       un joueur te défie           message   nouveau message dans la boîte           vote   quelqu'un a mis un 👍
Plus, comme avant : rappel d'échéance d'un grand défi et solution partagée vérifiée / retenue / refusée.
Jamais avant 8 h ni après 21 h 30 ; regroupement et plafonds dans Politique.java ; chaque type se coupe depuis l'écran « Rappels ».
Tout est désactivé par défaut : l'élève active, puis choisit ses types.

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
HEURES = tuple(range(8, 22))             # de 8 h à 21 h (jamais la nuit)
MINUTES = (0, 15, 30, 45)
REPETITIONS = (1, 2, 3, 4, 5)
PERMISSION = "android.permission.POST_NOTIFICATIONS"
TYPES = ("quotidien", "opp", "retour", "duel", "message", "vote")
DEFAUT = {"actif": False, "h": 18, "m": 0, "rep": 2, "types": {t: True for t in TYPES}, "planifies": []}
SEP = "\u001f"                              # sépare les textes des répétitions (lu par Java)


class FonctionsRappels:

    # ------------------------------------------------------------------ réglage mémorisé
    def _rap_chemin(self):
        return os.path.join(self.user_data_dir, "rappels.json")

    def _rap_lire(self):
        try:
            with open(self._rap_chemin(), "r", encoding="utf-8") as f:
                d = json.load(f)
            cfg = json.loads(json.dumps(DEFAUT))
            if isinstance(d, dict):
                cfg.update({k: d[k] for k in DEFAUT if k in d and k != "types"})
                if isinstance(d.get("types"), dict):
                    cfg["types"].update({t: bool(d["types"][t]) for t in TYPES if t in d["types"]})
            if cfg["h"] not in HEURES:
                cfg["h"] = 18
            if cfg["m"] not in MINUTES:
                cfg["m"] = 0
            if cfg["rep"] not in REPETITIONS:
                cfg["rep"] = 2
            return cfg
        except Exception:
            return json.loads(json.dumps(DEFAUT))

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
        return {"actif": bool(cfg["actif"]), "h": cfg["h"], "m": cfg["m"], "rep": cfg["rep"], "types": cfg["types"], "dispo": self._rap_java() is not None}

    def _rap_pousser(self):
        ov = getattr(self, "locky_overlay", None)
        if ov is not None and getattr(ov, "mode", "") in ("atl", "prm"):
            try:
                ov.js("RAP.etat(%s)" % json.dumps(self.rappels_pour_page()))
            except Exception:
                pass

    # ------------------------------------------------------------------ textes (adaptés à l'élève ; un par répétition)
    def _rap_textes(self):
        """(titre, textes avec série, textes sans série) : un texte par répétition, séparés par SEP. Le dernier sert pour les suivantes."""
        if getattr(self, "est_primaire", lambda: False)():
            serie = ["Ta série de {n} jour{s} est en jeu ! Une petite mission et c'est gardé 🔥",
                     "Coucou ! Ta mission du jour t'attend encore : ta série de {n} jour{s} compte sur toi 🌟",
                     "Dernière chance : ta série de {n} jour{s} n'attend que toi ⏳"]
            neuf = ["Ta mission du jour t'attend : 5 questions pour trouver le nombre caché 🌟",
                    "Un petit tour avant ce soir ? La mission du jour ne prend que quelques minutes 💫",
                    "Dernier rappel : ta mission du jour est encore là ⭐"]
        else:
            serie = ["Ta série de {n} jour{s} est en jeu ! Un défi flash de 5 minutes et c'est gardé 🔥",
                     "Toujours là ? Il te reste du temps pour garder ta série de {n} jour{s} 🔥 Un flash, 5 minutes !",
                     "Dernière chance ce soir : ta série de {n} jour{s} compte sur toi ⏳",
                     "Ta série de {n} jour{s} t'attend encore. Un petit flash et tu la sauves 💪"]
            neuf = ["Ton défi flash du jour t'attend : 5 à 10 minutes pour progresser ⏱️",
                    "Un petit flash avant la fin de la journée ? Ça ne prend que 5 minutes 🌟",
                    "Dernier rappel : ton défi du jour est encore là ⏱️"]
        return "L'Arène des Maths", SEP.join(serie), SEP.join(neuf)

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
        self._rap_opportunite(R, ctx)

    def _rap_opportunite(self, R, ctx):
        """« Plus que 2 flashs pour le trophée… » : proposé à l'heure où l'élève joue d'habitude (hors de l'heure du rappel quotidien)."""
        try:
            cfg = self._rap_lire()
            r = self.atelier_resume() if hasattr(self, "atelier_resume") else {}
            opp = r.get("opp") if isinstance(r, dict) else None
            if not (cfg["actif"] and cfg["types"].get("opp") and isinstance(opp, dict) and opp.get("t")):
                R.opportuniteArreter(ctx)
                return
            heure = int(r.get("hh", 17) or 17)
            heure = min(21, max(8, heure))
            if cfg["types"].get("quotidien") and abs(heure - int(cfg["h"])) < 1:       # on ne double pas le rappel quotidien : on décale d'une heure ou deux
                heure = heure + 2 if heure + 2 <= 21 else max(8, heure - 2)
            R.opportunite(ctx, "L'Arène des Maths", str(opp["t"])[:200], int(heure), bool(opp.get("solo")), str(opp.get("id", ""))[:60])
        except Exception:
            pass

    # ------------------------------------------------------------------ repères envoyés à Java
    def rappels_ouverte(self):
        """L'application vient d'être ouverte (repère « reconnexion » + ne pas relancer quelqu'un qui est déjà là)."""
        j = self._rap_java()
        if j:
            try:
                j[0].ouverte(j[1])
            except Exception:
                pass

    def rappels_connecte(self):
        """Contact réussi avec le serveur (au plus une écriture toutes les 10 minutes)."""
        if time.time() - getattr(self, "_rap_dernier_contact", 0) < 600:
            return
        j = self._rap_java()
        if j:
            try:
                j[0].connecte(j[1])
                self._rap_dernier_contact = time.time()
            except Exception:
                pass

    def rappels_curseurs(self, msg=None):
        """L'application a déjà montré les messages jusqu'à `msg` : la veille ne les annoncera pas une seconde fois."""
        j = self._rap_java()
        if j and msg is not None:
            try:
                j[0].curseurs(j[1], int(msg), -1.0)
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
            R.ouverte(ctx)
            if not cfg["actif"]:
                R.toutArreter(ctx)
                self._rap_echeances(R, ctx, cfg, vide=True)
                return
            t = cfg["types"]
            if t.get("quotidien"):
                titre, textes_serie, textes_neuf = self._rap_textes()
                R.quotidien(ctx, int(cfg["h"]), int(cfg["m"]), int(cfg["rep"]), titre, textes_serie, textes_neuf)
            else:
                R.quotidienArreter(ctx)
            R.types(ctx, bool(t.get("opp")), bool(t.get("retour")), bool(t.get("duel")), bool(t.get("message")), bool(t.get("vote")))
            self.rappels_maj_etat()
            self._rap_echeances(R, ctx, cfg)
            # veille : règles locales (reconnexion, trophée) même sans compte ; avec un compte, aussi défis reçus / messages / 👍
            R.veille(ctx, getattr(self, "url_serveur", "") or "", getattr(self, "jeton_compte", "") or "")
            try:
                R.curseurs(ctx, int(getattr(self, "boite", {}).get("dernier_id", 0) or 0), -1.0)      # ce qui est déjà lu dans l'app n'est pas ré-annoncé
            except Exception:
                pass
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
        """Réglage depuis la page ou depuis Réglages. Les champs absents gardent leur valeur (la page Réglages n'envoie que actif/h)."""
        if e.get("k") != "set":
            return
        cfg = self._rap_lire()
        if "actif" in e:
            cfg["actif"] = bool(e.get("actif"))
        for cle, valides, defaut in (("h", HEURES, 18), ("m", MINUTES, 0), ("rep", REPETITIONS, 2)):
            if cle in e:
                try:
                    v = int(e.get(cle))
                except (TypeError, ValueError):
                    v = cfg[cle]
                cfg[cle] = v if v in valides else defaut
        if cfg["h"] == 21 and cfg["m"] > 30:                 # jamais de notification après 21 h 30
            cfg["m"] = 30
        if isinstance(e.get("types"), dict):
            for t in TYPES:
                if t in e["types"]:
                    cfg["types"][t] = bool(e["types"][t])
        self._rap_ecrire(cfg)
        if cfg["actif"]:
            self._rap_demander_permission(lambda: (self.rappels_appliquer(), self._rap_pousser()))
        else:
            self.rappels_appliquer()
        self._rap_pousser()
