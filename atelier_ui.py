# -*- coding: utf-8 -*-
"""
atelier_ui.py — Espace Défis & Atelier : ouverture de la page, sauvegarde du suivi, récompenses (RP/XP) et carte d'accueil.

Fichiers (dans user_data_dir, écriture atomique) :
  atelier.json         état complet envoyé par la page : carnets, défis (étapes, indices, journal, brouillons), série, trophées
  suivi_resume.json    petit résumé lu par l'accueil (défi en cours, série) + plafond de récompenses du jour
  suivi_sync.json      état de la synchronisation avec le serveur (à envoyer ?, dernier envoi, compte, appareil)
  atelier_<compte>.json  copie de la progression d'un compte déconnecté (retrouvée à sa prochaine connexion)

Synchronisation : chaque sauvegarde marque l'état « à envoyer » ; 20 s plus tard (ou au retour du réseau, ou à l'ouverture de
l'Espace Défis) l'appareil envoie atelier.json à /api/suivi/sync, le serveur le FUSIONNE avec ce qu'il connaît (la progression ne
recule jamais) et renvoie ce que l'appareil n'avait pas : autre téléphone, réinstallation. Rien n'est jamais perdu hors ligne.
La page (atelier_page.py) calcule tout ; Python ne fait que stocker, plafonner les récompenses et afficher le résumé.
"""
import json
import os
import random
import re
import time

import suivi_fusion as _F                      # même fichier que sur le serveur : l'appareil et le serveur fusionnent de la même façon

try:
    from kivy.clock import Clock
except Exception:          # tests hors Kivy
    Clock = None

