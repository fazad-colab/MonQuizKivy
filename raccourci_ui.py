# -*- coding: utf-8 -*-
"""
raccourci_ui.py — raccourci « flamboyant » sur le bord GAUCHE de l'écran + fenêtre flottante de l'outil de calcul du primaire.

 * L'icône (≈ 50 dp) ouvre la calculatrice. Pour un élève de PRIMAIRE (CP à CM2), elle ouvre à la place une FENÊTRE FLOTTANTE
   (bâtonnets en CP, opérations posées du CE1 au CM2) posée PAR-DESSUS le défi en cours : la question, la mission ou l'atelier
   restent en dessous, rien n'est quitté, l'état de l'outil est conservé. Boutons de la fenêtre : ? aide · ⇅ haut/bas · ⬍ taille · ✕ fermer.
 * Android : une troisième WebView transparente (élévation 90 > Locky 80). Elle ne couvre que l'icône ou la fenêtre ouverte,
   le reste de l'écran garde ses touches. (Un widget Kivy serait caché derrière les vues natives.)
 * PC / secours : un bouton Kivy ; l'outil du primaire s'ouvre alors en page plein écran (page_outil_calcul).
 * Visible seulement quand elle est utile : jamais pendant l'intro, avec une fenêtre Kivy ouverte, ni pendant un défi de calcul
   mental (calculatrice interdite). Réglage : Paramètres › Paramètres généraux › « Raccourci calculatrice » (activé par défaut).
"""
import json

from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.utils import platform

try:
    from android_math_webview import run_on_ui_thread, _resoudre_activite, _diag, DOSSIER_APP
except Exception:                                    # PC sans le module Android
    run_on_ui_thread = lambda f: f
    _resoudre_activite = None
    DOSSIER_APP = "."

    def _diag(msg):
        print("[Raccourci]", msg)

import batons_page as _bp

TAILLE_DP = 52           # côté de la mini-WebView quand seule l'icône est affichée
HAUT_FRAC = 0.40         # position verticale de l'icône : 40 % depuis le haut, sur le bord gauche
MODES_PAGES = ("avatar", "atl", "prm", "etu", "gra")   # écrans où l'outil du primaire peut flotter (défis, missions, étude, graphes)
MODES_HAUT = ("atl", "prm", "etu", "gra")              # pages dont le clavier / pavé est en bas : la fenêtre s'ouvre en haut

