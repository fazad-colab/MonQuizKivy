# -*- coding: utf-8 -*-
"""
en_ligne.py — fonctions ajoutées à l'application Math Quiz Comores (mixin pour FixedDynamicQuizApp)

  * SonButton / SoundManager ........ sons d'interaction sur TOUS les boutons (dossier ./sons)
  * vérification permanente d'Internet + bandeau « Activer Internet » + popup au démarrage
  * copie de l'identifiant (en-tête, popup de création, paramètres)
  * consentement RGPD + synchronisation du profil (collecte des données utilisateurs)
  * module « Joueurs » : recherche par identifiant/nom, joueurs en ligne, classement, fiche détaillée
  * salles multijoueurs EN LIGNE (téléphones séparés, sans limite de joueurs)
  * MODE CLASSE : le professeur est l'hôte, personnalise la session, partage un code ;
    chaque élève voit la question + les propositions et répond ; seul le professeur voit les réponses ;
    à la fin le tableau des scores s'affiche chez tout le monde
  * réglage du serveur (internet ou Wi-Fi local de la classe)
"""
import json
import os
import time

from urllib.parse import quote

from kivy.animation import Animation
from kivy.app import App
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.core.clipboard import Clipboard
from kivy.core.text import Label as CoreLabel
from kivy.core.window import Window
from kivy.graphics import Color, Line, RoundedRectangle
from kivy.metrics import dp
from kivy.network.urlrequest import UrlRequest
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button as _KButton
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.utils import platform

from android_math_webview import AndroidMathWebView

try:
    import certifi
    CA_FILE = certifi.where()
except Exception:  # pragma: no cover
    CA_FILE = None

DOSSIER = os.path.dirname(os.path.abspath(__file__))
URL_PAR_DEFAUT = "https://fazadnassur.pythonanywhere.com/"
from reseau_utils import texte_propre, est_panne_serveur
LETTRES = "ABCDEFGH"

# ---------------------------------------------------------------- palette « dark web »
BG = (0.02, 0.02, 0.05, 1)
PANEL = (0.08, 0.06, 0.17, 1)
PANEL2 = (0.12, 0.08, 0.26, 1)
CYAN = (0.0, 0.94, 1.0, 1)
MAG = (1.0, 0.17, 0.84, 1)
VERT = (0.13, 0.80, 0.42, 1)
ROUGE = (0.80, 0.14, 0.24, 1)
AMBRE = (0.95, 0.65, 0.05, 1)


# =======================================
# Sons
# =======================================
class SoundManager:
    actif = True
    volume_fx = 1.0          # multiplicateur réglable dans Paramètres › Réglages audio
    _cache = {}

    @staticmethod
    def play(nom, volume=0.7):
        if not SoundManager.actif:
            return
        try:
            s = SoundManager._cache.get(nom)
            if s is None:
                for ext in (".ogg", ".wav", ".mp3"):
                    chemin = os.path.join(DOSSIER, "sons", nom + ext)
                    if os.path.exists(chemin):
                        s = SoundLoader.load(chemin)
                        break
                SoundManager._cache[nom] = s or False
            if s:
                s.volume = max(0.0, min(1.0, volume * SoundManager.volume_fx))
                s.stop()
                s.play()
        except Exception:
            pass


def _hauteur_texte(w, largeur):
    """Hauteur (px) qu'occupe le texte du widget une fois renvoyé à la ligne dans `largeur` pixels."""
    if not w.text:
        return 0
    try:
        cl = CoreLabel(text=w.text, font_size=w.font_size, bold=w.bold, markup=getattr(w, "markup", False),
                       font_name=w.font_name, halign="center", text_size=(max(20, largeur), None))
        cl.refresh()
        return cl.texture.height if cl.texture else 0
    except Exception:
        return 0