CAP_RP_JOUR = 80          # récompenses maximales par jour (empêche de « farmer »)
CAP_PAR_EVENEMENT = 60
SUIVI_DELAI = 20          # secondes d'attente après la dernière sauvegarde avant d'envoyer (regroupe les actions d'une même partie)
SUIVI_INTERVALLE = 90     # secondes minimum entre deux synchronisations « de routine » (réseau revenu, retour dans l'app…)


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
        ov.js("RAP.etat(%s);ATL.charger(%s,%s,%s,%s)" % (json.dumps(self.rappels_pour_page()), json.dumps(self.atelier_lire()), json.dumps(cible), json.dumps(self._atl_reseau()), json.dumps(self._atl_profil())) + ";ATL.nuage(%s)" % json.dumps(self._suivi_nuage()))
        self._page_ouverte = True                    # la page d'origine reste « en cours » : la flèche ‹ y ramène
        Clock.schedule_once(lambda dt: self.atelier_sync(), 0.8)      # file d'envoi + statuts des solutions partagées
        return True

    def _atl_reseau(self):
        """État du compte pour la page : le partage exige un compte connecté ; « co » = en ligne maintenant."""
        return {"compte": bool(getattr(self, "jeton_compte", "")), "co": getattr(self, "en_ligne", None) is True}

    def _atl_profil(self):
        """Classe du profil (CP … 3ème année, '' si non renseignée) : la page en tire le niveau et le programme des défis générés."""
        try:
            return {"classe": self.classe_reelle() or ""}
        except Exception:
            return {"classe": str(getattr(self, "niveau_utilisateur", "") or "")}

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
            d = ("Défi flash réussi aujourd'hui ✔ Tu peux en demander un autre dans l'Espace Défis."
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
                self.suivi_marquer()                     # état à envoyer au serveur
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
        if plafonner:                                          # une récompense décidée par l'équipe ne mange pas le plafond du jour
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

    # ------------------------------------------------------------------ synchronisation du suivi (atelier.json) avec le serveur
    def _suivi_meta(self):
        m = self._atl_lire("suivi_sync.json", {})
        if not m.get("appareil"):
            m["appareil"] = "".join(random.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(8))
        return m

    def _suivi_meta_ecrire(self, m):
        try:
            _ecrire(self._atl_chemin("suivi_sync.json"), json.dumps(m, ensure_ascii=False))
        except Exception:
            pass

    @staticmethod
    def _suivi_nom_sain(ident):
        return re.sub(r"[^A-Za-z0-9_-]", "", str(ident or ""))[:40]

    def _suivi_il_y_a(self, t):
        try:
            d = max(0, time.time() - float(t))
        except (TypeError, ValueError):
            return ""
        if d < 90:
            return "à l'instant"
        if d < 3600:
            return "il y a %d min" % (d // 60)
        if d < 86400:
            return "il y a %d h" % (d // 3600)
        return "le " + time.strftime("%d/%m", time.localtime(float(t)))

    def _suivi_nuage(self):
        """Ce que la page affiche sous la bannière : ok / attente / en_cours / nocompte."""
        if not getattr(self, "jeton_compte", ""):
            return {"etat": "nocompte"}
        if getattr(self, "_suivi_en_cours", False):
            return {"etat": "en_cours"}
        m = self._atl_lire("suivi_sync.json", {})
        if m.get("sale"):
            return {"etat": "attente"}
        return {"etat": "ok", "t": self._suivi_il_y_a(m.get("dernier"))}

    def _suivi_nuage_pousser(self):
        self._atl_js("ATL.nuage(%s)" % json.dumps(self._suivi_nuage()))

    def suivi_marquer(self):
        """Appelé à chaque sauvegarde de la page : l'état local est plus récent que celui du serveur."""
        self._suivi_ver = getattr(self, "_suivi_ver", 0) + 1
        m = self._suivi_meta()
        if not m.get("sale"):
            m["sale"] = True
            self._suivi_meta_ecrire(m)
        if getattr(self, "jeton_compte", ""):
            self._suivi_planifier(SUIVI_DELAI)

    def _suivi_planifier(self, delai):
        if Clock is None:
            return
        try:
            Clock.unschedule(getattr(self, "_suivi_cb", None))
        except Exception:
            pass
        self._suivi_cb = lambda dt: self.suivi_synchroniser()
        Clock.schedule_once(self._suivi_cb, delai)

    def _suivi_recharger_page(self):
        ov = getattr(self, "locky_overlay", None)
        if ov is not None and getattr(ov, "mode", "") == "atl":
            try:
                ov.js("ATL.charger(%s,null,%s,%s);ATL.nuage(%s)" % (json.dumps(self.atelier_lire()), json.dumps(self._atl_reseau()),
                                                                     json.dumps(self._atl_profil()), json.dumps(self._suivi_nuage())))
            except Exception:
                pass

    def _suivi_adopter_compte(self, m):
        """Une progression appartient à UN compte. Premier lien : on adopte la progression de l'appareil (jouée avant l'inscription).
        Autre compte sur le même téléphone : on range l'ancienne, on repart de celle du nouveau compte (jamais de mélange)."""
        ident = self._suivi_nom_sain(getattr(self, "identifiant_joueur", ""))
        if not ident:
            return False
        ancien = m.get("compte") or ""
        if ancien == ident:
            return True
        fichier = self._atl_chemin("atelier.json")
        sauv = self._atl_chemin("atelier_%s.json" % ident)
        try:
            if ancien and os.path.exists(fichier):
                os.replace(fichier, self._atl_chemin("atelier_%s.json" % self._suivi_nom_sain(ancien)))
            if os.path.exists(sauv):
                if os.path.exists(fichier):                              # premier lien + copie d'une ancienne déconnexion : on réunit les deux
                    _ecrire(fichier, json.dumps(_F.fusionner(self._atl_lire("atelier.json", {}), self._atl_lire("atelier_%s.json" % ident, {})), ensure_ascii=False))
                    os.remove(sauv)
                else:
                    os.replace(sauv, fichier)
        except Exception:
            return False
        m["compte"] = ident
        m["sale"] = os.path.exists(fichier)
        self._suivi_meta_ecrire(m)
        self._suivi_recharger_page()
        return True

    def suivi_synchroniser(self, force=False, suite=None):
        """Envoie l'état si besoin et applique ce que le serveur apporte. `suite` (facultatif) est appelé quoi qu'il arrive à la fin."""
        def fin():
            if suite:
                try:
                    suite()
                except Exception:
                    pass
        if not getattr(self, "jeton_compte", "") or getattr(self, "en_ligne", None) is False:
            self._suivi_nuage_pousser()
            return fin()
        if getattr(self, "_suivi_en_cours", False):
            return fin()
        m = self._suivi_meta()
        if not self._suivi_adopter_compte(m):
            return fin()
        m = self._suivi_meta()
        now = time.time()
        besoin = m.get("sale") or not getattr(self, "_suivi_session", False) or (force and now - float(m.get("dernier", 0) or 0) > SUIVI_INTERVALLE)
        if not besoin:
            return fin()
        etat = self.atelier_lire()
        ver = getattr(self, "_suivi_ver", 0)
        self._suivi_en_cours = True
        self._suivi_nuage_pousser()
        try:
            corps = {"etat_gz": _F.compresser(etat), "appareil": m["appareil"]}
        except Exception:
            self._suivi_en_cours = False
            return fin()
        self.api("/api/suivi/sync", corps, ok=lambda r: self._suivi_recu(r, ver, fin), err=lambda msg: self._suivi_echec(fin),
                 err_serveur=lambda msg: self._suivi_echec(fin), timeout=25)

    def _suivi_recu(self, res, ver, fin=None):
        self._suivi_en_cours = False
        self._suivi_session = True
        m = self._suivi_meta()
        m["dernier"] = time.time()
        if isinstance(res, dict) and res.get("etat_gz"):
            try:
                serveur = _F.decompresser(res["etat_gz"])
            except ValueError:
                serveur = None
            if serveur is not None:
                try:
                    final = _F.fusionner(self.atelier_lire(), serveur)
                    _ecrire(self._atl_chemin("atelier.json"), json.dumps(final, ensure_ascii=False))
                    self._atl_js("ATL.synchro(%s)" % json.dumps(final, ensure_ascii=False))     # la page fusionne sans rien perdre de ce qui vient d'être fait
                except Exception:
                    pass
        if ver == getattr(self, "_suivi_ver", 0):
            m["sale"] = False
        else:
            self._suivi_planifier(SUIVI_DELAI)               # l'élève a continué à jouer pendant l'envoi : on renverra
        self._suivi_meta_ecrire(m)
        try:
            self.rappels_connecte()                          # dernier contact réussi avec le serveur (rappel « reconnecte-toi »)
        except Exception:
            pass
        self._suivi_nuage_pousser()
        if fin:
            fin()

    def _suivi_echec(self, fin=None):
        self._suivi_en_cours = False
        self._suivi_nuage_pousser()
        self._suivi_planifier(180)                          # réseau coupé en route : nouvel essai plus tard (la progression reste sur l'appareil)
        if fin:
            fin()

    def suivi_deconnexion(self, jeton, suite):
        """Avant de se déconnecter : dernier envoi, puis la progression du compte est rangée (le prochain élève repart de zéro, ce compte la retrouvera)."""
        ident = self._suivi_nom_sain(getattr(self, "identifiant_joueur", ""))
        deja = {"ok": False}

        def terminer():
            if deja["ok"]:
                return
            deja["ok"] = True
            suite()
        try:
            fichier = self._atl_chemin("atelier.json")
            if ident and os.path.exists(fichier):
                etat = self.atelier_lire()
                m = self._suivi_meta()
                corps = {"etat_gz": _F.compresser(etat), "appareil": m["appareil"]}
                os.replace(fichier, self._atl_chemin("atelier_%s.json" % ident))      # rangé tout de suite : l'envoi ci-dessous part avec le jeton encore valide
                for nom in ("suivi_resume.json",):
                    try:
                        os.remove(self._atl_chemin(nom))
                    except OSError:
                        pass
                m["compte"] = ""
                m["sale"] = False
                self._suivi_meta_ecrire(m)
                self.api("/api/suivi/sync", corps, ok=lambda r: terminer(), err=lambda msg: terminer(), err_serveur=lambda msg: terminer(), timeout=10, jeton=jeton)
                if Clock is not None:
                    Clock.schedule_once(lambda dt: terminer(), 8)                   # filet de sécurité : la déconnexion ne dépend jamais du réseau
                return
        except Exception:
            pass
        terminer()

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
        self.suivi_synchroniser(force=True)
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

    # ---- récompenses de l'équipe (solution vérifiée / retenue, proposition validée) : registre local anti-doublon
    def _recomp_registre(self):
        r = self._atl_lire("recompenses_recues.json", {})
        return r if isinstance(r, dict) else {}

    def _recomp_noter(self, cle):
        r = self._recomp_registre()
        r[str(cle)] = int(time.time())
        if len(r) > 400:                                         # on garde les 400 plus récentes
            for k, _ in sorted(r.items(), key=lambda kv: kv[1])[:len(r) - 400]:
                r.pop(k, None)
        try:
            _ecrire(self._atl_chemin("recompenses_recues.json"), json.dumps(r))
        except Exception:
            pass

    def _recomp_oublier(self, cle):
        r = self._recomp_registre()
        if r.pop(str(cle), None) is not None:
            try:
                _ecrire(self._atl_chemin("recompenses_recues.json"), json.dumps(r))
            except Exception:
                pass

    def recompense_equipe(self, cle, rp):
        """Crédite UNE fois une récompense décidée par l'équipe (hors plafond du jour). Retourne True si elle vient d'être créditée,
        False si elle l'avait déjà été (le registre est écrit AVANT le crédit : au pire une récompense est ratée, jamais doublée —
        et le serveur ne la marque « prise » qu'après confirmation, donc une réponse perdue ne la fait pas disparaître)."""
        rp = max(0, min(200, int(rp or 0)))
        if not rp or str(cle) in self._recomp_registre():
            return False
        self._recomp_noter(cle)
        try:
            self._atelier_recompense({"rp": rp, "xp": rp // 2}, plafonner=False)
        except Exception:
            self._recomp_oublier(cle)                      # le crédit a échoué : on ne marque pas la récompense comme reçue, elle sera retentée
            return False
        try:
            self.succes_incr("recompenses_equipe")
        except Exception:
            pass
        return True

    def _soum_reclamer(self, e):
        """Réclamation en DEUX TEMPS (serveur v2) : 1) « combien m'est dû ? » 2) je crédite, puis je CONFIRME.
        Tant que la confirmation n'est pas arrivée, le serveur redonnera le même montant : le registre local évite de le créditer deux fois."""
        try:
            sid = int(e.get("id"))
        except (TypeError, ValueError):
            return
        if getattr(self, "_soum_en_cours", None) is None:
            self._soum_en_cours = set()
        if sid in self._soum_en_cours:
            return
        self._soum_en_cours.add(sid)

        def fin(*_a):
            self._soum_en_cours.discard(sid)

        def confirme(cle):
            self.api("/api/defis/reclamer", {"id": sid, "v": 2, "confirme": cle}, ok=fin, err=fin, timeout=8)

        def du(res):
            cle, rp = str(res.get("cle") or ""), int(res.get("rp", 0) or 0)
            if not cle or rp <= 0:
                fin()
                return
            neuf = self.recompense_equipe("soumission:" + cle, rp)
            self._atl_js("ATL.reclamRes(%d,%d)" % (sid, rp if neuf else 0))
            confirme(cle)                                          # même si le crédit date d'avant : on (re)confirme pour que le serveur arrête de la proposer

        self.api("/api/defis/reclamer", {"id": sid, "v": 2}, ok=du, err=fin, timeout=8)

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
