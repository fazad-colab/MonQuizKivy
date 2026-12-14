# -*- coding: utf-8 -*-
"""
atelier_ui.py — Espace Défis & Atelier : ouverture de la page, sauvegarde du suivi, récompenses (RP/XP) et carte d'accueil.

Fichiers (dans user_data_dir, écriture atomique) :
  atelier.json         état complet envoyé par la page : carnets, défis (étapes, indices, journal, brouillons), série, trophées
  suivi_resume.json    petit résumé lu par l'accueil (défi en cours, série) + plafond de récompenses du jour
La page (atelier_page.py) calcule tout ; Python ne fait que stocker, plafonner les récompenses et afficher le résumé.
"""
import json
import os
import time

try:
    from kivy.clock import Clock
except Exception:          # tests hors Kivy
    Clock = None

CAP_RP_JOUR = 80          # récompenses maximales par jour (empêche de « farmer »)
CAP_PAR_EVENEMENT = 60


def _ecrire(chemin, texte):
    tmp = chemin + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(texte)
    os.replace(tmp, chemin)                   # jamais de fichier à moitié écrit


class FonctionsAtelier:

    def _atl_chemin(self, nom):
        return os.path.join(self.user_data_dir, nom)

    def _atl_lire(self, nom, defaut):
        try:
            with open(self._atl_chemin(nom), "r", encoding="utf-8") as f:
                d = json.load(f)
            return d if isinstance(d, dict) else defaut
        except Exception:
            return defaut

    def atelier_lire(self):
        return self._atl_lire("atelier.json", {})

    def atelier_resume(self):
        return self._atl_lire("suivi_resume.json", {})

    # ------------------------------------------------------------------ pages
    def page_defis(self, cible=None):
        """Ouvre l'Espace Défis (journal de bord). Renvoie False si la surcouche n'est pas prête : l'ancien menu reste."""
        if not self.pages_pretes():
            return False
        ov = self.locky_overlay
        ov.regler_mode("atl")
        ov.js("RAP.etat(%s);ATL.charger(%s,%s,%s)" % (json.dumps(self.rappels_pour_page()), json.dumps(self.atelier_lire()), json.dumps(cible), json.dumps(self._atl_reseau())))
        self._page_ouverte = True                    # la page d'origine reste « en cours » : la flèche ‹ y ramène
        Clock.schedule_once(lambda dt: self.atelier_sync(), 0.8)      # file d'envoi + statuts des solutions partagées
        return True

    def _atl_reseau(self):
        """État du compte pour la page : le partage exige un compte connecté ; « co » = en ligne maintenant."""
        return {"compte": bool(getattr(self, "jeton_compte", "")), "co": getattr(self, "en_ligne", None) is True}

    def _atl_js(self, code):
        """Exécute du JavaScript seulement si l'Espace Défis est à l'écran (sinon tout est resynchronisé à la prochaine ouverture)."""
        ov = getattr(self, "locky_overlay", None)
        if ov is not None and getattr(ov, "mode", "") == "atl":
            try:
                ov.js(code)
            except Exception:
                pass

    def page_atelier(self):
        return self.page_defis("atelier")

    # ------------------------------------------------------------------ carte d'accueil (le « vrai suivi »)
    def atelier_item_accueil(self):
        r = self.atelier_resume()
        auj = time.strftime("%Y-%m-%d")
        serie = int(r.get("serie", 0) or 0) if r.get("maj") in (auj, None, "") or r.get("serie") else 0
        flash_fait = bool(r.get("flash")) and r.get("maj") == auj
        tag = ("🔥 %d j" % serie) if serie > 0 else "NOUVEAU"
        if r.get("titre"):
            total = max(1, int(r.get("total", 1)))
            etape = int(r.get("etape", 0))
            d = "%s : étape %d/%d validée." % (r["titre"], etape, total)
            if r.get("prochaine"):
                d += " Prochaine : %s." % r["prochaine"]
            item = {"t": "Mon défi en cours", "d": d, "i": "🎯", "col": "#ff2bd6", "tag": tag,
                    "bar": round(100 * etape / total), "cb": lambda: self.page_defis()}
        else:
            d = ("Défi flash réussi aujourd'hui ✔ Reviens demain pour garder ta série."
                 if flash_fait else "Ton défi flash du jour t'attend : 5 à 10 minutes pour garder ta série.")
            item = {"t": "Défis & suivi", "d": d, "i": "🎯", "col": "#39ff88", "tag": tag, "etat": "new",
                    "cb": lambda: self.page_defis()}
        return item

    # ------------------------------------------------------------------ événements venant de la page
    def atelier_evenement(self, e):
        k = e.get("k")
        if k == "save":
            try:
                brut = e.get("d") or "{}"
                json.loads(brut)                                  # on n'écrit que du JSON valide
                _ecrire(self._atl_chemin("atelier.json"), brut)
                r = json.loads(e.get("r") or "{}")
                ancien = self.atelier_resume()
                if isinstance(r, dict):
                    r["cap"] = ancien.get("cap", {})
                    _ecrire(self._atl_chemin("suivi_resume.json"), json.dumps(r, ensure_ascii=False))
                    self.rappels_maj_etat()              # le rappel du soir saura si la mission du jour est faite
            except Exception:
                pass
        elif k == "rec":
            self._atelier_recompense(e)
        elif k == "soum":
            self._soum_recevoir(e)
        elif k == "reclamer":
            self._soum_reclamer(e)
        elif k == "mur":
            self._mur_charger(e)
        elif k == "vote":
            self._mur_voter(e)
        elif k == "sync":
            self.atelier_sync()

    def _atelier_recompense(self, e, plafonner=True):
        try:
            lim = CAP_PAR_EVENEMENT if plafonner else 200
            rp = max(0, min(lim, int(e.get("rp", 0))))
            xp = max(0, min(lim, int(e.get("xp", 0))))
        except (TypeError, ValueError):
            return
        r = self.atelier_resume()
        auj = time.strftime("%Y-%m-%d")
        cap = r.get("cap") or {}
        if cap.get("d") != auj:
            cap = {"d": auj, "rp": 0}
        if plafonner:
            rp = max(0, min(rp, CAP_RP_JOUR - int(cap.get("rp", 0))))
        cap["rp"] = int(cap.get("rp", 0)) + rp
        r["cap"] = cap
        try:
            _ecrire(self._atl_chemin("suivi_resume.json"), json.dumps(r, ensure_ascii=False))
        except Exception:
            pass
        if rp:
            self.points_de_rang += rp
        if xp:
            self.xp += xp
            requis = self.niveau_profil * 50
            while self.xp >= requis:
                self.xp -= requis
                self.niveau_profil += 1
                requis = self.niveau_profil * 50
        if rp or xp:
            self.sauvegarder_donnees_locales()

    # ------------------------------------------------------------------ partage des solutions (serveur)
    # File d'attente : une solution écrite hors ligne est gardée dans soum_file.json et envoyée au retour du réseau
    # (le serveur ignore les doublons grâce à l'identifiant `cid`).
    def _soum_file(self):
        d = self._atl_lire("soum_file.json", {})
        f = d.get("file")
        return f if isinstance(f, list) else []

    def _soum_file_ecrire(self, f):
        try:
            _ecrire(self._atl_chemin("soum_file.json"), json.dumps({"file": f}, ensure_ascii=False))
        except Exception:
            pass

    def _soum_recevoir(self, e):
        try:
            p = json.loads(e.get("d") or "{}")
            assert isinstance(p, dict) and p.get("cid") and p.get("src")
        except Exception:
            return
        cid = str(p["cid"])
        if not getattr(self, "jeton_compte", ""):
            self._atl_js("ATL.soumRes(%s,%s)" % (json.dumps(cid), json.dumps({"ok": False, "m": "Connecte-toi à ton compte (menu Compte) pour partager ta solution."})))
            return
        f = [x for x in self._soum_file() if x.get("cid") != cid]
        f.append({k: p.get(k) for k in ("cid", "src", "titre", "niveau", "texte", "etapes")})
        self._soum_file_ecrire(f[-20:])
        if getattr(self, "en_ligne", None) is True:
            self.atelier_sync()
        else:
            self._atl_js("ATL.soumRes(%s,%s)" % (json.dumps(cid), json.dumps({"ok": True, "attente": True})))

    def atelier_sync(self):
        """Envoie la file d'attente puis rafraîchit le statut des solutions déjà envoyées. Ne fait rien hors ligne / sans compte."""
        if not getattr(self, "jeton_compte", "") or getattr(self, "en_ligne", None) is False:
            return
        self._soum_envoyer_suivante()
        self.api("/api/defis/mes_soumissions", ok=self._soum_statuts, err=lambda m: None, timeout=8)

    def _soum_envoyer_suivante(self):
        f = self._soum_file()
        if not f:
            return
        p = f[0]
        cid = str(p.get("cid"))

        def retirer():
            self._soum_file_ecrire([x for x in self._soum_file() if x.get("cid") != cid])

        def reussi(res):
            retirer()
            self._atl_js("ATL.soumRes(%s,%s)" % (json.dumps(cid), json.dumps({"ok": True, "id": res.get("id"), "statut": res.get("statut", "soumis")})))
            self._soum_envoyer_suivante()

        def refuse(msg):                                  # le serveur a répondu non : on n'insiste pas, l'élève corrige
            retirer()
            self._atl_js("ATL.soumRes(%s,%s)" % (json.dumps(cid), json.dumps({"ok": False, "m": msg})))
            self._soum_envoyer_suivante()

        self.api("/api/defis/soumettre", p, ok=reussi, err=lambda m: None, err_serveur=refuse, timeout=12)   # panne réseau : on garde la file

    def _soum_statuts(self, res):
        liste = res.get("soumissions") if isinstance(res, dict) else None
        if isinstance(liste, list):
            self._atl_js("ATL.soumSync(%s)" % json.dumps(liste))

    def _soum_reclamer(self, e):
        try:
            sid = int(e.get("id"))
        except (TypeError, ValueError):
            return

        def ok_(res):
            rp = int(res.get("rp", 0) or 0)
            if rp > 0:
                self._atelier_recompense({"rp": rp, "xp": rp // 2}, plafonner=False)      # récompense validée par l'équipe : hors plafond du jour
            self._atl_js("ATL.reclamRes(%d,%d)" % (sid, rp))

        self.api("/api/defis/reclamer", {"id": sid}, ok=ok_, err=lambda m: None, timeout=8)

    def _mur_charger(self, e):
        niveau = str(e.get("niveau") or "")
        if not getattr(self, "jeton_compte", ""):
            self._atl_js("ATL.murRes(%s)" % json.dumps({"ok": False, "m": "Connecte-toi à ton compte pour voir le mur des solutions."}))
            return
        q = "/api/defis/mur" + ("?niveau=" + niveau if niveau in ("college", "lycee", "univ") else "")
        def ok(r, hors, t):
            self._atl_js("ATL.murRes(%s)" % json.dumps({"ok": True, "l": r.get("solutions", []), "hors": bool(hors), "t": self._date_courte(t) if hors else ""}))
        self.api_cache(q, "mur:" + (niveau or "tous"), ok=ok,
                       err=lambda m: self._atl_js("ATL.murRes(%s)" % json.dumps({"ok": False, "m": "Pas de connexion : réessaie quand tu es en ligne."})), timeout=8)

    def _mur_voter(self, e):
        try:
            sid = int(e.get("id"))
        except (TypeError, ValueError):
            return
        self.api("/api/defis/voter", {"id": sid},
                 ok=lambda r: self._atl_js("ATL.voteRes(%d,%s)" % (sid, json.dumps({"ok": True, "votes": r.get("votes", 0), "moi": bool(r.get("moi"))}))),
                 err=lambda m: None, err_serveur=lambda m: self._atl_js("ATL.voteRes(%d,%s)" % (sid, json.dumps({"ok": False, "m": m}))), timeout=8)