CSS = r"""
croot{--cy:#00f0ff;--mg:#ff2bd6;--ok:#39ff88;--or:#ffb000;--vi:#9d6bff;--ro:#ff3b5c;--bl:#3d8bff;--ye:#ffe94a;--bg:#07060f;--tx:#e9eaff;--mut:#8a8fb8}
*{box-sizing:border-box}
html,body{margin:0;height:100%;background:transparent;overflow:hidden;-webkit-tap-highlight-color:transparent;font-family:system-ui,-apple-system,Roboto,sans-serif;color:var(--tx);-webkit-user-select:none;user-select:none}
.mut{color:var(--mut);font-size:11px;line-height:1.4}
/* ---- icône flamboyante ---- */
#b{position:absolute;left:2px;top:50%;width:42px;height:42px;margin-top:-21px;border-radius:50%;display:grid;place-items:center;opacity:.93;
  animation:halo 1.7s ease-in-out infinite alternate;box-shadow:0 0 10px rgba(255,176,0,.85),0 0 22px rgba(255,43,214,.55)}
#b:active{transform:scale(.88)}
#r{position:absolute;inset:0;border-radius:50%;background:conic-gradient(from 0deg,#ff2bd6,#ffb000,#ffe94a,#39ff88,#00f0ff,#9d6bff,#ff2bd6);animation:tour 2.6s linear infinite}
#d{position:absolute;inset:3.5px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#2b1450,#0d0820 70%)}
#g{position:relative;z-index:1;font-size:21px;line-height:1;animation:vibre 1.7s ease-in-out infinite alternate;filter:drop-shadow(0 0 4px rgba(255,233,74,.9))}
@keyframes tour{to{transform:rotate(360deg)}}
@keyframes halo{from{box-shadow:0 0 6px rgba(255,176,0,.55),0 0 12px rgba(255,43,214,.3)}to{box-shadow:0 0 14px rgba(255,233,74,.95),0 0 28px rgba(255,43,214,.7)}}
@keyframes vibre{from{transform:scale(.94) rotate(-4deg)}to{transform:scale(1.08) rotate(4deg)}}
/* ---- fenêtre flottante ---- */
#pan{display:none;position:absolute;inset:0;padding:2px;background:linear-gradient(135deg,var(--or),var(--mg) 45%,var(--cy));border-radius:18px;box-shadow:0 0 24px rgba(0,0,0,.7)}
body.ouv #pan{display:block}body.ouv #b{display:none}
#pan .int{position:absolute;inset:2px;display:flex;flex-direction:column;overflow:hidden;border-radius:16px;background:linear-gradient(160deg,#16092a,#07060f 55%,#091226)}
.tete{flex:none;display:flex;align-items:center;gap:6px;padding:7px 8px;border-bottom:1px solid rgba(255,176,0,.45)}
.tete .t{flex:1;min-width:0;font-weight:800;letter-spacing:.1em;color:var(--or);font-size:12px;text-shadow:0 0 8px var(--or);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tete .bt{min-width:34px;height:32px;padding:0 6px;display:grid;place-items:center;font-size:15px;font-weight:800;color:var(--cy);border:1px solid rgba(0,240,255,.5);border-radius:9px;background:rgba(0,240,255,.08);touch-action:manipulation}
.tete .bt:active{background:rgba(0,240,255,.35)}.tete .bt.x{color:var(--ro);border-color:var(--ro);background:rgba(255,59,92,.1)}
.corps{flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;touch-action:pan-y;padding:8px 10px 10px}
.atl-feuille{position:absolute;left:0;right:0;bottom:0;z-index:10;max-height:85%;overflow-y:auto;padding:14px;border-top:2px solid var(--cy);background:linear-gradient(180deg,#130a24,#07060f);transform:translateY(105%);transition:transform .28s;font-size:12.5px;line-height:1.55;color:#e0e2ff}
.atl-feuille.on{transform:none}.atl-feuille h4{margin:0 0 8px;font-size:12px;letter-spacing:.2em;color:var(--mg)}.atl-feuille p{margin:0 0 8px}
.atl-big{display:block;width:100%;margin:8px 0;padding:13px;font:800 13px ui-monospace,monospace;letter-spacing:.1em;border-radius:6px;touch-action:manipulation}
.atl-big.sec{color:var(--cy);background:rgba(0,240,255,.08);border:1px solid var(--cy)}
"""

HTML = r"""
<div id="b" onclick="RC.ev('tap')"><i id="r"></i><i id="d"></i><span id="g">&#129518;</span></div>
<div id="pan"><div class="int">
  <div class="tete"><div class="bt" onclick="BAT.aide(true)">?</div><div class="t" id="prmTitre">OUTIL DE CALCUL</div>
    <div class="bt" onclick="RC.ev('haut')">&#8645;</div><div class="bt" onclick="RC.ev('taille')">&#11021;</div><div class="bt x" onclick="RC.ev('fermer')">&#10005;</div></div>
  <div class="corps" id="prmCorps"></div>
  <div id="batDock"></div>
  <div class="atl-feuille" id="batAide"></div>
</div></div>
"""

JS = r"""
window.__rc_q=[];
var RC={
  ev:function(a){window.__rc_q.push({a:a});},
  g:function(s){document.getElementById('g').textContent=s;},
  ouvrir:function(niv){document.body.classList.add('ouv');BAT.reprendre(niv);},
  fermer:function(){document.body.classList.remove('ouv');BAT.aide(false);BAT.cacher();}
};
"""


def construire_page():
    """Document HTML complet de la mini-WebView : icône + fenêtre de l'outil (BAT / PZ de batons_page.py)."""
    return ('<!doctype html><html lang="fr"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">'
            '<style>' + CSS + _bp.CSS + '</style></head><body>' + HTML + '<script>' + JS + _bp.JS + '</script></body></html>')


PAGE = construire_page()