class Button(_KButton):
    """Remplace kivy.uix.button.Button dans main.py :
       - son de clic automatique sur chaque bouton
       - fin contour néon (thème « dark web ») sauf pour les boutons-icônes (image)
       - le texte est toujours renvoyé à la ligne dans la largeur du bouton et le bouton GRANDIT en hauteur
         (ou sa rangée horizontale) si son texte a besoin de plus de place ; il reprend sa taille d'origine sinon"""

    def __init__(self, **kwargs):
        icone = bool(kwargs.get("background_normal"))
        super().__init__(**kwargs)
        self._icone = icone
        if not icone:
            with self.canvas.after:
                Color(0.0, 0.94, 1.0, 0.45)
                self._neon = Line(rounded_rectangle=(self.x, self.y, self.width, self.height, dp(18)), width=dp(1))
            self.bind(pos=self._maj_neon, size=self._maj_neon)
            self._h_base = self.height if self.size_hint_y is None else None
            self._trig_fit = Clock.create_trigger(self._ajuster, -1)
            self.bind(width=self._trig_fit, text=self._trig_fit, font_size=self._trig_fit, parent=self._trig_fit)

    def _maj_neon(self, *args):
        self._neon.rounded_rectangle = (self.x, self.y, self.width, self.height, dp(18))

    def _ajuster(self, *args):
        if self._icone or not self.text or self.parent is None:
            return
        self.text_size = (max(dp(20), self.width - dp(16)), None)      # le texte reste dans le bouton
        besoin = _hauteur_texte(self, self.width - dp(16)) + dp(20)
        cible = None
        if self.size_hint_y is None:
            cible = self
        else:
            p = self.parent
            if isinstance(p, BoxLayout) and p.orientation == "horizontal" and getattr(p, "size_hint_y", 1) is None:
                cible = p
        if cible is None:
            return
        if getattr(cible, "_h_base", None) is None:
            cible._h_base = cible.height
        besoins = cible.__dict__.setdefault("_besoins_fit", {})
        besoins[id(self)] = besoin
        nouvelle = max(cible._h_base, max(besoins.values()))
        delta = nouvelle - cible.height
        if abs(delta) < 1:
            return
        cible.height = nouvelle
        app = App.get_running_app()
        lay = getattr(app, "interaction_layout", None)
        if lay is not None and not getattr(app, "_mode_question", False) and cible in list(lay.walk()):
            lay.height = max(0, lay.height + delta)                   # le défilement suit la nouvelle hauteur

    def on_press(self):
        SoundManager.play("clic", 0.5)


# =======================================
# Widgets utilitaires
# =======================================
def bouton(texte, couleur=PANEL2, cb=None, h=50, font="17sp", neon=CYAN):
    b = Button(text=texte, font_size=font, bold=True, size_hint=(1, None), height=dp(h), halign="center",
               valign="middle", background_normal="", background_color=(0, 0, 0, 0), color=(1, 1, 1, 1))
    b.bind(width=lambda i, w: setattr(i, "text_size", (w - dp(14), None)))
    b.canvas.after.clear()
    with b.canvas.before:
        Color(0, 0, 0, 0.5)
        b._ombre = RoundedRectangle(pos=(b.x + dp(3), b.y - dp(3)), size=b.size, radius=[dp(16)])
        Color(*couleur)
        b._fond = RoundedRectangle(pos=b.pos, size=b.size, radius=[dp(16)])
        Color(neon[0], neon[1], neon[2], 0.85)
        b._ligne = Line(rounded_rectangle=(b.x, b.y, b.width, b.height, dp(16)), width=dp(1.1))

    def maj(i, *_):
        i._ombre.pos = (i.x + dp(3), i.y - dp(3))
        i._ombre.size = i.size
        i._fond.pos = i.pos
        i._fond.size = i.size
        i._ligne.rounded_rectangle = (i.x, i.y, i.width, i.height, dp(16))
    b.bind(pos=maj, size=maj)
    if cb:
        b.bind(on_release=lambda *_: cb())
    return b


