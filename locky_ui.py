# -*- coding: utf-8 -*-
"""
locky_ui.py — Locky au premier plan, menu « dark web », calculatrice intégrée.

Sur Android la WebView des questions est une vue NATIVE posée au-dessus de la surface Kivy ; aucun widget Kivy
ne peut passer devant. Locky (avatar, bulle, menu, calculatrice) ET toutes les pages de l'application sont donc
affichés dans UNE WebView transparente, ajoutée après et avec une élévation plus haute, donc toujours devant.
Il n'existe plus de Locky Kivy : un seul Locky, celui de la page.
"""
import json
import time

from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.utils import platform

import locky_core as core
from locky_page import page_complete


try:
    from android_math_webview import run_on_ui_thread, _resoudre_activite, _diag, DOSSIER_APP
except Exception:                                    # PC sans le module Android
    run_on_ui_thread = lambda f: f
    _resoudre_activite = None
    DOSSIER_APP = "."

    def _diag(msg):
        print("[Locky]", msg)


# ======================================================================================================
#  Surcouche Android
# ======================================================================================================
class LockyOverlay:
    """WebView native transparente, toujours devant, qui affiche Locky (avatar / menu / calculatrice)."""

    def __init__(self, app, sur_evenement):
        self.app, self.sur_evenement = app, sur_evenement
        self._bulle_on = False            # une bulle est affichée : la zone native s'agrandit pour la contenir
        self._dp0 = None                  # position libre (x, haut) du petit Locky pendant qu'on le glisse
        self._vue = None
        self.webview = None
        self.pret = False                 # la page HTML a envoyé « pret »
        self.mode = "avatar"              # avatar | menu | calc
        self._dernier_layout = None
        self._dernier_etat = None
        self._cb = None
        self._ev = None
        self._n = 0
        self.calc_pos = None
        self._d0 = None
        self._r0 = None
        self._dw = None

    @property
    def disponible(self):
        return platform == "android"

    def demarrer(self):
        if not self.disponible or self._ev is not None:
            return
        self._creer()
        self._ev = Clock.schedule_interval(self._tick, 1 / 20.0)

    # ---------------------------------------------------------------- création de la vue native
    def _creer(self):
        @run_on_ui_thread
        def creer():
            try:
                from jnius import autoclass
                WebView = autoclass("android.webkit.WebView")
                WebViewClient = autoclass("android.webkit.WebViewClient")
                FLP = autoclass("android.widget.FrameLayout$LayoutParams")
                Gravity = autoclass("android.view.Gravity")
                activite, _ = _resoudre_activite()
                try:
                    # doit être identique à celui de la WebView des questions (Pydroid3 : 1 seul répertoire de données)
                    WebView.setDataDirectorySuffix("nexusmath")
                except Exception as e:
                    _diag(f"Locky: setDataDirectorySuffix: {e}")
                wv = WebView(activite)
                wv.setWebViewClient(WebViewClient())
                wv.setBackgroundColor(0)                      # transparent
                wv.setLayerType(1, None)                      # rendu logiciel : fond transparent fiable
                wv.setVerticalScrollBarEnabled(False)
                wv.setHorizontalScrollBarEnabled(False)
                wv.setOverScrollMode(2)
                try:
                    wv.setElevation(80.0)                     # au-dessus de la WebView des questions, quel que soit l'ordre de création
                except Exception:
                    pass
                st = wv.getSettings()
                st.setJavaScriptEnabled(True)
                st.setDomStorageEnabled(True)
                st.setAllowFileAccess(True)
                st.setAllowFileAccessFromFileURLs(True)        # contenu 100 % local : permet de lire les pixels d'un badge JPEG
                st.setAllowUniversalAccessFromFileURLs(True)   # (retrait du fond à l'affichage) ; cette vue ne fait aucune requête réseau
                st.setSupportZoom(False)
                st.setBuiltInZoomControls(False)
                p = FLP(1, 1)
                p.gravity = Gravity.TOP | Gravity.LEFT
                wv.setVisibility(4)
                activite.addContentView(wv, p)
                wv.loadDataWithBaseURL("file://" + DOSSIER_APP + "/", page_complete(), "text/html", "UTF-8", None)
                self.webview = wv
                _diag("Locky: surcouche créée")
            except Exception as e:
                _diag(f"Locky: création impossible : {e}")
        try:
            creer()
        except Exception as e:
            _diag(f"Locky: thread UI inaccessible : {e}")

    # ---------------------------------------------------------------- Python -> page
    def js(self, code):
        wv = self.webview
        if wv is None or not self.disponible:
            return

        @run_on_ui_thread
        def exe():
            try:
                wv.evaluateJavascript(code, None)
            except Exception as e:
                _diag(f"Locky JS: {e}")
        exe()

    def dire(self, texte):
        if self.pret:
            self.js("LK.dire(%s)" % json.dumps(texte or ""))

    def pousser(self, etat):
        brut = json.dumps(etat, ensure_ascii=False, sort_keys=True)
        if brut != self._dernier_etat and self.pret:
            self._dernier_etat = brut
            self.js("LK.maj(%s)" % brut)

    def regler_mode(self, mode):
        self.mode = mode
        try:
            self.app.musique_pour_mode(mode)
        except Exception:
            pass
        try:                                   # une page HTML est ouverte : Kivy ne décale plus la fenêtre (c'est la page qui gère le clavier)
            Window.softinput_mode = "below_target" if mode == "avatar" else ""
        except Exception:
            pass
        if mode == "avatar":
            self.app._page_courante_active = False            # plus de page en cours : on est sur l'écran de jeu
        self._dernier_layout = None
        self._vue = None
        if self.pret:
            self.js("LK.mode(%s)" % json.dumps(mode))

    # ---------------------------------------------------------------- page -> Python (lecture des événements)
    def _callback(self):
        from jnius import PythonJavaClass, java_method

        class _Rappel(PythonJavaClass):
            __javainterfaces__ = ["android/webkit/ValueCallback"]
            __javacontext__ = "app"

            def __init__(self, fn):
                super().__init__()
                self._fn = fn

            @java_method("(Ljava/lang/Object;)V")
            def onReceiveValue(self, valeur):
                try:
                    self._fn(valeur.toString() if hasattr(valeur, "toString") else str(valeur))
                except Exception as e:
                    _diag(f"Locky rappel: {e}")
        return _Rappel(self._recu)

    def _recu(self, brut):
        try:
            interne = json.loads(brut)                    # evaluateJavascript renvoie une chaîne JSON
            evts = json.loads(interne) if isinstance(interne, str) else interne
        except Exception:
            return
        for e in evts or []:
            Clock.schedule_once(lambda dt, e=e: self._traiter(e), 0)

    def _traiter(self, e):
        if e.get("a") == "pret":
            self.pret = True
            self._dernier_etat = None
            self.js("LK.mode(%s)" % json.dumps(self.mode))
        self.sur_evenement(e)

    def _lire(self):
        wv = self.webview
        if wv is None:
            return
        if self._cb is None:
            self._cb = self._callback()
        cb = self._cb

        @run_on_ui_thread
        def lire():
            try:
                wv.evaluateJavascript("(function(){var q=window.__lk_q||[];window.__lk_q=[];return JSON.stringify(q);})()", cb)
            except Exception as e:
                _diag(f"Locky lecture: {e}")
        lire()

    # ---------------------------------------------------------------- glisser (Locky ou calculatrice)
    def drag(self, e):
        """La page envoie la position DOIGT en pixels écran (donc indépendante du déplacement de la vue)."""
        ph, w = e.get("ph"), e.get("w")
        W, H = Window.width, Window.height
        if ph == "s":
            if self.mode != ("calc" if w == "calc" else "avatar"):
                return
            if w == "calc":
                r = self._rect()
                if r is None:
                    return
                self._r0 = (r[0], r[1])
            else:
                self._bulle_on = False                                  # pendant le glisser, la zone redevient petite
                xi, haut = self._pos_image()
                self._r0 = (xi, haut)
                self._dp0 = (xi, haut)
            self._d0 = (float(e.get("x", 0)), float(e.get("y", 0)))
            self._dw = w
        elif ph == "m" and self._d0 is not None:
            dx, dy = float(e.get("x", 0)) - self._d0[0], float(e.get("y", 0)) - self._d0[1]
            if self._dw == "calc":
                r = self._rect()
                if r is None:
                    return
                nx = self._r0[0] + dx
                ny = self._r0[1] - dy                                   # l'écran descend, Kivy monte
                self.calc_pos = (max(0, min(W - r[2], nx)), max(0, min(H - r[3], ny)))
            else:
                box = self._boite()
                self._dp0 = (max(0, min(W - box, self._r0[0] + dx)), max(dp(8), min(H - box - dp(8), self._r0[1] + dy)))
        elif ph == "e":
            if self._d0 is not None and self._dw != "calc" and self._dp0 is not None:
                xi, haut = self._dp0
                box = self._boite()
                plage = max(1.0, H - box - 2 * dp(8))
                cfg = self.app.locky_cfg
                cfg["lk_c"] = "g" if xi + box / 2 < W / 2 else "d"      # s'accroche au bord le plus proche
                cfg["lk_y"] = round(max(0.0, min(1.0, (haut - dp(8)) / plage)), 4)
                cfg["coin"] = ""
                self._dp0 = None
                self.app.sauvegarder_donnees_locales()
                self.pousser(self.app.locky_donnees())
            self._d0 = None
            self._dp0 = None

    # ---------------------------------------------------------------- géométrie du petit Locky
    @staticmethod
    def _boite():
        return dp(84)

    def _pos_image(self):
        """(x gauche, haut) du petit Locky en pixels Kivy (haut mesuré depuis le haut de l'écran)."""
        W, H = Window.width, Window.height
        box = self._boite()
        if self._dp0 is not None:
            return self._dp0
        cfg = self.app.locky_cfg
        plage = max(1.0, H - box - 2 * dp(8))
        yf = max(0.0, min(1.0, float(cfg.get("lk_y", 0.4))))
        return (0 if cfg.get("lk_c", "d") == "g" else W - box), dp(8) + yf * plage

    def _geom_avatar(self):
        """(x, y_bas, w, h, cote, bulle) : la zone native n'enveloppe QUE le petit Locky (+ sa bulle tant qu'elle est affichée),
        donc le reste de l'écran (Quitter, réponses…) reste touchable."""
        W, H = Window.width, Window.height
        box, bw, bh = self._boite(), dp(190), dp(64)
        xi, haut = self._pos_image()
        cote = "g" if xi + box / 2 < W / 2 else "d"
        if self._bulle_on and self._dp0 is None:
            au_dessus = haut >= bh + dp(6)
            w, h = bw, box + bh
            x = max(0, min(W - w, xi if cote == "g" else xi + box - w))
            top = haut - bh if au_dessus else haut
        else:
            au_dessus, w, h, x, top = True, box, box, xi, haut
        return x, H - (top + h), w, h, cote, ("h" if au_dessus else "b")

    def _limite_haute(self, H):
        """Hauteur utilisable par une page plein écran : s'arrête sous le bandeau réseau (Kivy) quand il est affiché."""
        b = getattr(self.app, "banner_reseau", None)
        try:
            if b is not None and b.get_root_window() is not None and b.opacity > 0.05 and b.height > 2:
                bas = b.to_window(b.x, b.y)[1]
                if bas > H / 2:                            # bandeau tout en haut de l'écran
                    return max(dp(120), min(H, bas))
        except Exception:
            pass
        return H

    def _rect(self):
        """(x, y_bas, w, h) en pixels Kivy, ou None si la surcouche doit être cachée."""
        W, H = Window.width, Window.height
        haut = self._limite_haute(H)                       # bandeau « pas de connexion » : on le laisse visible au-dessus des pages
        if self.mode in ("menu", "param", "evo", "pg", "m3d", "atl", "prm", "gra", "etu", "scn"):
            return 0, 0, W, haut                               # pages principales : tout l'écran (sous le bandeau réseau s'il est affiché)
        if self.mode == "rang":
            return 0, 0, W, H                                  # popup de promotion plein écran
        if self.mode == "rangm":
            return dp(6), H - dp(138), W - dp(12), dp(128)     # bandeau compact en haut (entraînement)
        if self.mode == "calc" and self.app._page_courante_active:
            return 0, 0, W, haut                               # ouverte depuis un menu : page entière
        if self.mode == "calc":
            w, h = W - dp(20), dp(340)                        # compacte : la question reste visible
            x, y = self.calc_pos or (dp(10), dp(64))          # déplaçable : on la saisit par son en-tête
            return max(0, min(W - w, x)), max(0, min(H - h, y)), w, h
        x, y, w, h, cote, bulle = self._geom_avatar()
        self._vue_calc = (cote, bulle)
        return x, y, w, h

    def _tick(self, dt):
        self._n += 1
        if self.webview is None:
            return
        if self.mode != "avatar" or self._d0 is not None or self._n % 2 == 0:
            self._lire()
        r = self._rect() if self.pret else None
        cle = None if r is None else tuple(int(v) for v in r) + (self.mode,)
        if cle == self._dernier_layout:
            return
        self._dernier_layout = cle
        wv, H, mode_layout = self.webview, Window.height, self.mode
        if self.mode == "avatar" and r is not None and getattr(self, "_vue_calc", None) != self._vue:
            self._vue = self._vue_calc
            self.js("LK.vue(%s,%s)" % (json.dumps(self._vue[0]), json.dumps(self._vue[1])))

        @run_on_ui_thread
        def appliquer():
            try:
                from jnius import autoclass
                FLP = autoclass("android.widget.FrameLayout$LayoutParams")
                Gravity = autoclass("android.view.Gravity")
                if cle is not None:
                    x, y, w, h = r
                    p = FLP(max(1, int(w)), max(1, int(h)))
                    p.gravity = Gravity.TOP | Gravity.LEFT
                    p.setMargins(int(x), int(max(0, H - (y + h))), 0, 0)
                    wv.setLayoutParams(p)
                    wv.requestLayout()
                wv.setLayerType(1 if mode_layout == "avatar" else 2, None)   # matériel = défilement fluide ; logiciel = fond transparent fiable
                wv.setVisibility(0 if cle is not None else 4)
                if cle is not None:
                    from jnius import cast
                    par = wv.getParent()
                    par = cast("android.view.ViewGroup", par) if par is not None else None
                    if par is not None and par.getChildAt(par.getChildCount() - 1) != wv:
                        wv.bringToFront()                 # filet de sécurité en plus de l'élévation
            except Exception as e:
                _diag(f"Locky layout: {e}")
        appliquer()