class RaccourciOverlay:
    def __init__(self, app):
        self.app = app
        self.webview = None
        self._cb = None
        self._ev = None
        self._cle = None
        self._glyphe = None
        self._btn = None                              # bouton Kivy (PC / secours)
        self.ouvert = False                           # fenêtre de l'outil ouverte ?
        self.grand = False
        self.haut = False

    # ---------------------------------------------------------------- démarrage
    def demarrer(self):
        if self._ev is not None:
            return
        if platform == "android":
            self._creer()
        self._ev = Clock.schedule_interval(self._tick, 0.15)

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
                    WebView.setDataDirectorySuffix("nexusmath")      # identique aux autres WebView (1 seul répertoire de données)
                except Exception as e:
                    _diag(f"Raccourci: setDataDirectorySuffix: {e}")
                wv = WebView(activite)
                wv.setWebViewClient(WebViewClient())
                wv.setBackgroundColor(0)
                wv.setLayerType(1, None)
                wv.setVerticalScrollBarEnabled(False)
                wv.setHorizontalScrollBarEnabled(False)
                wv.setOverScrollMode(2)
                try:
                    wv.setElevation(90.0)                            # au-dessus de Locky (80) et des questions
                except Exception:
                    pass
                st = wv.getSettings()
                st.setJavaScriptEnabled(True)
                st.setAllowFileAccess(False)
                st.setSupportZoom(False)
                p = FLP(1, 1)
                p.gravity = Gravity.TOP | Gravity.LEFT
                wv.setVisibility(4)
                activite.addContentView(wv, p)
                wv.loadDataWithBaseURL("file://" + DOSSIER_APP + "/", PAGE, "text/html", "UTF-8", None)
                self.webview = wv
                _diag("Raccourci: icône créée")
            except Exception as e:
                _diag(f"Raccourci: création impossible : {e}")
        try:
            creer()
        except Exception as e:
            _diag(f"Raccourci: thread UI inaccessible : {e}")

    # ---------------------------------------------------------------- Python -> page
    def js(self, code):
        wv = self.webview
        if wv is None:
            return

        @run_on_ui_thread
        def exe():
            try:
                wv.evaluateJavascript(code, None)
            except Exception as e:
                _diag(f"Raccourci JS: {e}")
        exe()

    # ---------------------------------------------------------------- fenêtre de l'outil
    def ouvrir_outil(self):
        """Ouvre la fenêtre flottante. False si impossible (PC, vue native absente, profil qui n'est pas de primaire)."""
        niv = self.app.primaire_calcul_niveau()
        if self.webview is None or niv is None:
            return False
        if not self.ouvert:
            self.haut = self.app.raccourci_mode_courant() in MODES_HAUT
        self.ouvert = True
        self.js("RC.ouvrir(%d)" % niv)
        self._cle = None
        return True

    def fermer_outil(self):
        if self.ouvert:
            self.ouvert = False
            self.js("RC.fermer()")
            self._cle = None

    # ---------------------------------------------------------------- page -> Python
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
                    _diag(f"Raccourci rappel: {e}")
        return _Rappel(self._recu)

    def _recu(self, brut):
        try:
            interne = json.loads(brut)
            evts = json.loads(interne) if isinstance(interne, str) else interne
        except Exception:
            return
        for e in evts or []:
            Clock.schedule_once(lambda dt, e=e: self._traiter(e), 0)

    def _traiter(self, e):
        a = e.get("a")
        if a == "tap":
            self.app.raccourci_tap()
        elif a == "fermer":
            self.fermer_outil()
        elif a == "taille":
            self.grand = not self.grand
            self._cle = None
        elif a == "haut":
            self.haut = not self.haut
            self._cle = None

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
                wv.evaluateJavascript("(function(){var q=window.__rc_q||[];window.__rc_q=[];return JSON.stringify(q);})()", cb)
            except Exception as e:
                _diag(f"Raccourci lecture: {e}")
        lire()

    # ---------------------------------------------------------------- géométrie
    def geometrie(self, W, H):
        """(gauche, haut, largeur, hauteur) en pixels, repère Android (origine en haut à gauche)."""
        if self.ouvert:
            h = int(min(dp(660), H * 0.88) if self.grand else min(dp(470), H * 0.62))
            w = int(W - dp(12))
            marge = int(dp(6))
            return marge, (marge if self.haut else int(H - h - marge)), w, h
        cote = int(dp(TAILLE_DP))
        return 0, int(H * HAUT_FRAC), cote, cote

    # ---------------------------------------------------------------- affichage
    def _tick(self, dt):
        try:
            visible = bool(self.app.raccourci_visible())
        except Exception:
            visible = False
        if not visible and self.ouvert:
            self.fermer_outil()                      # défi de calcul mental, popup, intro… : la fenêtre se range (l'état est gardé)
        glyphe = self.app.outil_calcul_info()[1] if visible else self._glyphe
        if platform == "android" and self.webview is not None:
            if self._btn is not None:                # la vue native est prête : le bouton de secours n'a plus lieu d'être
                self._btn.opacity, self._btn.disabled = 0, True
            self._tick_android(visible, glyphe)
        else:
            self._tick_kivy(visible)                 # PC, ou Android si la vue native n'a pas pu être créée

    def _tick_android(self, visible, glyphe):
        wv = self.webview
        if visible:
            self._lire()
        if glyphe and glyphe != self._glyphe:
            self._glyphe = glyphe
            self.js("RC.g(%s)" % json.dumps(glyphe))
        W, H = Window.width, Window.height
        cle = (visible, self.ouvert, self.grand, self.haut, W, H)
        if cle == self._cle:
            return
        self._cle = cle
        gx, gy, gw, gh = self.geometrie(W, H)

        @run_on_ui_thread
        def appliquer():
            try:
                from jnius import autoclass
                FLP = autoclass("android.widget.FrameLayout$LayoutParams")
                Gravity = autoclass("android.view.Gravity")
                if visible:
                    p = FLP(gw, gh)
                    p.gravity = Gravity.TOP | Gravity.LEFT
                    p.setMargins(gx, gy, 0, 0)
                    wv.setLayoutParams(p)
                    wv.requestLayout()
                wv.setVisibility(0 if visible else 4)
                if visible:
                    wv.bringToFront()
            except Exception as e:
                _diag(f"Raccourci layout: {e}")
        appliquer()

    def _tick_kivy(self, visible):
        """PC / secours : simple bouton Kivy sur le bord gauche."""
        root = getattr(self.app, "root_layout", None)
        if root is None:
            return
        if self._btn is None:
            from kivy.uix.button import Button
            self._btn = Button(text="Calc", size_hint=(None, None), size=(dp(46), dp(46)), pos_hint={"x": 0, "center_y": 1 - HAUT_FRAC},
                               background_normal="", background_color=(1, 0.69, 0, 0.92), color=(0.05, 0.02, 0.12, 1), bold=True,
                               on_release=lambda *_: self.app.raccourci_tap())
            root.add_widget(self._btn)
        self._btn.text = {"\U0001F9EE": "Calc", "\U0001F308": "Bât.", "\u270F\uFE0F": "Op."}.get(self.app.outil_calcul_info()[1], "Calc")
        self._btn.opacity = 1 if visible else 0
        self._btn.disabled = not visible