def etiquette(texte, h=None, couleur=(0.9, 0.93, 1, 1), taille="15sp", gras=False, align="center", markup=False):
    lb = Label(text=texte, font_size=taille, bold=gras, color=couleur, halign=align, valign="middle",
               size_hint=(1, None), markup=markup)
    lb.bind(width=lambda i, w: setattr(i, "text_size", (w - dp(10), None)))
    if h:
        lb.height = dp(h)
    else:
        def _maj(i, t):
            i.height = t[1] + dp(8)
            Clock.schedule_once(lambda dt: _refit(i), 0)
        lb.bind(texture_size=_maj)
    return lb


def _refit(label):
    """Recalcule la hauteur de l'écran courant quand un label (sans hauteur fixe) change de taille."""
    app = App.get_running_app()
    if app is not None and hasattr(app, "_fixer_hauteur") and label in list(app.interaction_layout.walk()):
        app._fixer_hauteur(0)


def champ(hint, h=46, texte=""):
    return TextInput(hint_text=hint, text=texte, multiline=False, size_hint=(1, None), height=dp(h), font_size="18sp",
                     background_color=(0.1, 0.08, 0.2, 1), foreground_color=(1, 1, 1, 1),
                     hint_text_color=(0.55, 0.55, 0.75, 1), cursor_color=CYAN, padding=[dp(12), dp(12)])