# ======================================================================================================
#  Mixin de l'application
# ======================================================================================================
class FonctionsLocky:
    # ------------------------------------------------------------ données persistantes
    def locky_defauts(self):
        self.jours_connectes = 0
        self.dernier_jour_connexion = ""
        self.points_connexion = 0
        self.meilleur_rp = 0
        self.meilleure_note_examen = None
        self.locky_cfg = {"messages": True, "freq": "normal", "coin": "", "lk_c": "d", "lk_y": 0.4}
        self._defi_actif = False
        self._multi_actif = False
        self.calc_groupe_autorisee = True
        self.rangs_defauts()
        self.pages_defauts()

    def locky_vers_dict(self):
        return {"jours_connectes": self.jours_connectes, "dernier_jour_connexion": self.dernier_jour_connexion,
                "points_connexion": self.points_connexion, "meilleur_rp": self.meilleur_rp,
                "meilleure_note_examen": self.meilleure_note_examen, "locky_cfg": self.locky_cfg,
                "audio_cfg": self.audio_cfg_vers_dict(), **self.rangs_vers_dict()}

    def locky_depuis_dict(self, data):
        self.jours_connectes = int(data.get("jours_connectes", 0) or 0)
        self.dernier_jour_connexion = data.get("dernier_jour_connexion", "") or ""
        self.points_connexion = int(data.get("points_connexion", 0) or 0)
        self.meilleur_rp = int(data.get("meilleur_rp", 0) or 0)
        self.meilleure_note_examen = data.get("meilleure_note_examen", None)
        cfg = data.get("locky_cfg") or {}
        self.locky_cfg = {"messages": cfg.get("messages", True), "freq": cfg.get("freq", "normal"), "coin": "",
                          "lk_c": cfg.get("lk_c", "d") if cfg.get("lk_c") in ("g", "d") else "d",
                          "lk_y": max(0.0, min(1.0, float(cfg.get("lk_y", 0.4) or 0.4)))}
        coin = cfg.get("coin", "")
        if coin and "lk_c" not in cfg:                          # ancien réglage « coin » : converti en bord + hauteur
            self.locky_cfg["lk_c"], self.locky_cfg["lk_y"] = ("g" if coin[1] == "g" else "d"), (0.0 if coin[0] == "h" else 1.0)
        self.audio_cfg_depuis_dict(data.get("audio_cfg"))
        self.rangs_depuis_dict(data)

    # ------------------------------------------------------------ démarrage
    def locky_init(self):
        self.locky_msgs = core.MessagesLocky()
        self._locky_ctx = "menu"
        self._locky_t_activite = time.time()
        self._locky_t_idle = 0.0
        self._locky_texte = ""
        self.locky_overlay = LockyOverlay(self, self.locky_evenement)
        self.habiller_icone_neon(self.btn_parametres)          # icône ⚙ bien visible
        Window.bind(on_touch_down=lambda *a: setattr(self, "_locky_t_activite", time.time()))
        self.locky_overlay.demarrer()
        Clock.schedule_interval(self._locky_tick, 1.0)

    def locky_enregistrer_connexion(self):
        j, d, p, n, evt = core.maj_connexion(self.jours_connectes, self.dernier_jour_connexion,
                                             self.points_connexion, self.niveau_mascotte)
        self.jours_connectes, self.dernier_jour_connexion, self.points_connexion, self.niveau_mascotte = j, d, p, n
        if evt:
            self.sauvegarder_donnees_locales()
            Clock.schedule_once(lambda dt: self.locky_signal("niveau" if evt == "niveau" else "jour"), 1.0)

    def locky_noter_examen(self, note_sur_20):
        note = round(float(note_sur_20), 1)
        self.notes_examen.append(note)
        if self.meilleure_note_examen is None or note > self.meilleure_note_examen:
            self.meilleure_note_examen = note

    # ------------------------------------------------------------ permission de la calculatrice
    def _locky_web_attache(self):
        web = getattr(self, "web_quiz", None)
        try:
            return web is not None and web.get_root_window() is not None
        except Exception:
            return False

    def calculatrice_permise(self):
        if not self.reglage("carte_calculatrice"):
            return False, "Calculatrice désactivée (Paramètres › Paramètres généraux)."
        d = getattr(self, "_defi", None) or {}
        salon = getattr(self, "salon", None)
        return core.calculatrice_permise(
            defi_actif=bool(getattr(self, "_defi_actif", False) and self._locky_web_attache()),
            defi_genre=d.get("genre", ""), defi_cle=d.get("cle", ""), defi_titre=d.get("titre", ""),
            multi_actif=bool(getattr(self, "_multi_actif", False)),
            multi_autorisee=bool(getattr(self, "calc_groupe_autorisee", True)),
            salle_active=salon is not None,
            salle_autorisee=bool(((salon or {}).get("cfg") or {}).get("calculatrice", True)))

    # ------------------------------------------------------------ messages
    def locky_signal(self, evt, **kw):
        """Point d'entrée UNIQUE : l'appli dit ce qui se passe, Locky décide s'il réagit."""
        ctx_evt = {"menu", "choix_mode", "choix_classe", "entrainement", "examen", "defi", "defi_calcul_mental", "casse_tete",
                   "activites", "multi", "hub_multi", "salle_attente", "salle_question", "salle_fin", "cours", "stats",
                   "evolution", "ia", "parametres"}
        if evt in ctx_evt:
            self._locky_ctx = evt
            try:
                self.musique_pour_signal(evt)               # musique propre à l'écran (dossiers musiques/…)
            except Exception:
                pass
        if evt == "niveau":
            try:
                self.son_niveau()
            except Exception:
                pass
        self._locky_t_activite = time.time()
        kw.setdefault("nom", getattr(self, "nom_utilisateur", "") or "")
        if evt in ("niveau", "jour"):
            kw.setdefault("niveau", self.niveau_mascotte)
            kw.setdefault("jours", self.jours_connectes)
            kw.setdefault("pts", self.points_connexion)
        texte = self.locky_msgs.choisir(evt, freq=self.locky_cfg.get("freq", "normal"), **kw)
        if texte and self.locky_cfg.get("messages", True):
            self.locky_dire(texte)
            if evt in ("bonne_serie5", "bonne_serie10", "niveau") or (evt == "bonne" and kw.get("combo", 0) in (5, 10)):
                self.locky_overlay.js("LK.acro()")

    def _locky_tick(self, dt):
        """Une fois par seconde : état de la surcouche + réaction à l'INACTIVITÉ (jamais de message au hasard)."""
        if self.locky_overlay.mode == "calc" and not self.calculatrice_permise()[0]:
            self.locky_overlay.regler_mode("avatar")
            self.locky_signal("calc_interdite")
        self.locky_overlay.pousser(self.locky_donnees())
        self._rangs_tick()                                  # promotion ? (en attente pendant un examen)
        inactif = time.time() - self._locky_t_activite
        seuil = 25 if self.locky_cfg.get("freq") == "bavard" else 45
        if inactif > seuil and time.time() - self._locky_t_idle > 60:
            self._locky_t_idle = time.time()
            if self._locky_ctx in core.CTX_QUESTION:
                self.locky_signal("idle_question")
            elif self._locky_ctx == "menu":
                self.locky_signal("idle_menu")

    # ------------------------------------------------------------ données pour le menu
    def locky_donnees(self):
        a = core.analyser(getattr(self, "stats_chapitres", {}))
        ok, raison = self.calculatrice_permise()
        meilleur = max([self.meilleur_rp, self.points_de_rang] + [int(x) for x in (self.historique_scores or [0])])
        if meilleur != self.meilleur_rp:
            self.meilleur_rp = meilleur
        return {"nom": self.nom_mascotte, "niveau": self.niveau_mascotte, "pts": self.points_connexion,
                "jours": self.jours_connectes, "rp": self.points_de_rang, "rp_best": meilleur,
                "note_best": self.meilleure_note_examen, "total": a["total"], "reussite": a["reussite"],
                "echec": a["echec"], "forts": a["forts"], "faibles": a["faibles"],
                "cfg": self.locky_cfg, "lk": {"c": self.locky_cfg.get("lk_c", "d"), "y": self.locky_cfg.get("lk_y", 0.4)}, "calc": {"ok": ok, "raison": raison, "lib": self.outil_calcul_info()[0], "ic": self.outil_calcul_info()[1]}, "audio": self.audio_etat(), "reglages": self.reglages_payload(), "version": self.VERSION_APP, "rangs": self.rangs_payload(),
                "compte": {"connecte": bool(getattr(self, "jeton_compte", "")), "nom": getattr(self, "nom_utilisateur", ""),
                           "email": getattr(self, "email_utilisateur", ""), "ile": getattr(self, "ile_utilisateur", ""),
                           "ident": getattr(self, "identifiant_joueur", ""), "hors_ligne": bool(getattr(self, "compte_hors_ligne", False))}}

    # ------------------------------------------------------------ actions (appelées par le Locky Kivy ou la surcouche)
    def locky_dire(self, texte):
        """Fait parler Locky (la page efface la bulle toute seule après 5 à 7 secondes). '' = se taire."""
        self._locky_texte = texte or ""
        self.locky_overlay.dire(self._locky_texte)

    def locky_tap(self):
        self.locky_ouvrir_menu()

    def locky_ouvrir_menu(self):
        if self.locky_overlay.pret:
            self.locky_overlay.pousser(self.locky_donnees())
            self.locky_overlay.regler_mode("menu")

    def locky_ouvrir_calculatrice(self):
        ok, raison = self.calculatrice_permise()
        if not ok:
            self.locky_signal("calc_interdite")
            if self.locky_overlay.pret:
                self.locky_overlay.regler_mode("avatar")
            self.toast(raison) if hasattr(self, "toast") else None
            return
        if self.primaire_calcul_niveau() is not None:
            # CP : bâtonnets · CE/CM : opérations posées (à la place de la calculatrice)
            if self.raccourci_ouvrir_outil():       # fenêtre flottante PAR-DESSUS le défi en cours : on ne quitte rien
                ov = self.locky_overlay
                if ov.pret and ov.mode == "menu":
                    ov.regler_mode("pg" if self._page_courante_active else "avatar")
                return
            if self.locky_overlay.pret and self.page_outil_calcul():
                return                              # secours : page plein écran
        if self.locky_overlay.pret:
            plein = "true" if self._page_courante_active else "false"
            self.locky_overlay.js("document.documentElement.toggleAttribute('data-plein',%s)" % plein)
            self.locky_overlay.regler_mode("calc")

    def locky_placer(self, coin, anime=True):
        """coin : 'hg' 'hd' 'bg' 'bd' (réglage du menu de Locky) -> bord gauche/droit + haut/bas."""
        self.locky_cfg["lk_c"] = "g" if coin[1] == "g" else "d"
        self.locky_cfg["lk_y"] = 0.0 if coin[0] == "h" else 1.0

    def locky_evenement(self, e):
        a = e.get("a")
        if a == "pret":
            self.locky_overlay.dire(self._locky_texte)
            self.pages_rejouer()                       # une page demandée avant que la WebView soit prête s'affiche maintenant
        elif a in ("p", "lien", "audio"):
            self.param_evenement(e)
        elif a in ("rang_fin", "evo", "evo_cfg"):
            self.rangs_evenement(e)
        elif a == "drag":
            self.locky_overlay.drag(e)
        elif a == "tap":
            self.locky_tap()
        elif a == "dbl":
            self.locky_overlay.js("LK.excite()")
            self.locky_dire("Waaah !")
        elif a == "fermer":
            if not self.pages_reprendre():
                self.locky_overlay.regler_mode("avatar")
        elif a == "reglage":
            self.reglage_evenement(e)
        elif a == "pg":
            self.pages_evenement(e)
        elif a == "atl":
            self.atelier_evenement(e)
        elif a == "prm":
            self.primaire_evenement(e)
        elif a == "rap":
            self.rappels_evenement(e)
        elif a == "gra":
            self.graphes_evenement(e)
        elif a == "etu":
            self.etude_evenement(e)
        elif a == "scn":
            self.scanner_evenement(e)
        elif a == "bug":                                       # erreur JavaScript de l'interface HTML
            self.bug_evenement_js(e)
        elif a == "son":                                       # son demandé par la page (récompense, …)
            if e.get("k") == "recompense":
                self.son_recompense()
        elif a == "calc":
            self.locky_ouvrir_calculatrice()
        elif a == "pos":                                       # petit Locky posé (mode page) : bord + hauteur
            self.locky_cfg["lk_c"] = "g" if e.get("c") == "g" else "d"
            self.locky_cfg["lk_y"] = round(max(0.0, min(1.0, float(e.get("y", 0.4)))), 4)
            self.locky_cfg["coin"] = ""
            self.sauvegarder_donnees_locales()
        elif a == "bulle":                                      # une bulle s'affiche / disparaît : la zone native s'adapte
            self.locky_overlay._bulle_on = bool(e.get("on"))
        elif a == "cfg":
            k, v = e.get("k"), e.get("v")
            if k in ("messages", "freq", "coin"):
                self.locky_cfg[k] = v
                if k == "coin" and v:
                    self.locky_placer(v)
                    self.locky_cfg["coin"] = ""
                if k == "messages" and not v:
                    self.locky_dire("")
                self.sauvegarder_donnees_locales()
            self.locky_overlay.pousser(self.locky_donnees())