class FonctionsRaccourci:
    def raccourci_init(self):
        self._raccourci = RaccourciOverlay(self)
        self._prm_outil_plein = False              # l'outil du primaire est-il déjà ouvert en page plein écran ?
        self._raccourci.demarrer()

    def raccourci_mode_courant(self):
        """Mode réel de l'écran (le menu de Locky se superpose à l'écran d'où l'on vient)."""
        ov = getattr(self, "locky_overlay", None)
        if ov is None or not ov.pret:
            return "avatar"
        if ov.mode == "menu":
            return "pg" if getattr(self, "_page_courante_active", False) else "avatar"
        return ov.mode

    def raccourci_visible(self):
        """L'icône doit-elle être visible maintenant ?"""
        if not (self.reglage("raccourci_calc") and self.reglage("carte_calculatrice")):
            return False
        m = getattr(self, "mascotte", None)
        if m is None or m.get_root_window() is None or m.parent is not getattr(self, "root_layout", None):
            return False                                  # intro / écran où le plateau principal n'est pas affiché
        from locky_ui import popup_ouvert
        if popup_ouvert():
            return False                                  # une fenêtre (Popup) est ouverte : elle passe avant
        try:
            if not self.calculatrice_permise()[0]:
                return False                              # interdite pendant les défis de calcul mental
        except Exception:
            return False
        mode = self.raccourci_mode_courant()
        rc = getattr(self, "_raccourci", None)
        flottant = rc is not None and rc.webview is not None and self.primaire_calcul_niveau() is not None
        if flottant:
            if getattr(self, "_prm_outil_plein", False):
                return False                              # l'outil est déjà ouvert en page plein écran
            return mode in MODES_PAGES
        return mode == "avatar"                           # calculatrice classique : seulement sur les écrans de quiz

    def raccourci_ouvrir_outil(self):
        rc = getattr(self, "_raccourci", None)
        return bool(rc and rc.ouvrir_outil())

    def raccourci_tap(self):
        self.locky_ouvrir_calculatrice()