# =======================================
# Mixin principal
# =======================================
class FonctionsEnLigne:

    # init
    def init_en_ligne(self):
        self.url_serveur = URL_PAR_DEFAUT
        self.consentement = None 
        self.en_ligne = None 
        self.salon = None
        self._poll_salon = None
        self._fichier_reseau = os.path.join(self.user_data_dir, "reseau.json")
        self._charger_prefs_reseau()
        SoundManager.actif = getattr(self, "_son_actif", True)

        # bandeau réseau (en haut)
        self.banner_reseau = BoxLayout(orientation="horizontal", size_hint=(1, None), height=0, opacity=0,
                                       spacing=dp(6), padding=[dp(6), 0])
        with self.banner_reseau.canvas.before:
            Color(0.55, 0.05, 0.12, 1)
            self._banner_fond = RoundedRectangle(pos=self.banner_reseau.pos, size=self.banner_reseau.size, radius=[dp(10)])
        self.banner_reseau.bind(pos=lambda i, v: setattr(self._banner_fond, "pos", v),
                                size=lambda i, v: setattr(self._banner_fond, "size", v))
        self.lbl_banner = Label(text="Pas de connexion Internet", font_size="14sp", bold=True, halign="left", valign="middle")
        self.lbl_banner.bind(size=lambda i, v: setattr(i, "text_size", v))
        self.btn_banner = Button(text="Activer Internet", font_size="13sp", bold=True, size_hint=(None, 1), width=dp(140),
                                 background_normal="", background_color=(0.0, 0.7, 0.8, 1))
        self.btn_banner.bind(on_release=lambda *_: self._banner_action())
        self.banner_reseau.add_widget(self.lbl_banner)
        self.banner_reseau.add_widget(self.btn_banner)
        self.main_layout.add_widget(self.banner_reseau, index=len(self.main_layout.children))

        # bouton « copier mon identifiant » dans l'en-tête --------------------
        self.btn_copy_id = Button(text="ID\ncopier", font_size="11sp", bold=True, size_hint=(None, None),
                                  size=(dp(52), dp(50)), background_normal="", background_color=(0.1, 0.5, 0.6, 1),
                                  halign="center")
        self.btn_copy_id.bind(on_release=lambda *_: self.copier_identifiant())
        self.info_layout.add_widget(self.btn_copy_id)

        Clock.schedule_once(lambda dt: self.reveiller_serveur(), 0.3)
        Clock.schedule_once(lambda dt: getattr(self, "rappels_appliquer", lambda: None)(), 6.0)      # notifications : (re)programmées à chaque démarrage
        Clock.schedule_interval(self._ping_reseau, 6.0)
        Clock.schedule_interval(lambda dt: self.synchroniser_profil(), 120.0)
        Clock.schedule_once(self._verifier_consentement, 3.0)

    # ------------------------------------------------------------ préférences
    def _charger_prefs_reseau(self):
        try:
            with open(self._fichier_reseau, "r", encoding="utf-8") as f:
                d = json.load(f)
            self.url_serveur = d.get("url_serveur", URL_PAR_DEFAUT) or URL_PAR_DEFAUT
            self.consentement = d.get("consentement", None)
            self._son_actif = d.get("son_actif", True)
        except Exception:
            pass

    def _sauver_prefs_reseau(self):
        try:
            with open(self._fichier_reseau, "w", encoding="utf-8") as f:
                json.dump({"url_serveur": self.url_serveur, "consentement": self.consentement,
                           "son_actif": SoundManager.actif}, f)
        except Exception:
            pass

    # --------------------------------------------------------------- réseau
    def url_api(self, chemin):
        return self.url_serveur.rstrip("/") + chemin

    def en_tetes_api(self, json_corps=True):
        """En-têtes communs à tous les appels serveur (jeton du compte connecté)."""
        h = {"Accept": "application/json"}
        if json_corps:
            h["Content-Type"] = "application/json"
        jeton = getattr(self, "jeton_compte", "")
        if jeton:
            h["Authorization"] = "Bearer " + jeton
        return h

    def api(self, chemin, corps=None, ok=None, err=None, timeout=5, jeton=None, err_serveur=None):
        def _ok(req, res):
            if isinstance(res, (str, bytes)):
                try:
                    res = json.loads(res)
                except Exception:
                    res = {"status": "error", "message": texte_propre(res, "réponse illisible")}
            if isinstance(res, dict) and res.get("status") == "error":
                if err_serveur:                      # le serveur a bien répondu : c'est un refus, pas une panne réseau
                    err_serveur(res.get("message", "erreur"))
                elif err:
                    err(res.get("message", "erreur"))
                return
            try:
                self.rappels_connecte()              # un échange réussi avec le serveur = « connecté » (repère du rappel de reconnexion)
            except Exception:
                pass
            if ok:
                ok(res)

        def _ko(req, e):
            msg = texte_propre(e.get("message", "erreur serveur") if isinstance(e, dict) else e)
            if isinstance(e, dict) and err_serveur and "session" not in str(msg).lower():
                err_serveur(msg)
                return
            if isinstance(e, dict) and "session" in str(e.get("message", "")).lower() and getattr(self, "jeton_compte", ""):
                self.jeton_compte = ""              # jeton refusé : il faudra se reconnecter
                try:
                    self.sauvegarder_donnees_locales()
                except Exception:
                    pass
            if err:
                err(msg)
        kw = dict(timeout=timeout, on_success=_ok, on_error=_ko, on_failure=_ko)
        if CA_FILE:
            kw["ca_file"] = CA_FILE
        h = self.en_tetes_api(corps is not None)
        if jeton:                                   # jeton explicite (vérification e-mail juste après l'inscription)
            h["Authorization"] = "Bearer " + jeton
        kw["req_headers"] = h
        if corps is not None:
            kw["req_body"] = json.dumps(corps)
        UrlRequest(self.url_api(chemin), **kw)

    def _ping_reseau(self, dt):
        ident = getattr(self, "identifiant_joueur", "") or ""
        def succes(r):
            self.serveur_panne = False
            self._maj_reseau(True)

        def echec(m):
            self.serveur_panne = est_panne_serveur(m)
            self._maj_reseau(False)
        self.api("/api/ping" + (f"?id={ident}" if ident else ""), ok=succes, err=echec,
                 timeout=4 if self.en_ligne else 12)          # un serveur qui se réveille peut mettre plus de 4 s

    def reveiller_serveur(self):
        """Au démarrage : envoie sans attendre des requêtes au serveur (réveil, première connexion lente), puis réessaie
        à 3, 9, 21 et 41 secondes tant qu'il n'a pas répondu."""
        self._reveil_essais = 0

        def tente(dt):
            if self.en_ligne is True or self._reveil_essais >= 5:
                return
            self._reveil_essais += 1
            self._ping_reseau(0)
            Clock.schedule_once(tente, (3, 6, 12, 20)[min(self._reveil_essais - 1, 3)])
        tente(0)

    def on_resume(self):
        """Retour dans l'application (écran rallumé, autre app quittée) : on vérifie le serveur tout de suite."""
        self.reveiller_serveur()
        envoi = getattr(self, "atelier_sync", None)
        if envoi:
            Clock.schedule_once(lambda dt: envoi(), 2.5)
        Clock.schedule_once(lambda dt: getattr(self, "rappels_appliquer", lambda: None)(), 4.0)

    def _banner_texte(self):
        """Texte du bandeau : « pas d'Internet » ou « serveur indisponible » (deux situations différentes)."""
        if not hasattr(self, "lbl_banner"):
            return
        panne = getattr(self, "serveur_panne", False)
        self.lbl_banner.text = "Serveur indisponible, nouvel essai automatique" if panne else "Pas de connexion Internet"
        self.btn_banner.text = "Réessayer" if panne else "Activer Internet"

    def _banner_action(self):
        if getattr(self, "serveur_panne", False):
            self.toast("Je réessaie de joindre le serveur…")
            self._ping_reseau(0)
        else:
            self.ouvrir_reglages_internet()

    def _maj_reseau(self, connecte):
        self._banner_texte()
        avant = self.en_ligne
        self.en_ligne = connecte
        if avant == connecte:
            return
        if connecte:
            self._montrer_banner(False)
            try:                                                # la fenêtre « Connexion Internet » n'a plus lieu d'être
                if self._page_courante_active and self._page_courante_titre() == "Connexion Internet":
                    self.page_retour_ou_fermer()
            except Exception as ex:
                print("fermeture fenêtre réseau :", ex)
            if avant is False:
                SoundManager.play("connexion")
                self.toast("Connexion rétablie")
            self.synchroniser_profil(force=True)
            for nom_f in ("recup_reessayer", "cache_rafraichir_tout"):        # lien de connexion en attente, données mises en cache : remises à jour
                try:
                    getattr(self, nom_f)()
                except Exception:
                    pass
            envoi = getattr(self, "atelier_sync", None)      # envoie les solutions mises en attente hors ligne
            if envoi:
                try:
                    envoi()
                except Exception:
                    pass
        else:
            self._montrer_banner(True)
            SoundManager.play("deconnexion")
            if avant is None:
                Clock.schedule_once(lambda dt: self._popup_hors_ligne(), 5.0)     # laisse le temps aux premiers réessais (serveur qui se réveille)

    def _montrer_banner(self, afficher):
        if afficher and not getattr(self, "reglage", lambda k: True)("alerte_reseau"):
            afficher = False                      # Paramètres généraux : alerte désactivée
        cible_h = dp(44) if afficher else 0
        Animation(height=cible_h, opacity=1 if afficher else 0, duration=0.25).start(self.banner_reseau)

    def ouvrir_reglages_internet(self):
        if platform != "android":
            self.toast("Active ta connexion Internet puis réessaie")
            return
        try:
            from jnius import autoclass
            Intent = autoclass("android.content.Intent")
            Settings = autoclass("android.provider.Settings")
            act = autoclass("org.kivy.android.PythonActivity").mActivity
            try:
                act.startActivity(Intent("android.settings.panel.action.INTERNET_CONNECTIVITY"))   # Android 10+
            except Exception:
                act.startActivity(Intent(Settings.ACTION_WIRELESS_SETTINGS))
        except Exception as e:
            print("Réglages internet :", e)
            self.toast("Ouvre les paramètres du téléphone → Réseau")

    def exiger_en_ligne(self):
        """True si on peut utiliser les fonctions en ligne ; sinon explique pourquoi."""
        if not self.en_ligne:
            self._popup_hors_ligne()
            return False
        if self.consentement is not True:
            self.demander_consentement(forcer=True)
            return False
        if not getattr(self, "identifiant_joueur", ""):
            self.toast("Crée d'abord ton profil")
            return False
        return True

    def toast(self, msg, duree=2.0):
        lb = Label(text=msg, font_size="14sp", bold=True, size_hint=(None, None), color=(1, 1, 1, 1))
        lb.texture_update()
        lb.size = (lb.texture_size[0] + dp(30), lb.texture_size[1] + dp(18))
        lb.pos = ((Window.width - lb.width) / 2, dp(90))
        with lb.canvas.before:
            Color(0.05, 0.4, 0.5, 0.95)
            fond = RoundedRectangle(pos=lb.pos, size=lb.size, radius=[dp(14)])
        lb.bind(pos=lambda i, v: setattr(fond, "pos", v), size=lambda i, v: setattr(fond, "size", v))
        self.root_layout.add_widget(lb)
        ov = getattr(self, "locky_overlay", None)               # une page de Locky couvre l'écran : le toast Kivy serait invisible
        if ov is not None and getattr(ov, "pret", False) and ov.mode != "avatar" and getattr(ov, "_dernier_layout", None) is not None:
            try:
                ov.js("LK.toast(%s)" % json.dumps(str(msg)))
            except Exception:
                pass
        a = Animation(opacity=1, duration=0.01) + Animation(opacity=0, duration=0.5, t="in_quad")
        Clock.schedule_once(lambda dt: (a.start(lb), Clock.schedule_once(lambda d: self.root_layout.remove_widget(lb), 0.6)), duree)

    # ------------------------------------------------------- copier identifiant
    def copier_identifiant(self, *args):
        ident = getattr(self, "identifiant_joueur", "")
        if not ident:
            self.toast("Pas encore d'identifiant")
            return
        try:
            Clipboard.copy(ident)
        except Exception as e:
            print("presse-papiers :", e)
        SoundManager.play("notif")
        self.toast(f"Identifiant {ident} copié ✔")

    # ----------------------------------------------------------- consentement
    def _verifier_consentement(self, dt):
        if self.consentement is not None:
            return
        if not getattr(self, "nom_utilisateur", ""):
            Clock.schedule_once(self._verifier_consentement, 4.0)
            return
        self.demander_consentement()

    def synchroniser_profil(self, force=False):
        """Envoie le profil au serveur (uniquement si connecté ET consentement donné)."""
        if not getattr(self, "en_ligne", False) or getattr(self, "consentement", None) is not True \
                or not getattr(self, "identifiant_joueur", "") or not getattr(self, "jeton_compte", ""):
            return
        if not force and time.time() - getattr(self, "_derniere_sync", 0) < 12:
            return
        self._derniere_sync = time.time()
        st = getattr(self, "stats_chapitres", {}) or {}
        bonnes = sum(v[0] for v in st.values() if isinstance(v, (list, tuple)) and len(v) == 2)
        total = sum(v[1] for v in st.values() if isinstance(v, (list, tuple)) and len(v) == 2)
        corps = {
            "identifiant": self.identifiant_joueur, "nom_utilisateur": self.nom_utilisateur,
            "classe_utilisateur": self.classe_utilisateur, "niveau_utilisateur": self.niveau_utilisateur,
            "sexe": getattr(self, "sexe_utilisateur", ""), "age": str(getattr(self, "age_utilisateur", "")),
            "points_de_rang": self.points_de_rang, "niveau_profil": self.niveau_profil, "xp": self.xp,
            "niveau_mascotte": self.niveau_mascotte, "xp_mascotte": self.xp_mascotte,
            "stats_chapitres": {k: v for k, v in st.items() if v and v[1] > 0},
            "bonnes": bonnes, "total": total, "consentement": True,
        }
        self.api("/api/sauvegarde", corps, timeout=6, ok=self._profil_accepte)

    def _profil_accepte(self, r):
        """Le serveur plafonne les gains impossibles : le téléphone s'aligne sur la valeur acceptée."""
        try:
            if r.get("points_rang_accepte") is not None and r["points_rang_accepte"] < self.points_de_rang:
                self.points_de_rang = r["points_rang_accepte"]
            if r.get("xp_accepte") is not None and r["xp_accepte"] < self.xp:
                self.xp = r["xp_accepte"]
            if r.get("niveau_profil_accepte") is not None and r["niveau_profil_accepte"] < self.niveau_profil:
                self.niveau_profil = r["niveau_profil_accepte"]
            self.sauvegarder_donnees_locales()
        except Exception as ex:
            print("alignement profil :", ex)

    # ================================================================ écrans
    def _ecran(self, titre, texte="", ratio_texte=0.2, garder_poll=False):
        """Prépare l'écran standard de l'application (réutilise info_label / question_label)."""
        if not garder_poll:
            self._arreter_poll_salon()
            self.salon = None
        if self.btn_parametres in self.info_layout.children:
            self.info_layout.remove_widget(self.btn_parametres)
        self.nettoyer_boutons_bas()
        self.arreter_chrono()
        self.chrono_label.text = ""
        self.interaction_layout.clear_widgets()
        self.scroll_texte.size_hint_y = ratio_texte
        self.scroll_interaction.size_hint_y = 1 - ratio_texte
        self.info_label.text = titre
        self.question_label.text = texte

    def _fixer_hauteur(self, minimum=500):
        if getattr(self, "_mode_question", False):
            return
        lay = self.interaction_layout
        total = sum(c.height for c in lay.children) + lay.spacing * max(0, len(lay.children) - 1) + dp(16)
        lay.height = max(total, dp(minimum) if minimum else 0)

    def _retour_accueil_btn(self, texte="« Revenir à l'Accueil", cb=None):
        return bouton(texte, ROUGE, cb or (lambda: self.afficher_menu_principal_modes()), neon=ROUGE)

    # ------------------------------------------------------------ hub multijoueur
    def afficher_hub_multijoueur(self, instance=None):
        self.locky_signal("hub_multi")
        self.page_hub()

    def _arreter_poll_salon(self):
        if getattr(self, "_poll_salon", None):
            self._poll_salon.cancel()
            self._poll_salon = None

    def quitter_salon(self):
        self._arreter_poll_salon()
        self.salon = None
        self.afficher_hub_multijoueur()

    def _salon_poll(self, dt):
        s = self.salon
        if not s:
            return False
        self.api(f"/api/salon/{s['code']}/etat?id={quote(self.identifiant_joueur)}", ok=self._salon_maj,
                 err=lambda m: None, timeout=4)

    def _salon_maj(self, res):
        s = self.salon
        if not s:
            return
        etat = res.get("etat")
        s["derniere"] = res
        if etat == "attente":
            if s["vue"] != "attente":
                self._vue_attente(res)
            self._maj_attente(res)
        elif etat == "question":
            if s["index_affiche"] != res["index_q"] or s["vue"] != "question":
                self._vue_question(res)
            self._maj_question(res)
        elif etat == "termine":
            if s["vue"] != "fin":
                self._arreter_poll_salon()
                self._vue_fin(res)

    def _salon_action(self, action):
        s = self.salon
        self.api(f"/api/salon/{s['code']}/{action}", {"hote_id": self.identifiant_joueur},
                 ok=lambda r: self._salon_poll(0), err=lambda m: self.toast("Erreur : " + str(m)))

    # -- question ---------------------------------------------------------------
    def _vue_question(self, res):
        self.locky_signal("salle_question", n=res.get("index_q", 0) + 1)
        self.page_fermer()                              # la question remplace la salle d'attente (page)
        s = self.salon
        s["vue"] = "question"
        s["index_affiche"] = res["index_q"]
        s["a_repondu"] = bool(res.get("a_repondu"))
        hote = s["role"] == "hote"
        joue = (not hote) or s["cfg"].get("hote_joue") or res.get("config", {}).get("hote_joue")
        q = res["question"]
        self._ecran(f"Question {res['index_q'] + 1}/{res['nb_questions']}", "", 0.0, garder_poll=True)
        self._disposition_question()          # plein écran : la page se partage l'espace avec les boutons du bas
        L = self.interaction_layout
        L.clear_widgets()
        s["widgets"] = {}
        web = AndroidMathWebView(size_hint=(1, 1))
        web.set_question({"enonce": q["enonce"], "options": q["options"], "explication": ""},
                         titre_tete=f"Salle {s['code']} · Q{res['index_q'] + 1}/{res['nb_questions']}", avec_explication=False,
                         cliquable=bool(joue) and not s["a_repondu"], on_choix=self._salon_repondre)
        L.add_widget(web)
        s["widgets"]["web"] = web
        s["widgets"]["statut"] = etiquette("", h=34, taille="14sp", couleur=CYAN)
        L.add_widget(s["widgets"]["statut"])
        s["widgets"]["boutons"] = []             # les propositions sont dans la page (rendu mathématique + clic)
        if joue and s["a_repondu"]:
            web.verrouiller()
        if hote:
            s["widgets"]["liste"] = etiquette("", taille="13sp", align="left")
            zone_liste = ScrollView(size_hint=(1, None), height=dp(64), do_scroll_x=False)
            zone_liste.add_widget(s["widgets"]["liste"])
            L.add_widget(zone_liste)
            ligne = BoxLayout(size_hint=(1, None), height=dp(50), spacing=dp(6))
            ligne.add_widget(bouton("Question suivante »", VERT, lambda: self._salon_action("suivante"), h=50, font="14sp", neon=VERT))
            ligne.add_widget(bouton("Voir les réponses", PANEL2, self.afficher_details_reponses, h=50, font="14sp", neon=AMBRE))
            L.add_widget(ligne)
            L.add_widget(bouton("Terminer la session", ROUGE, lambda: self._salon_action("terminer"), h=46, neon=ROUGE))
        else:
            L.add_widget(self._retour_accueil_btn("Quitter la salle", self.quitter_salon))
        SoundManager.play("notif")

    def _verrouiller_boutons(self, choisi=None):
        web = self.salon["widgets"].get("web")
        if web:
            web.verrouiller()
        for i, b in enumerate(self.salon["widgets"].get("boutons", [])):
            b.disabled = True
            if choisi is not None and i == choisi:
                b.opacity = 1
            else:
                b.opacity = 0.45

    def _salon_repondre(self, i):
        s = self.salon
        if not s or s["a_repondu"]:
            return
        s["a_repondu"] = True
        self._verrouiller_boutons(i)
        web = s["widgets"].get("web")
        if web:
            web.marquer(i)
        self.api(f"/api/salon/{s['code']}/repondre",
                 {"identifiant": self.identifiant_joueur, "index_q": s["index_affiche"], "choix": i},
                 ok=lambda r: self.toast("Réponse envoyée ✔"), err=lambda m: self.toast("Non envoyée : " + str(m)))

    def _maj_question(self, res):
        s = self.salon
        w = s["widgets"]
        if not w:
            return
        t = res.get("temps_restant")
        self.chrono_label.text = f"{t}s" if t is not None else ""
        if "statut" in w:
            etat = "Réponse envoyée — en attente des autres" if s["a_repondu"] else "À toi de répondre"
            if s["role"] == "hote" and not s["cfg"].get("hote_joue"):
                etat = f"{res.get('eleves_ont_repondu', 0)}/{res.get('nombre_eleves', 0)} ont répondu"
            w["statut"].text = etat
        if "liste" in w:
            lignes = [("[color=22ff88]✔[/color] " if p.get("a_repondu") else "[color=888899]…[/color] ") + (p.get("nom") or p["identifiant"])
                      for p in res.get("participants", [])]
            w["liste"].markup = True
            w["liste"].text = "\n".join(lignes[:40])
