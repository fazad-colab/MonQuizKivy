import random
import math
import json
import time
import os
import sys
import webbrowser
import traceback
from kivy.utils import platform
from android_math_webview import AndroidMathWebView, LETTRES
from comptes_ui import FonctionsComptes
from locky_ui import FonctionsLocky
from parametres_ui import FonctionsParametres
from rangs_ui import FonctionsRangs
from pages_ui import FonctionsPages
from compte_pages import FonctionsComptePages
from labo3d_ui import FonctionsLabo3D
from atelier_ui import FonctionsAtelier
from primaire_ui import FonctionsPrimaire
from rappels_ui import FonctionsRappels
from graphes_ui import FonctionsGraphes
from etude_ui import FonctionsEtude
from scanner_ui import FonctionsScanner
from latex_utils import latex_vers_texte, texte_vers_latex
from modules_defis import generer_activite, generer_casse_tete, TYPES_CASSE_TETE
from html import escape
from kivy.uix.widget import Widget
from kivy.uix.slider import Slider
from kivy.core.window import Window
from kivy.uix.popup import Popup
from kivy.uix.gridlayout import GridLayout
from kivy.core.audio import SoundLoader
from kivy.animation import Animation
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.screenmanager import Screen
from kivy.uix.image import Image
from moteur_quiz import MoteurMathematique, PROGRESSION_OFFICIELLE
from kivy.metrics import dp
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from en_ligne import Button, SoundManager, FonctionsEnLigne, bouton as bouton_neon, etiquette, champ
from kivy.uix.scrollview import ScrollView
from kivy.uix.progressbar import ProgressBar
from kivy.uix.textinput import TextInput
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle, Rectangle, Ellipse
from kivy.network.urlrequest import UrlRequest
from kivy.core.text import LabelBase

FICHES_LATEX = {
    "6ème": [("Priorités", "Multiplications et divisions d'abord, puis additions et soustractions."),
             ("Cercle", "Périmètre : $P = 2 \\times \\pi \\times R$"),
             ("Angles", "Aigu : $< 90^\\circ$ · Droit : $= 90^\\circ$ · Obtus : $> 90^\\circ$"),
             ("Symétrie axiale", "Pliage le long d'une droite.")],
    "5ème": [("Puissances", "$a^n \\times a^m = a^{n+m}$"),
             ("Triangle", "La somme des angles vaut toujours $180^\\circ$."),
             ("Symétrie centrale", "Demi-tour autour d'un centre : $O$ est le milieu de $[AA']$.")],
    "4ème": [("Rationnels", "Nombre s'écrivant $\\dfrac{a}{b}$ avec $b \\neq 0$."),
             ("Cosinus", "$\\cos \\alpha = \\dfrac{\\text{côté adjacent}}{\\text{hypoténuse}}$"),
             ("Relation de Chasles", "$\\overrightarrow{AB} + \\overrightarrow{BC} = \\overrightarrow{AC}$")],
    "3ème": [("Identités remarquables", "$(a+b)^2 = a^2 + 2ab + b^2$\n$(a-b)^2 = a^2 - 2ab + b^2$\n$(a-b)(a+b) = a^2 - b^2$"),
             ("Thalès", "$\\dfrac{OA}{OC} = \\dfrac{OB}{OD} = \\dfrac{AB}{CD}$"),
             ("Droite", "$y = ax + b$ où $a$ est le coefficient directeur.")],
    "2nde": [("Valeur absolue", "$|x|$ est la distance à zéro : $|x| \\geq 0$."),
             ("Vecteurs colinéaires", "$\\vec u(x\\,;y)$ et $\\vec v(x'\\,;y')$ sont colinéaires si $xy' - yx' = 0$.")],
    "1ére": [("Dérivées usuelles", "$(x^2)' = 2x$ · $(x^n)' = n\\,x^{n-1}$"),
             ("Second degré", "$\\Delta = b^2 - 4ac$\n$\\Delta > 0$ : 2 racines · $\\Delta = 0$ : 1 racine double · $\\Delta < 0$ : aucune racine réelle.")],
    "Terminale": [("Nombres complexes", "$z = a + ib$ avec $i^2 = -1$."),
                  ("Intégrale", "$\\displaystyle\\int_a^b f(x)\\,dx = F(b) - F(a)$ où $F$ est une primitive de $f$.")],
    "1ére année": [("Accélération de Coriolis", "$\\vec{a}_c = 2\\,\\vec{\\Omega} \\wedge \\vec{v}_r$"),
                   ("Base de Frenet", "$a_n = \\dfrac{v^2}{R}$"),
                   ("Théorème du rang", "$\\dim(\\mathrm{Ker}\\, f) + \\dim(\\mathrm{Im}\\, f) = \\dim(E)$"),
                   ("Développements limités en 0", "$\\cos x = 1 - \\dfrac{x^2}{2} + o(x^2)$\n$\\sin x = x - \\dfrac{x^3}{6} + o(x^3)$\n$e^x = 1 + x + o(x)$")],
}


# ___CLASS DU MASCOTTE ___
class DraggableMascot(FloatLayout):
    def __init__(self, **kwargs):
        super(DraggableMascot, self).__init__(**kwargs)
        self.size_hint = (None, None)
        self.size = (dp(200), dp(120))
        self.pos = (dp(60), dp(800))

        with self.canvas.before:
            Color(0.08, 0.18, 0.32, 0)
            self.bg_rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[8])

        self.bind(pos=self._update_graphics, size=self._update_graphics)

        self.layout_interne = BoxLayout(
            orientation='horizontal',
            size_hint=(1, 1),
            pos_hint={'x': 0, 'y': 0},
            padding=dp(0),
            spacing=dp(0)
        )

        self.avatar_img = Image(
            source='badges/locky.png',
            size_hint=(None, None),
            size=(dp(150), dp(150))
        )

        self.bulle_label = Label(
            text="Prêt pour le défi ?",
            font_size='12sp',
            color=(0.3, 0.8, 0.6, 1),
            halign='center',
            valign='middle',
            bold=True
        )
        self.bulle_label.bind(size=lambda s, w: setattr(s, 'text_size', w))

        self.layout_interne.add_widget(self.avatar_img)
        self.layout_interne.add_widget(self.bulle_label)
        self.add_widget(self.layout_interne)

        # Locky ne parle plus au hasard : il réagit aux événements (voir locky_ui.FonctionsLocky.locky_signal)
        self._ev_tap = None
        self.is_dragging = False

    def _update_graphics(self, instance, value):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            if touch.is_double_tap:
                if self._ev_tap is not None:
                    self._ev_tap.cancel()
                    self._ev_tap = None
                self.declencher_excitation()
                return True
            self.is_dragging = False
            self.start_touch_pos = touch.pos
            self.touch_offset_x = touch.pos[0] - self.x
            self.touch_offset_y = touch.pos[1] - self.y
            return True
        return super().on_touch_down(touch)

    def on_touch_move(self, touch):
        if self.collide_point(*touch.pos) or getattr(self, 'is_dragging', False):
            if hasattr(self, 'start_touch_pos'):
                distance = ((touch.pos[0] - self.start_touch_pos[0])**2 + (touch.pos[1] - self.start_touch_pos[1])**2)**0.5
                if distance > dp(10):
                    self.is_dragging = True

            if getattr(self, 'is_dragging', False):
                self.x = touch.pos[0] - self.touch_offset_x
                self.y = touch.pos[1] - self.touch_offset_y
                return True
        return super().on_touch_move(touch)

    def on_touch_up(self, touch):
        if self.collide_point(*touch.pos) or getattr(self, 'is_dragging', False):
            deplace = getattr(self, 'is_dragging', False)
            self.is_dragging = False
            if not deplace and not touch.is_double_tap and self.collide_point(*touch.pos):
                # 1 seul appui : menu de Locky (après un court délai pour laisser passer un éventuel double appui)
                self._ev_tap = Clock.schedule_once(self._tap_simple, 0.3)
            return True
        return super().on_touch_up(touch)

    def _tap_simple(self, dt):
        self._ev_tap = None
        app = App.get_running_app()
        if hasattr(app, 'locky_tap'):
            app.locky_tap()

    def dire(self, texte):
        self.bulle_label.text = texte

    def creer_paillette(self, dt):
        pos_globale_x, pos_globale_y = self.to_window(self.center_x, self.center_y)

        particule = FloatLayout(
            size_hint=(None, None),
            size=(dp(14), dp(14)),
            pos=(self.x + self.width / 2 + random.randint(int(dp(-15)), int(dp(15))),
                 self.y + self.height / 2 + random.randint(int(dp(-15)), int(dp(15))))
        )
        with particule.canvas:
            Color(0.4, 0.8, 1, 0.9)
            Ellipse(size=(dp(14), dp(14)), pos=(0, 0))

        Window.add_widget(particule)

        anim_flamme = Animation(
            size=(dp(4), dp(4)),
            y=particule.y + random.randint(int(dp(10)), int(dp(35))),
            x=particule.x + random.randint(int(dp(-10)), int(dp(10))),
            opacity=0,
            duration=0.35,
            t='out_quad'
        )
        anim_flamme.bind(on_complete=lambda *args: Window.remove_widget(particule) if particule.parent else None)
        anim_flamme.start(particule)

    def declencher_excitation(self):
        self.size_hint = (None, None)
        anim = Animation(duration=0)
        for _ in range(4):
            rand_x = random.randint(int(dp(10)), int(Window.width - self.width - dp(10)))
            rand_y = random.randint(int(Window.height * 0.05), int(Window.height - self.height - dp(50)))
            anim += Animation(x=rand_x, y=rand_y, duration=0.12, t='out_quad')

        for i in range(8):
            Clock.schedule_once(self.creer_paillette, i * 0.08)

        messages_excites = [
            "Waaah ! ",
            "Magie ! ",
            "Bougeotte ! ",
            "Génie ! "
        ]
        self.bulle_label.text = random.choice(messages_excites)

        anim.start(self)

    def changer_message_aleatoire(self, dt):
        messages = [
            "Prêt pour le défi ?",
            "Force à toi ! ",
            "La mathématique est un jeu !",
            "Montre ton génie !",
            "Encore un effort !",
            "Attention aux pièges !"
        ]
        self.bulle_label.text = random.choice(messages)

    def declencher_acrobatie(self, dt):
        anim = Animation(y=self.y + dp(30), duration=0.25) + Animation(y=self.y, duration=0.25)
        anim.start(self)

# ___CLASS PRINCIPAL ___
class FixedDynamicQuizApp(FonctionsScanner, FonctionsEtude, FonctionsGraphes, FonctionsRappels, FonctionsPrimaire, FonctionsAtelier, FonctionsLabo3D, FonctionsComptePages, FonctionsPages, FonctionsRangs, FonctionsParametres, FonctionsLocky, FonctionsComptes, FonctionsEnLigne, App):
    def build(self):

        if Window:
            Window.softinput_mode = 'below_target'

        # Valeurs par défaut de la mascotte avec Locky
        self.nom_mascotte = "Locky"
        self.niveau_mascotte = 1
        self.sound = None
        self.playlist = []
        self.playlist_question = []
        self.xp_mascotte = 0
        self.locky_defauts()

        # --- VARIABLES GLOBALES DE SESSION ---
        self.score = 0
        self.combo = 0
        self.bonne_reponse = ""
        self.explication_erreur = ""
        self.niveau_actuel = ""
        self.classe_actuelle = ""
        self.question_generee_ia = "Aucune question pour l'instant"
        self.mode_jeu = ""

        # --- DONNÉES UTILISATEUR & DEVELOPPEUR ---
        self.nom_utilisateur = ""
        self.niveau_utilisateur = ""
        self.classe_utilisateur = ""
        self.sexe_utilisateur = ""
        self.age_utilisateur = ""
        self.identifiant_joueur = ""
        self.classe_choisie = ""
        self.niveau_choisie = ""
        self.index_grade = 1
        self.nom_developpeur = "Fazad Nassur"
        self.jeton_compte = ""       
        self.ile_utilisateur = ""
        self.email_utilisateur = ""
        self.compte_hors_ligne = False
        self._mode_question = False         # True : la page de quiz occupe tout l'espace libre
        self.init_comptes()
        self.temps_debut_question = 0.0
        self.question_courante = None
        self.index_correct = 0

        # --- SYSTÈME DE PROGRESSION (XP & RANGS EXTENDUS TYPE COMPÉTITIF) ---
        self.xp = 0
        self.niveau_profil = 1
        self.points_de_rang = 0

        # --- FILE D'ATTENTE DES AVIS (HORS-LIGNE) ---
        self.file_attente_avis = []

        # Liste ordonnée mise à jour avec toutes les sous-catégories
        self.LISTE_RANGS = [
            "Bronze I ", "Bronze II ", "Bronze III ", "Bronze IV ", "Bronze V ",
            "Argent I ", "Argent II ", "Argent III ", "Argent IV ", "Argent V ",
            "Or I ", "Or II ", "Or III ", "Or IV ", "Or V ",
            "Platine I ", "Platine II ", "Platine III ", "Platine IV ", "Platine V ",
            "Diamant I ", "Diamant II ", "Diamant III ", "Diamant IV ", "Diamant V ",
            "Héroïque I ", "Héroïque II ", "Héroïque III ", "Héroïque IV ", "Héroïque V ",
            "Maître I ", "Maître II ", "Maître III ", "Maître IV ", "Maître V ",
            "Grand Maître I ", "Grand Maître II ", "Grand Maître III ", "Grand Maître IV ", "Grand Maître V ",
            "Master I ", "Master II ", "Master III ", "Master IV ", "Master V ",
            "Grand Master I ", "Grand Master II ", "Grand Master III ", "Grand Master IV ", "Grand Master V ",
            "Leadership "
        ]

        # --- SYSTÈME D'EXAMEN BLANC ---
        self.examen_questions = []
        self.examen_index_actuel = 0
        self.examen_reponses_eleve = []
        self.temps_examen_restant = 300

        self.pile_chapitres_courants = []
        self.ordre_classes = ["6ème", "5ème", "4ème", "3ème", "2nde", "1ére", "Terminale", "1ére année", "2éme année"]

        # Dictionnaire de profil harmonisé avec tes variables existantes
        self.profil_actuel = {
            "nom": getattr(self, 'nom_utilisateur', ''),
            "identifiant": getattr(self, 'identifiant_joueur', ''),
            "sexe": getattr(self, 'sexe_utilisateur', ''),
            "classe": getattr(self, 'classe_utilisateur', getattr(self, 'classe_choisie', '')),
            "niveau_utilisateur": getattr(self, 'niveau_utilisateur', ''),
            "niveau_profil_xp": getattr(self, 'niveau_profil', 1),
            "points_de_rang": getattr(self, 'points_de_rang', 0),
            "grade_actuel": self.obtenir_rang_actuel() if hasattr(self, 'obtenir_rang_actuel') else "Bronze I"
        }

        # --- STATISTIQUES AVANCÉES ---
        self.stats_chapitres = {}
        self.historique_scores = []
        self.nom_fichier_sauvegarde = os.path.join(self.user_data_dir, "mathquiz.json")

        # --- PROGRAMME OFFICIEL COMPLET ---
        # programme unique partagé avec le moteur et le serveur (Analyse 1 et Analyse 2 inclus)
        self.progression_officielle = {k: list(v) for k, v in PROGRESSION_OFFICIELLE.items()}
        self.progression_officielle["2éme année"] = []

        # --- DICTIONNAIRE DU FORMULAIRE DE COURS ---
        self.formulaire_cours = {
            "6ème": "• Priorités : Multiplications et divisions d'abord.\n• Périmètre Cercle = 2 × π × R\n• Angles : Aigu (<90°), Droit (=90°), Obtus (>90°).\n• Symétrie axiale : Pliage le long d'une droite.",
            "5ème": "• Formule des puissances : a^n × a^m = a^(n+m)\n• Triangle : La somme des angles vaut toujours 180°.\n• Symétrie centrale : Demi-tour autour d'un centre (O est le milieu).",
            "4ème": "• Rationnels : Nombre s'écrivant a/b avec b non nul.\n• Cosinus = Côté adjacent / Hypoténuse.\n• Relation de Chasles : vec(AB) + vec(BC) = vec(AC).",
            "3ème": "• Identités Remarquables :\n  1) (a+b)² = a² + 2ab + b²\n  2) (a-b)² = a² - 2ab + b²\n  3) (a-b)(a+b) = a² - b²\n• Thalès : OA/OC = OB/OD = AB/CD\n• Équation droite : y = ax + b (a = coefficient directeur).",
            "2nde": "• Valeur absolue : |x| est la distance à zéro. Toujours ≥ 0.\n• Vecteurs colinéaires si xy' - yx' = 0.",
            "1ére": "• Dérivées usuelles : (x²)' = 2x, (x^n)' = n·x^(n-1)\n• Second degré : Δ = b² - 4ac. Si Δ>0 (2 racines), Si Δ=0 (1 racine double), Si Δ<0 (0 racine réelle).",
            "Terminale": "• Nombre complexe : z = a + ib avec i² = -1.\n• Intégrale : Valeur de [F(b) - F(a)] où F est la primitive.",
            "1ére année": "• Accélération Coriolis : Ac = 2·vec(Ω) × vec(Vr)\n• Base de Frenet : An = v² / R\n• Théorème du rang : dim(Ker(f)) + dim(Im(f)) = dim(E)\n• Développements limités (en 0) :\n  cos(x) = 1 - x²/2 + o(x²)\n  sin(x) = x - x³/6 + o(x³)\n  e^x = 1 + x + o(x)",
            "2éme année": ""
        }

        for classe, chapitres in self.progression_officielle.items():
            for chap in chapitres:
                self.stats_chapitres[chap] = [0, 0]

        self.evenement_chrono = None
        self.chapitre_en_cours = ""

        #--- ROOT LAYOUT GLOBAL (superposer Locky) ---
        self.root_layout = FloatLayout()
        # ---INITIALISATION DES NUAGES ALÉATOIRES --
        self.clouds = []
        for _ in range(30):
            self.clouds.append({
                'x': random.randint(-300, Window.width),
                'y_offset': random.randint(50, 350),
                'width': random.randint(80, 180),
                'height': random.randint(30, 65),
                'speed': random.randint(25, 60)
            })

        # ===CONSTRUCTION DE L'INTERFACE ===
        if not hasattr(self, 'temps'):
            self.temps = 0

        self.main_layout = BoxLayout(orientation='vertical', padding=dp(5), spacing=dp(10))

        with self.main_layout.canvas.before:
            self.rect_color = Color(0.02, 0.02, 0.05, 1)
            self.rect = RoundedRectangle(
                size=self.main_layout.size,
                pos=self.main_layout.pos,
                radius=[dp(15)]
            )

            Color(0.0, 0.9, 1.0, 0.055)
            self.cloud_rects = []
            for cloud in self.clouds:
                rect = RoundedRectangle(
                    pos=(cloud['x'], self.main_layout.y + cloud['y_offset']),
                    size=(cloud['width'], cloud['height']),
                    radius=[cloud['height'] / 2]
                )
                self.cloud_rects.append((rect, cloud))

        self.main_layout.bind(size=self._update_rect, pos=self._update_rect)

        Clock.schedule_interval(self._animer_fond_principal, 1/30)

        # 1. Zone d'en-tête
        self.info_layout = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(50), spacing=dp(2))
        self.info_label = Label(text="Initialisation en cours...", font_size='18sp', bold=True, color=(1, 0.84, 0, 1), halign='left', valign='middle')
        self.info_label.bind(size=self._update_text_size)
        self.chrono_label = Label(text="", font_size='22sp', bold=True, color=(1, 0.35, 0.35, 1), halign='right', valign='middle')
        self.btn_parametres = Button(
            background_normal='icone_appli/parametre.png',
            background_down='icone_appli/parametre.png',
            size_hint=(None, None),
            size=(dp(50), dp(50)),
            pos_hint={'top': 0.86, 'right': 0.96}
        )
        self.btn_parametres.bind(on_press=self.ouvrir_menu_parametres)

        self.chrono_label.bind(size=self._update_text_size)
        self.info_layout.add_widget(self.info_label)
        self.info_layout.add_widget(self.chrono_label)
        self.main_layout.add_widget(self.info_layout)
        self.info_layout.add_widget(self.btn_parametres)

        # 2. Zone d'affichage des énoncés
        self.scroll_texte = ScrollView(size_hint_y=0.10, do_scroll_x=False, do_scroll_y=True)
        self.question_label = Label(text="", font_size='20sp', halign='center', valign='middle', size_hint=(1, None), color=(1, 1, 1, 1))
        self.question_label.bind(width=lambda instance, value: setattr(instance, 'text_size', (value - 10, None)))
        self.question_label.bind(texture_size=lambda instance, size: setattr(instance, 'height', max(size[1] + 10, 40)))
        self.scroll_texte.add_widget(self.question_label)
        self.main_layout.add_widget(self.scroll_texte)

        # 3. Zone d'interaction dynamique principale
        self.scroll_interaction = ScrollView(size_hint_y=0.90, do_scroll_x=False, do_scroll_y=True)
        self.interaction_layout = BoxLayout(orientation='vertical', size_hint=(1, None), height=dp(500), spacing=dp(8))
        self.scroll_interaction.add_widget(self.interaction_layout)
        self.main_layout.add_widget(self.scroll_interaction)

        # Bouton persistant
        self.btn_menu_persistant = Button(text="Revenir au Menu Principal", font_size='20sp', bold=True, size_hint_y=None, height=dp(50), background_color=(0.75, 0.2, 0.2, 1))
        self.btn_menu_persistant.bind(on_press=self.action_retour_menu_persistant)

        self.btn_retour_isole = Button(text="« Retour Évolution", size_hint=(1, None), height=dp(50), font_size='22sp', bold=True, background_color=(0, 0, 0, 0))
        self.charger_donnees_locales()

        self.root_layout.add_widget(self.main_layout)

        self.mascotte = DraggableMascot()
        self.root_layout.add_widget(self.mascotte)
        self.charger_donnees_locales()
        self.locky_init()          # Locky au premier plan (surcouche Android) + menu + calculatrice

        Clock.schedule_interval(self.tenter_synchronisation_file_attente, 15.0)
        self.init_en_ligne()          # réseau, sons, copie d'ID, salles, joueurs
        self.afficher_ecran_demarrage()

        return self.root_layout

    def _animer_fond_principal(self, dt):
        if hasattr(self, 'cloud_rects'):
            for rect, cloud in self.cloud_rects:
                cloud['x'] += cloud['speed'] * dt
                if cloud['x'] > Window.width + 50:
                    cloud['x'] = random.randint(-350, -100)
                    cloud['y_offset'] = random.randint(30, int(self.main_layout.height * 0.7))
                    cloud['speed'] = random.randint(25, 60)
                    cloud['width'] = random.randint(80, 180)
                    cloud['height'] = random.randint(30, 65)
                    rect.size = (cloud['width'], cloud['height'])
                    rect.radius = [cloud['height'] / 2]
                rect.pos = (cloud['x'], self.main_layout.y + cloud['y_offset'])

        if hasattr(self, 'root_layout') and self.root_layout:
            self.root_layout.canvas.ask_update()

    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

    def _math_safe_text(self, text):
        return str(text).strip()

    def build_katex_page(self, enonce, opts=None, correct=None, exp=None):
        enonce_html = escape(self._math_safe_text(enonce)).replace('\n', '<br>')
        return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"
        onload="renderMathInElement(document.body, {{delimiters: [{{left: '$$', right: '$$', display: true}}, {{left: '$', right: '$', display: false}}], throwOnError: false}});"></script>
<style>
body {{ margin: 0; padding: 12px; font-family: sans-serif; font-size: 19px; line-height: 1.6;
       background: #0f172a; color: #f8fafc; }}
</style>
</head>
<body>{enonce_html}</body>
</html>"""

    def afficher_question_math_web(self, enonce, opts, correct, exp):
        html_content = self.build_katex_page(enonce, opts, correct, exp)
        return AndroidMathWebView(
            html_content,
            size_hint=(1, None),
        )

    def afficher_ecran_demarrage(self):
        self.nettoyer_boutons_bas()
        self.info_layout.opacity = 0
        self.scroll_texte.opacity = 0
        self.scroll_interaction.opacity = 0

        base = os.path.dirname(os.path.abspath(__file__))
        chemin_video = os.path.join(base,'Intro.mp4')
        chemin_logo = os.path.join(base, 'badges', 'logo.png')
        chemin_son = os.path.join(base, 'musiques', 'ouverture', 'Intro.ogg')
        self._intro_fini = False
        self._ev_fin_intro = None
        self._video_intro = None
        self._son_intro = None

        ecran_intro = FloatLayout()
        if not hasattr(self, 'mascotte') or self.mascotte is None:
            self.mascotte = DraggableMascot(size=(dp(160), dp(90)), pos=(dp(20), dp(150)))
        if self.mascotte.parent:
            self.mascotte.parent.remove_widget(self.mascotte)

        with ecran_intro.canvas.before:
            Color(0, 0, 0, 1)
            self.rect_splash = Rectangle(size=ecran_intro.size, pos=ecran_intro.pos)
        ecran_intro.bind(size=lambda inst, val: setattr(self.rect_splash, 'size', val))
        ecran_intro.bind(pos=lambda inst, val: setattr(self.rect_splash, 'pos', val))
        self.main_layout.add_widget(ecran_intro)

        if not self._lancer_video_intro(ecran_intro, chemin_video):
            self._intro_secours(ecran_intro, chemin_logo, chemin_son)

    def _lancer_video_intro(self, ecran, chemin):
        """Joue badges/intro.mp4 (avec son). Retourne False si la vidéo est absente ou illisible."""
        if not os.path.exists(chemin):
            print(f"Vidéo d'intro absente : {chemin}")
            return False
        try:
            from kivy.uix.video import Video
            video = Video(source=chemin, state='play', options={'eos': 'stop'}, volume=1.0,
                          allow_stretch=True, keep_ratio=True, size_hint=(1, 1))
        except Exception as e:
            print(f"Vidéo d'intro impossible à créer : {e}")
            return False
        self._video_intro = video
        ecran.add_widget(video)
        video.bind(eos=lambda inst, val: self._fin_intro(ecran) if val else None)
        # toucher l'écran passe l'intro
        ecran.bind(on_touch_down=lambda inst, touch: (self._fin_intro(ecran), True)[1])

        def verifier(dt):
            """Si aucune image n'est décodée après 5 s (codec absent…), on bascule sur Intro.ogg + logo."""
            if self._intro_fini or self._video_intro is None:
                return
            if video.texture is None or video.state != 'play':
                print("Vidéo d'intro non lisible : secours Intro.ogg")
                self._abandonner_video(ecran)
            elif video.duration and video.duration > 0:
                self._ev_fin_intro = Clock.schedule_once(lambda d: self._fin_intro(ecran), video.duration + 1.5)
        Clock.schedule_once(verifier, 5.0)
        return True

    def _abandonner_video(self, ecran):
        video, self._video_intro = self._video_intro, None
        try:
            if video is not None:
                video.state = 'stop'
                video.unload()
                if video.parent:
                    video.parent.remove_widget(video)
        except Exception as e:
            print(f"Arrêt vidéo : {e}")
        base = os.path.dirname(os.path.abspath(__file__))
        self._intro_secours(ecran, os.path.join(base, 'badges', 'logo.png'),
                            os.path.join(base, 'musiques', 'ouverture', 'Intro.ogg'))

    def _intro_secours(self, ecran_intro, chemin_logo, chemin_son):
        """Ancienne intro (logo + Locky) accompagnée du son Intro.ogg."""
        if os.path.exists(chemin_logo):
            logo_splash = Image(
                source=chemin_logo,
                nocache=True,
                allow_stretch=True,
                keep_ratio=True,
                size_hint=(0.9, 0.9),
                pos_hint={'center_x': 0.5, 'center_y': 1},
                opacity=0
            )
            ecran_intro.add_widget(logo_splash)
            anim = Animation(opacity=1, duration=0.5) + Animation(opacity=1, duration=2) + Animation(opacity=1, duration=0.5)
            anim.start(logo_splash)

        duree = 11
        try:
            if os.path.exists(chemin_son):
                self._son_intro = SoundLoader.load(chemin_son)
                if self._son_intro:
                    self._son_intro.volume = 1.0
                    self._son_intro.play()
                    if self._son_intro.length and self._son_intro.length > 1:
                        duree = min(20, max(6, self._son_intro.length + 0.5))
            else:
                print(f"Son d'intro absent : {chemin_son}")
        except Exception as e:
            print(f"Son d'intro : {e}")

        if self.mascotte.parent:
            self.mascotte.parent.remove_widget(self.mascotte)
        ecran_intro.add_widget(self.mascotte)
        self.sequence_intro_locky(self.mascotte)
        if self._ev_fin_intro is not None:
            self._ev_fin_intro.cancel()
        self._ev_fin_intro = Clock.schedule_once(lambda dt: self._fin_intro(ecran_intro), duree)

    def _fin_intro(self, ecran_intro):
        if self._intro_fini:
            return
        self._intro_fini = True
        if self._ev_fin_intro is not None:
            self._ev_fin_intro.cancel()
            self._ev_fin_intro = None
        try:
            if self._video_intro is not None:
                self._video_intro.state = 'stop'
                self._video_intro.unload()
            if self._son_intro:
                self._son_intro.stop()
                self._son_intro.unload()
        except Exception as e:
            print(f"Fin intro : {e}")
        self._video_intro = self._son_intro = None
        self.aller_au_menu_principal(ecran_intro)

    def sequence_intro_locky(self, mascot):
        points = [
            (Window.width * 0.4, Window.height * 0.7),
            (Window.width * 0.5, Window.height * 0.1),
            (Window.width * 0.3, Window.height * 0.8)
        ]
        messages = [
            f"Salut, je m'appelle {self.nom_mascotte} !",
            "Chargement... veuillez patienter.",
            f"Cher {self.nom_utilisateur}, c'est presque prêt !"
        ]

        for i in range(3):
            anim_move = Animation(pos=points[i], duration=0.4, t='out_quad')

            def set_msg(inst, val, m=messages[i]):
                mascot.bulle_label.text = m

            anim_wait = Animation(duration=2.90)
            sequence = anim_move + Animation(duration=0.5)
            sequence.bind(on_start=set_msg)
            Clock.schedule_once(lambda dt, s=sequence: s.start(mascot), i * 4.45)

    def initialiser_lecteur_musique(self):
        if hasattr(self, 'lecteur_actif') and self.lecteur_actif:
            return

        self.dossier_musique = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'musiques')

        if not os.path.exists(self.dossier_musique):
            os.makedirs(self.dossier_musique)
            print(f"Dossier 'musiques' créé ici : {self.dossier_musique}")
            self.playlist = []
            return

        self.playlist = [os.path.join(self.dossier_musique, f) for f in os.listdir(self.dossier_musique) if f.endswith('.ogg') and os.path.isfile(os.path.join(self.dossier_musique, f))]

        if not self.playlist:
            print("Aucun fichier .ogg trouvé à la racine du dossier 'musiques'.")
            return

        self.sound = None
        self.lecteur_actif = True
        self.musique_active = True
        self.volume_musique = 0.5
        self.jouer_musique_suivante()
        Clock.schedule_interval(self.verifier_fin_musique, 1)

    def jouer_musique_suivante(self):
        if not self.playlist or not getattr(self, 'musique_active', True):
            return

        if not hasattr(self, 'current_index') or self.current_index >= len(self.playlist):
            self.current_index = 0

        morceau_choisi = self.playlist[self.current_index]
        self.current_index += 1

        if self.sound:
            self.sound.stop()
            self.sound.unload()

        self.sound = SoundLoader.load(morceau_choisi)
        if self.sound:
            self.sound.volume = getattr(self, 'volume_musique', 0.5)
            self.sound.play()
            print(f"Lecture en cours (Menu) : {os.path.basename(morceau_choisi)}")

    def verifier_fin_musique(self, dt):
        if self.sound and self.sound.state == 'stop':
            if hasattr(self, 'playlist') and self.playlist and getattr(self, 'musique_active', True):
                self.jouer_musique_suivante()

    def aller_au_menu_principal(self, ecran_intro):
        if ecran_intro in self.main_layout.children:
            self.main_layout.remove_widget(ecran_intro)

        if self.mascotte.parent:
            self.mascotte.parent.remove_widget(self.mascotte)

        if self.mascotte not in self.root_layout.children:
            self.root_layout.add_widget(self.mascotte)

        self.initialiser_lecteur_musique()
        anim = Animation(opacity=1, duration=0.5)
        anim.start(self.info_layout)
        anim.start(self.scroll_texte)
        anim.start(self.scroll_interaction)

        if self.btn_parametres not in self.info_layout.children:
            self.info_layout.add_widget(self.btn_parametres)

        self.charger_donnees_locales()
        self.audio_appliquer_sauvegarde()       # volume / musique choisis dans Réglages audio
        self.locky_enregistrer_connexion()      # +1 point de connexion / jour ; 7 points = +1 niveau de Locky
        if self.compte_requis():
            self.demander_nom_utilisateur()     # créer / récupérer un compte (ou continuer hors-ligne)
        else:
            self.afficher_menu_principal_modes()

    def ouvrir_menu_parametres_legacy(self, instance):
        """Ancien menu Kivy (secours). Le menu par catégories est FonctionsParametres.ouvrir_menu_parametres."""
        self.locky_signal("parametres")
        if hasattr(self, 'layout_parametres') and self.layout_parametres in self.root_layout.children:
            self.root_layout.remove_widget(self.layout_parametres)

        self.layout_parametres = FloatLayout()

        with self.layout_parametres.canvas.before:
            Color(0, 0, 0, 0.95)
            self.rect_fond = Rectangle(size=(Window.width, Window.height), pos=(0, 0))

        lbl_titre = Label(
            text="PARAMÈTRES DE L'APPLICATION",
            font_size='22sp',
            bold=True,
            size_hint=(1, None),
            height=dp(50),
            pos_hint={'center_x': 0.5, 'top': 0.95}
        )
        self.layout_parametres.add_widget(lbl_titre)

        scroll_param = ScrollView(
            size_hint=(0.9, 0.8),
            pos_hint={'center_x': 0.5, 'top': 0.85},
            do_scroll_x=False
        )

        box_boutons = BoxLayout(
            orientation='vertical',
            spacing=dp(12),
            padding=[dp(10), dp(10)],
            size_hint_y=None
        )
        box_boutons.bind(minimum_height=box_boutons.setter('height'))

        h_btn = dp(55)

        options = [
            ("Modifier mes informations personnelles", self.afficher_formulaire_modification_infos, "rouge"),
            ("Consulter mes données enregistrées", self.afficher_donnees_utilisateur, "rouge"),
            ("Réglages Audio", self.ouvrir_menu_reglage, "rouge"),
            ("Copier mon identifiant", lambda x: self.copier_identifiant(), "rouge"),
            ("Mon compte (connexion / déconnexion)", lambda x: (self.fermer_menu_parametres(x), self.afficher_mon_compte()), "rouge"),
            ("Sons d'interaction : activer / couper", lambda x: self.basculer_sons(), "rouge"),
            ("Serveur (Internet ou Wi-Fi de la classe)", lambda x: (self.fermer_menu_parametres(x), self.afficher_reglage_serveur()), "rouge"),
            ("Supprimer mes données en ligne", lambda x: (self.fermer_menu_parametres(x), self.supprimer_mes_donnees_en_ligne()), "rouge"),
            ("Rester connecté au Développeur", lambda x: webbrowser.open("https://chat.whatsapp.com/FlcaUC6BTroDBzZ3ZujlVx"), "rouge"),
            ("Comment fonctionne l'appli", lambda x: self.afficher_popup_aide(), "rouge"),
            ("À propos & Version ", self.afficher_a_propos, "rouge"),
            ("Fermer les Paramètres", self.fermer_menu_parametres, "jaune")
        ]

        for texte, callback, couleur_type in options:
            btn = Button(
                text=texte,
                font_size='17sp',
                text_size=(Window.width * 0.75, None),
                halign='center',
                valign='middle',
                size_hint=(1, None),
                height=h_btn,
                background_color=(0, 0, 0, 0)
            )
            if callback:
                if "lambda" in str(callback) or callback == self.fermer_menu_parametres or callback == self.ouvrir_menu_reglage or callback == self.afficher_a_propos or callback == self.afficher_donnees_utilisateur:
                    btn.bind(on_release=callback)
                else:
                    btn.bind(on_press=callback)

            with btn.canvas.before:
                if couleur_type == "rouge":
                    Color(0.75, 0.2, 0.2, 0.9)
                    btn.ombre = RoundedRectangle(pos=(btn.x + dp(3), btn.y - dp(3)), size=btn.size, radius=[dp(20)])
                    Color(0.831, 0.682, 0.216, 1)
                    btn.fond = RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(20)])
                else:
                    Color(0.831, 0.682, 0.216, 0.9)
                    btn.ombre = RoundedRectangle(pos=(btn.x + dp(3), btn.y - dp(3)), size=btn.size, radius=[dp(20)])
                    Color(0.75, 0.2, 0.2, 1)
                    btn.fond = RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(20)])

                btn.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
                btn.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

            box_boutons.add_widget(btn)

        scroll_param.add_widget(box_boutons)
        self.layout_parametres.add_widget(scroll_param)

        self.root_layout.add_widget(self.layout_parametres)

    def ouvrir_menu_reglage(self, instance):
        self.layout_parametres.clear_widgets()

        lbl_titre = Label(
            text="RÉGLAGES",
            font_size='22sp',
            bold=True,
            size_hint=(1, None),
            height=dp(50),
            pos_hint={'center_x': 0.5, 'top': 0.9}
        )
        self.layout_parametres.add_widget(lbl_titre)

        box_contenu = BoxLayout(
            orientation='vertical',
            spacing=dp(25),
            padding=dp(20),
            size_hint=(0.85, None),
            height=dp(250),
            pos_hint={'center_x': 0.5, 'center_y': 0.55}
        )

        box_musique = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(50)
        )

        lbl_musique = Label(
            text="Musique de fond",
            font_size='18sp',
            halign='left',
            valign='middle',
            size_hint_x=0.75
        )
        lbl_musique.bind(size=lambda s, v: setattr(s, 'text_size', (v[0], None)))

        img_source = 'icone_appli/song_active.png' if getattr(self, 'musique_active', True) else 'icone_appli/song_desactive.png'
        self.btn_switch_musique = Image(
            source=img_source,
            size_hint_x=0.25,
            allow_stretch=True
        )
        self.btn_switch_musique.bind(
            on_touch_down=lambda inst, touch: self.basculer_musique(inst) if inst.collide_point(*touch.pos) else None
        )

        box_musique.add_widget(lbl_musique)
        box_musique.add_widget(self.btn_switch_musique)
        box_contenu.add_widget(box_musique)

        box_volume = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(50)
        )

        lbl_volume = Label(
            text="Volume",
            font_size='18sp',
            halign='left',
            valign='middle',
            size_hint_x=0.35
        )
        lbl_volume.bind(size=lambda s, v: setattr(s, 'text_size', (v[0], None)))

        slider_volume = Slider(
            min=0,
            max=1,
            value=getattr(self, 'volume_musique', 0.5),
            size_hint_x=0.65
        )
        slider_volume.bind(value=self.changer_volume)

        box_volume.add_widget(lbl_volume)
        box_volume.add_widget(slider_volume)
        box_contenu.add_widget(box_volume)

        self.layout_parametres.add_widget(box_contenu)

        btn_retour_param = Button(
            text="« Retour",
            font_size='18sp',
            text_size=(0.8 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            size_hint=(0.8, None),
            height=dp(50),
            pos_hint={'center_x': 0.5, 'top': 0.25},
            background_color=(0, 0, 0, 0)
        )
        btn_retour_param.bind(on_press=self.ouvrir_menu_parametres)
        with btn_retour_param.canvas.before:
            Color(0.831, 0.682, 0.216, 0.9)
            btn_retour_param.ombre = RoundedRectangle(pos=(btn_retour_param.x + dp(3), btn_retour_param.y - dp(3)), size=btn_retour_param.size, radius=[dp(20)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour_param.fond = RoundedRectangle(pos=btn_retour_param.pos, size=btn_retour_param.size, radius=[dp(20)])
            btn_retour_param.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour_param.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        self.layout_parametres.add_widget(btn_retour_param)

    def basculer_musique(self, instance):
        self.musique_active = not getattr(self, 'musique_active', True)
        if self.musique_active:
            instance.source = 'icone_appli/song_active.png'
            if hasattr(self, 'sound') and self.sound:
                self.sound.play()
            else:
                self.jouer_musique_suivante()
        else:
            instance.source = 'icone_appli/song_desactive.png'
            if hasattr(self, 'sound') and self.sound:
                self.sound.stop()

    def changer_volume(self, instance, valeur):
        self.volume_musique = valeur
        if hasattr(self, 'sound') and self.sound:
            self.sound.volume = self.volume_musique

    def fermer_menu_parametres(self, instance):
        if hasattr(self, 'layout_parametres'):
            self.root_layout.remove_widget(self.layout_parametres)
            del self.layout_parametres

    def afficher_popup_aide(self):
        texte_explicatif = (
            "[b]Guide d'utilisation de l'application :[/b]\n\n"
            "[b]Le Quiz de Mathématiques :[/b] Conçu spécialement pour vous accompagner dans vos révisions (Algèbre, Analyse, etc.) ou générales.\n\n"
            "  - [i]Mode Quiz :[/i] Lance les séries de questions aléatoires pour tester vos compétences.\n\n"
            "  - [i]Paramètres :[/i] Permet de configurer l'application, de rejoindre la communauté du développeur et de consulter ce guide.\n\n"
            "-[i]Mode IA :[/i] Permet d'avoir une plus vaste et divers question plus avancé cellons votre classe.\n\n"
            "[b]Guide d'utilisation des Paramètres :[/b]\n\n"
            "- [i]Modifier mes informations personnelles :[/i] Permet de mettre à jour votre nom, votre niveau universitaire ou de classe, votre âge ainsi que votre sexe. Des suggestions intelligentes s'affichent automatiquement lors de la saisie.\n\n"
            "- [i]Consulter mes données enregistrées :[/i] Affiche un récapitulatif complet de toutes vos informations personnelles actuellement sauvegardées dans l'application.\n\n"
            "- [i]À propos & Version Pro :[/i] Fournit les informations sur l'application (Version , développeur Fazad Nassur) et l'accès aux fonctionnalités avancées.\n\n"
            "- [i]Rester connecté au Développeur :[/i] Ouvre directement le groupe WhatsApp officiel pour rejoindre la communauté, suivre les mises à jour et échanger.\n\n"
            "- [i]Comment fonctionne l'appli :[/i] Ouvre ce guide d'aide interactif pour vous orienter à tout moment dans l'utilisation de l'application.\n\n"
            "• [b]Astuce :[/b] Restez connectés au Développeur via le bouton WhatsApp pour suivre les mises à jour et évolutions du Développeur !\n\n"
            "● [b]Navigation et option:[/b]\n\n"
            " - [i]Entraînement :[/i] Idéal pour s'exercer à son rythme sur des séries de questions dynamiques adaptées à votre classe. Un chronomètre rythmé et un système de combo pimentent vos sessions !\n\n"
            " - [i]Examen Blanc :[/i] Un mode sérieux composé d'une série de 10 questions chronométrées pour tester vos connaissances en conditions réalistes et obtenir un bilan noté sur 20.\n\n"
            " - [i]Joue jusqu'à 4 :[/i] Un mode multijoueur local (de 2 à 4 participants) pour affronter vos amis et voir qui a les meilleures compétences mathématiques.\n\n"
            " - [i]Niveaux d'Activités :[/i] Un parcours progressif de 16 activités spécialisées (allant du calcul mental à la physique quantique et l'analyse) qui se débloquent selon votre rang. Chaque activité est une série de 5 questions (voir « Activités & Casse-Tête » plus bas).\n\n"
            " - [i]Sujets Casse-Tête :[/i] Des défis de logique : paradoxes mathématiques, énigmes algébriques et défis géométriques poussés, en séries de 5 questions avec démonstration.\n\n"
            "[b]Comment répondre à une question (Entraînement et Examen) :[/b]\n\n"
            " - [i]Répondre :[/i] Touche directement une proposition (A, B, C, D) dans la page : elle se met en surbrillance pour confirmer ton choix. Les formules s'affichent en vrai rendu mathématique (fractions, racines, puissances, intégrales...).\n\n"
            " - [i]Entraînement :[/i] 60 secondes par question. Bonne réponse : +2 PR (+2 de bonus si tu réponds en moins de 7 s) et le combo monte. Mauvaise réponse ou temps écoulé : -3 PR et -2 de combo. La correction (vert / rouge) et la démonstration apparaissent sous les propositions, puis « Continuer » lance la question suivante.\n\n"
            " - [i]Examen Blanc :[/i] 10 questions et un chronomètre global de 5 minutes. Pas de correction entre les questions : la note sur 20 et toutes les corrections détaillées s'affichent à la fin. Note ≥ 16 : +6 PR ; note ≥ 10 : +2 PR ; sinon -4 PR.\n\n"
            " - [i]Un doute ? :[/i] Après une réponse en entraînement, ce bouton te permet d'écrire au développeur si une question te semble confuse ou erronée.\n\n"
            " - [i]Fiches Cours :[/i] Ouvre le formulaire de ta classe. Le chronomètre d'entraînement est arrêté pendant la lecture ; « Retour au Quiz » te ramène avec une nouvelle question.\n\n"
            " - [i]Boutons de retour :[/i] « Quitter » (quiz) et « Retour » (autres écrans) ramènent toujours à l'écran précédent ou au menu ; « Quitter » arrête aussi le chronomètre. Chaque écran en possède un : questions IA (« Retour »), corrections (« Retour Assistant IA »), discussion IA (« Retour aux requêtes »), fiches de cours (« Retour au Quiz »), bilan d'examen (« Retour au menu »), salles en ligne (« Retour » / « Quitter la salle »), partie multijoueur (« Quitter la partie »). L'icône de réglages en haut à droite du menu principal ouvre les paramètres.\n\n"
            "[b]Activités & Casse-Tête :[/b]\n\n"
            " - [i]Niveaux d'Activités :[/i] Les 16 activités (Calcul Mental Éclair, Arithmétique de Base, Fractions & Proportions, Équations du 1er Degré, Puissances & Racines, Identités Remarquables, Systèmes Linéaires, Dérivation & Limites, Nombres Complexes, Calcul Intégral, Mécanique du Point, Thermodynamique Appliquée, Optique Géométrique, Électrostatique Avancée, Théorèmes Vectoriels Complexes, Physique Quantique 101) se débloquent avec ton grade. Une activité verrouillée affiche le grade requis ; touche-la pour le voir.\n\n"
            " - [i]Sujets Casse-Tête :[/i] Choisis « Paradoxes Mathématiques », « Énigmes Algébriques » ou « Défis Géométriques Poussés ».\n\n"
            " - [i]Déroulement :[/i] Chaque session compte 5 questions à 4 propositions. Touche une proposition : la correction (vert / rouge) et la démonstration s'affichent, puis « Question suivante » (ou « Voir le bilan » à la dernière). Le bilan montre ton score sur 5 et la correction détaillée ; tu peux « Rejouer » ou revenir. La difficulté monte avec ton grade. Il n'y a pas de chrono dans ces modules et ils ne modifient pas tes PR.\n\n"
            " - [i]Retour :[/i] « Retour aux niveaux » / « Retour aux sujets » est présent à chaque question, sur le bilan et sur les écrans d'erreur ; « Revenir à l'Accueil » est en bas des menus.\n\n"
            "[b]Affichage & rendu mathématique :[/b]\n\n"
            " - [i]Partage automatique de l'espace :[/i] sur les écrans de question (Entraînement, Examen, IA, salles, multijoueur), l'énoncé et les propositions se partagent l'écran. Celui qui a besoin de plus de place la prend, celui qui en a moins la cède. Si tout est long, la police se réduit légèrement ; si c'est encore trop, chaque zone défile séparément. Après la réponse, toute la page défile pour lire la démonstration. La barre de boutons reste toujours visible en bas.\n\n"
            " - [i]Formules :[/i] partout où il y a des mathématiques (questions, propositions, corrections, fiches de cours, discussion avec l'IA, résumés multijoueur, détails des salles, activités et casse-tête), elles s'affichent en vrai rendu : fractions, racines, puissances, intégrales, vecteurs, systèmes. Les maths écrites à la main (x², √x, a/b) sont converties automatiquement.\n\n"
            " - [i]Formules qui ne s'affichent pas :[/i] un avertissement orange apparaît en bas de l'écran. Vérifie que le dossier « katex » est présent dans l'application, ou active Internet.\n\n"
            "[b]Compte, Multijoueur & Classe :[/b]\n\n"
            " - [i]Compte :[/i] « Créer mon compte » (nom, île, e-mail, mot de passe) ou « J'ai déjà un compte ». Un code de vérification peut être envoyé par e-mail. Sans compte tu peux « Continuer hors-ligne » : le quiz fonctionne, mais le classement, les salles et la sauvegarde en ligne sont désactivés. Tu peux copier ton identifiant avec le bouton ID en haut, et te déconnecter dans « Mon compte ».\n\n"
            " - [i]Même téléphone (2 à 4 joueurs) :[/i] Chacun répond à son tour sur le même appareil (la question en haut, un bouton A B C D par joueur en bas : la zone des joueurs ne prend que la place nécessaire). Quand la moitié des joueurs a répondu, un compte à rebours de 15 s démarre. Un résumé corrigé et les scores s'affichent à la fin, avec Revanche et Accueil.\n\n"
            " - [i]Salle en ligne :[/i] Crée une salle (un code est généré) ou rejoins-en une avec le code. Chacun joue sur son téléphone, sans limite de joueurs ; le classement final est affiché à tous.\n\n"
            " - [i]Mode Classe :[/i] Le professeur (hôte) crée la session, lance les questions, suit qui a répondu et consulte le détail des réponses ; les élèves rejoignent avec le code du professeur.\n\n"
            " - [i]Joueurs :[/i] Recherche un joueur par identifiant ou prénom, vois qui est en ligne et consulte le classement (Top 20). Il faut Internet et avoir accepté le partage de données.\n\n"
            " - [i]Bandeau « Pas de connexion Internet » :[/i] Le bouton « Activer Internet » ouvre les réglages du téléphone. Ta progression reste enregistrée sur le téléphone et se met à jour avec ton compte quand la connexion est disponible.\n\n"
            "[b]Guide de l'Assistant IA & Menu Rapide :[/b]\n\n"
            " - [i]Étape 1 & Choix de Classe :[/i] Sélectionnez votre classe parmi les options disponibles (de la 6ème à la L1 MPC) pour adapter le niveau de difficulté.\n\n"
            " - [i]Menu Rapide (Icône Menu) :[/i] Accessible à tout moment via l'icône dédiée en haut à droite pour basculer rapidement vers l'accueil ou soumettre des requêtes libres.\n\n"
            " - [i]Requêtes & Idées Libres :[/i] Saisissez un sujet, un chapitre ou une question précise et choisissez une catégorie (Résumé du chapitre, Question, Infos sur la matière, etc.) pour interroger directement l'IA et dialoguer dans un chat interactif de suivi.\n\n"
            " - [i]Mode Examen (Simple ou Sujet Complet) :[/i] Choisissez un format d'examen personnalisé de 10 ou 20 questions avec un récapitulatif détaillé et des corrections en cas d'erreur, ou générez un sujet type contrôle officiel complet.\n\n"
            " - [i]Entraînement IA :[/i] L'IA génère une question à 4 propositions ; touche ta réponse, lis la correction puis « Question suivante » ou « Retour ». Si l'IA est indisponible, un message s'affiche avec le bouton « Retour ».\n\n"
            " - [i]Discussion de suivi :[/i] Après une requête libre, pose d'autres questions en bas de l'écran avec « Envoyer » ; la conversation défile automatiquement et les formules sont rendues.\n\n"
            "[b]Guide de l'Espace Évolution :[/b]\n\n"
            " - [i]Mon Grade, XP & Rythme :[/i] Visualisez votre score de rang (PR), votre niveau d'expérience (XP) et votre jauge de progression avec une analyse intelligente de votre rythme.\n\n"
            " - [i]Liste Officielle des Rangs :[/i] Consultez la hiérarchie complète des grades disponibles, du niveau Bronze jusqu'aux sommets.\n\n"
            " - [i]Maîtrise des Chapitres :[/i] Un suivi personnalisé sous forme de barres de progression récapitulant vos réussites notion.\n\n"
            "[b]Aide et Fiches de Cours :[/b]\n\n"
            " - [i]Fiches Cours :[/i] Accessible pendant les quiz pour afficher un résumé théorique et des rappels adaptés à votre classe.\n\n"
            " - [i]Démonstrations Algébriques :[/i] En cas d'erreur, une correction détaillée et rigoureuse vous est fournie pour comprendre immédiatement le raisonnement.\n\n"
            "[b]Astuce :[/b] Utilisez le bouton d'avis au développeur pour laisser vos remarques et votre numéro WhatsApp afin d'échanger directement !"
        )
        if self.page_aide(texte_explicatif):
            return

        contenu = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))

        with contenu.canvas.before:
            Color(0.08, 0.12, 0.18, 1)
            contenu.fond_rect = RoundedRectangle(pos=contenu.pos, size=contenu.size, radius=[dp(25)])
        contenu.bind(pos=lambda inst, val: setattr(inst.fond_rect, 'pos', val),
                     size=lambda inst, val: setattr(inst.fond_rect, 'size', val))

        scroll = ScrollView(size_hint=(1, 0.8), do_scroll_x=False)
        label = Label(
            text=texte_explicatif,
            markup=True,
            size_hint_y=None,
            halign='left',
            valign='top',
            color=(0.95, 0.95, 0.95, 1),
            font_size='15sp'
        )

        label.bind(width=lambda s, w: setattr(s, 'text_size', (w - dp(20), None)))
        label.bind(texture_size=lambda s, t: setattr(s, 'height', t[1]))
        scroll.add_widget(label)

        btn_fermer = Button(
            text="J'ai compris ",
            font_size='18sp',
            bold=True,
            halign='center',
            valign='middle',
            size_hint=(1, 0.12),
            background_color=(0, 0, 0, 0),
            color=(1, 1, 1, 1)
        )

        with btn_fermer.canvas.before:
            Color(0, 0, 0, 0.4)
            btn_fermer.ombre = RoundedRectangle(pos=(btn_fermer.x + dp(3), btn_fermer.y - dp(3)), size=btn_fermer.size, radius=[dp(22)])
            Color(0.14, 0.09, 0.32, 1)
            btn_fermer.fond = RoundedRectangle(pos=btn_fermer.pos, size=btn_fermer.size, radius=[dp(22)])

        btn_fermer.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
        btn_fermer.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        contenu.add_widget(scroll)
        contenu.add_widget(btn_fermer)

        popup_aide = Popup(
            title="",
            separator_height=0,
            content=contenu,
            size_hint=(0.92, 0.85),
            auto_dismiss=True
        )

        AndroidMathWebView.masquer_tous()
        popup_aide.bind(on_dismiss=lambda *a: AndroidMathWebView.afficher_tous())
        btn_fermer.bind(on_release=popup_aide.dismiss)
        popup_aide.open()

    def afficher_donnees_utilisateur(self, instance):
        if self.page_donnees():
            return
        self.layout_parametres.clear_widgets()
        with self.layout_parametres.canvas.before:
            Color(0, 0, 0, 0.95)
            Rectangle(size=(Window.width, Window.height), pos=(0, 0))

        lbl_titre = Label(
            text="DONNÉES ENREGISTRÉES",
            font_size='22sp',
            text_size=(1 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            bold=True,
            size_hint=(1, None),
            height=dp(50),
            pos_hint={'center_x': 0.5, 'top': 0.85}
        )
        self.layout_parametres.add_widget(lbl_titre)
        recap_texte = (
            f"Nom : {self.nom_utilisateur}\n"
            f"Identifiant : {self.identifiant_joueur}\n"
            f"Niveau : {self.niveau_utilisateur}\n"
            f"Classe : {self.classe_utilisateur}\n"
            f"Âge : {self.age_utilisateur}\n"
            f"Sexe : {self.sexe_utilisateur}"
        )

        lbl_data = Label(
            text=recap_texte,
            font_size='18sp',
            text_size=(0.8 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            size_hint=(0.8, 0.4),
            pos_hint={'center_x': 0.5, 'center_y': 0.55}
        )
        self.layout_parametres.add_widget(lbl_data)
        btn_copie_id = bouton_neon("Copier mon identifiant", cb=self.copier_identifiant, h=50)
        btn_copie_id.size_hint = (0.8, None)
        btn_copie_id.pos_hint = {'center_x': 0.5, 'top': 0.36}
        self.layout_parametres.add_widget(btn_copie_id)

        btn_retour_param = Button(
            text="« Retour",
            font_size='18sp',
            text_size=(0.8 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            size_hint=(0.8, None),
            height=dp(50),
            pos_hint={'center_x': 0.5, 'top': 0.25},
            background_color=(0, 0, 0, 0)
        )
        btn_retour_param.bind(on_press=self.ouvrir_menu_parametres)
        with btn_retour_param.canvas.before:
            Color(0.831, 0.682, 0.216, 0.9)
            btn_retour_param.ombre = RoundedRectangle(pos=(btn_retour_param.x + dp(3), btn_retour_param.y - dp(3)), size=btn_retour_param.size, radius=[dp(20)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour_param.fond = RoundedRectangle(pos=btn_retour_param.pos, size=btn_retour_param.size, radius=[dp(20)])
            btn_retour_param.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour_param.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        self.layout_parametres.add_widget(btn_retour_param)

    def afficher_a_propos(self, instance):
        self.layout_parametres.clear_widgets()

        lbl_info = Label(
            text="Math Quiz Comores\nVersion des BETA TESTEUR pour aider a ameliore laplication grace a leurs avis avant la publication officielle\nDéveloppé par Fazad Nassur\nTous droits réservés.",
            font_size='20sp',
            text_size=(0.8 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            size_hint=(0.8, None),
            height=dp(150),
            pos_hint={'center_x': 0.5, 'center_y': 0.6}
        )
        self.layout_parametres.add_widget(lbl_info)

        btn_retour_param = Button(
            text="Retour",
            font_size='18sp',
            text_size=(0.8 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            size_hint=(0.8, None),
            height=dp(50),
            pos_hint={'center_x': 0.5, 'top': 0.25},
            background_color=(0, 0, 0, 0)
        )
        btn_retour_param.bind(on_press=self.ouvrir_menu_parametres)
        with btn_retour_param.canvas.before:
            Color(0.831, 0.682, 0.216, 0.9)
            btn_retour_param.ombre = RoundedRectangle(pos=(btn_retour_param.x + dp(3), btn_retour_param.y - dp(3)), size=btn_retour_param.size, radius=[dp(20)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour_param.fond = RoundedRectangle(pos=btn_retour_param.pos, size=btn_retour_param.size, radius=[dp(20)])
            btn_retour_param.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour_param.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        self.layout_parametres.add_widget(btn_retour_param)

    def afficher_formulaire_modification_infos(self, instance):
        self.fermer_menu_parametres(None)
        if self.page_modifier_infos():
            return
        self.interaction_layout.clear_widgets()
        self.scroll_texte.size_hint_y = 0.15
        self.scroll_interaction.size_hint_y = 0.85

        self.info_label.text = "Modifier vos informations"
        self.question_label.text = "Saisissez vos nouvelles informations ci-dessous :"

        self.liste_niveaux_valides = ["CP", "CE1", "CE2", "CM1", "CM2", "1ère année", "2ème année", "3ème année", "6ème", "5ème", "4ème", "3ème", "2nde", "1ère", "Terminale"]
        self.liste_classes_valides = ["Primaire", "MPC", "Collège", "Lycée"]

        self.input_nom = TextInput(text=str(getattr(self, 'nom_utilisateur', '')), hint_text="Nom d'utilisateur", size_hint_y=None, height=dp(50), background_color=(0.14, 0.09, 0.32, 1), multiline=False)

        self.input_niveau = TextInput(text=str(getattr(self, 'niveau_utilisateur', '')), hint_text="Classe(ex: 1ère année)", size_hint_y=None, height=dp(50), background_color=(0.14, 0.09, 0.32, 1), multiline=False)
        self.suggestions_niveau_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50))

        self.input_classe = TextInput(text=str(getattr(self, 'classe_utilisateur', '')), hint_text="Niveau(ex: MPC)", size_hint_y=None, background_color=(0.14, 0.09, 0.32, 1), height=dp(50), multiline=False)
        self.suggestions_classe_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50))

        self.input_age = TextInput(text=str(getattr(self, 'age_utilisateur', '')), hint_text="Âge", size_hint_y=None, background_color=(0.14, 0.09, 0.32, 1), height=dp(50), multiline=False)
        self.input_sexe = TextInput(text=str(getattr(self, 'sexe_utilisateur', '')), hint_text="Sexe", size_hint_y=None, background_color=(0.14, 0.09, 0.32, 1), height=dp(50), multiline=False)

        btn_sauvegarder = Button(text="Enregistrer les modifications", font_size='18sp', text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', bold=True, size_hint_y=None, height=dp(50), background_color=(0, 0, 0, 0))
        btn_sauvegarder.bind(on_press=self.sauvegarder_nouvelles_infos)
        with btn_sauvegarder.canvas.before:
            Color(0.75, 0.2, 0.2, 0.9)
            btn_sauvegarder.ombre = RoundedRectangle(pos=(btn_sauvegarder.x + dp(3), btn_sauvegarder.y - dp(3)), size=btn_sauvegarder.size, radius=[dp(20)])
            Color(0.2, 0.7, 0.4, 1)
            btn_sauvegarder.fond = RoundedRectangle(pos=btn_sauvegarder.pos, size=btn_sauvegarder.size, radius=[dp(20)])
            btn_sauvegarder.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_sauvegarder.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_retour_menu = Button(text="« Retour au menu principal", font_size='18sp', text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', bold=True, size_hint_y=None, height=dp(50), background_color=(0, 0, 0, 0))
        btn_retour_menu.bind(on_press=lambda x: self.afficher_menu_principal_modes())
        with btn_retour_menu.canvas.before:
            Color(0.2, 0.7, 0.4, 0.9)
            btn_retour_menu.ombre = RoundedRectangle(pos=(btn_retour_menu.x + dp(3), btn_retour_menu.y - dp(3)), size=btn_retour_menu.size, radius=[dp(20)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour_menu.fond = RoundedRectangle(pos=btn_retour_menu.pos, size=btn_retour_menu.size, radius=[dp(20)])
            btn_retour_menu.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour_menu.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        self.interaction_layout.add_widget(self.input_nom)

        self.interaction_layout.add_widget(self.suggestions_niveau_layout)
        self.interaction_layout.add_widget(self.input_niveau)

        self.interaction_layout.add_widget(self.suggestions_classe_layout)
        self.interaction_layout.add_widget(self.input_classe)

        self.interaction_layout.add_widget(self.input_age)
        self.interaction_layout.add_widget(self.input_sexe)
        self.interaction_layout.add_widget(btn_sauvegarder)
        self.interaction_layout.add_widget(btn_retour_menu)

        self.input_niveau.bind(text=self.mettre_a_jour_suggestions_niveau)
        self.input_classe.bind(text=self.mettre_a_jour_suggestions_classe)

    def mettre_a_jour_suggestions_niveau(self, instance, valeur):
        self.suggestions_niveau_layout.clear_widgets()
        saisie = valeur.strip().lower()
        if not saisie:
            return
        for item in self.liste_niveaux_valides:
            if saisie in item.lower():
                btn = Button(text=f"Choisir : {item}", size_hint_x=None, width=dp(150), background_color=(0, 0, 0, 0))
                btn.bind(on_release=lambda b, choix=item: self.selectionner_niveau(choix))
                self.suggestions_niveau_layout.add_widget(btn)
                with btn.canvas.before:
                    Color(0, 0, 0, 0.3)
                    btn.ombre = RoundedRectangle(pos=(btn.x + dp(3), btn.y - dp(3)), size=btn.size, radius=[dp(20)])
                    Color(0.3, 0.2, 0.6, 1)
                    btn.fond = RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(20)])
                    btn.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
                    btn.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

    def selectionner_niveau(self, choix):
        self.input_niveau.text = choix
        self.suggestions_niveau_layout.clear_widgets()

    def mettre_a_jour_suggestions_classe(self, instance, valeur):
        self.suggestions_classe_layout.clear_widgets()
        saisie = valeur.strip().lower()
        if not saisie:
            return
        for item in self.liste_classes_valides:
            if saisie in item.lower():
                btn = Button(text=f"Choisir : {item}", size_hint_x=None, width=dp(150), background_color=(0, 0, 0, 0))
                btn.bind(on_release=lambda b, choix=item: self.selectionner_classe(choix))
                with btn.canvas.before:
                    Color(0, 0, 0, 0.3)
                    btn.ombre = RoundedRectangle(pos=(btn.x + dp(3), btn.y - dp(3)), size=btn.size, radius=[dp(20)])
                    Color(0.3, 0.2, 0.6, 1)
                    btn.fond = RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(20)])
                    btn.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
                    btn.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
                self.suggestions_classe_layout.add_widget(btn)

    def selectionner_classe(self, choix):
        self.input_classe.text = choix
        self.suggestions_classe_layout.clear_widgets()

    def sauvegarder_nouvelles_infos(self, instance):
        niveau_saisi = self.input_niveau.text.strip()
        classe_saisie = self.input_classe.text.strip()

        if niveau_saisi not in self.liste_niveaux_valides:
            self.question_label.text = "Erreur : Veuillez sélectionner un niveau valide parmi les propositions. Ou verifier si vous avez tout remplie "
            return

        if classe_saisie not in self.liste_classes_valides:
            self.question_label.text = "Erreur : Veuillez sélectionner une classe valide parmi les propositions et assurez vous que les cases classe et niveau son  saisie."
            return

        self.nom_utilisateur = self.input_nom.text
        self.niveau_utilisateur = niveau_saisi
        self.classe_utilisateur = classe_saisie
        self.age_utilisateur = self.input_age.text
        self.sexe_utilisateur = self.input_sexe.text

        self.question_label.text = "Modifications enregistrées avec succès !"
        self.sauvegarder_donnees_locales()

    def jouer_musique_fade_in(self, chemin_fichier):
        if not getattr(self, 'musique_active', True):
            return

        if self.sound:
            self.sound.stop()
            self.sound.unload()

        self.sound = SoundLoader.load(chemin_fichier)

        if self.sound:
            self.sound.volume = 0
            self.sound.play()
            Clock.schedule_interval(self.augmenter_volume, 0.2)
            print(f"Lecture en cours (Spéciale) : {os.path.basename(chemin_fichier)}")

    def augmenter_volume(self, dt):
        volume_max = getattr(self, 'volume_musique', 0.5)
        if self.sound and self.sound.volume < volume_max:
            self.sound.volume = min(volume_max, self.sound.volume + 0.1)
        else:
            return False

    def initialiser_playlist_question(self):
        dossier_q = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'musiques', 'question')
        if not os.path.exists(dossier_q):
            self.playlist_question = []
            return

        self.playlist_question = sorted([
            os.path.join(dossier_q, f) for f in os.listdir(dossier_q)
            if f.endswith('.ogg') and os.path.isfile(os.path.join(dossier_q, f))
        ])
        self.index_playlist_q = 0
        if self.playlist_question:
            self.jouer_prochaine_musique_question()

    def jouer_prochaine_musique_question(self):
        if not self.playlist_question or not getattr(self, 'musique_active', True):
            return

        morceau = self.playlist_question[self.index_playlist_q]

        if self.sound:
            self.sound.stop()
            self.sound.unload()

        self.sound = SoundLoader.load(morceau)
        if self.sound:
            self.sound.volume = 0
            self.sound.play()
            Clock.schedule_interval(self.augmenter_volume, 0.2)
            print(f"Lecture en cours (Question) : {os.path.basename(morceau)}")

        self.index_playlist_q = (self.index_playlist_q + 1) % len(self.playlist_question)

    def verifier_fin_musique_question(self, dt):
        if self.sound and self.sound.state == 'stop':
            if hasattr(self, 'playlist_question') and self.playlist_question and getattr(self, 'musique_active', True):
                self.jouer_prochaine_musique_question()

    def _update_text_size(self, instance, value):
        instance.text_size = value

    def _lier_retour_isole(self, callback):
        ancien = getattr(self, '_cb_retour_isole', None)
        if ancien:
            self.btn_retour_isole.unbind(on_press=ancien)
        self._cb_retour_isole = callback
        self.btn_retour_isole.bind(on_press=callback)

    def nettoyer_boutons_bas(self):
        self._disposition_standard()
        if self.btn_menu_persistant in self.main_layout.children:
            self.main_layout.remove_widget(self.btn_menu_persistant)
        if self.btn_retour_isole in self.main_layout.children:
            self.main_layout.remove_widget(self.btn_retour_isole)

    # ---- partage automatique de l'espace -----------------------------------------------------
    def _disposition_question(self):
        """Écran de quiz : l'en-tête garde sa place, la page (énoncé + propositions) prend TOUT l'espace restant
        et la barre de boutons reste en bas. Aucun espace n'est gaspillé par une zone de texte vide."""
        self._mode_question = True
        if self.question_label.parent is not self.scroll_texte:
            self.scroll_texte.clear_widgets()
            if self.question_label.parent:
                self.question_label.parent.remove_widget(self.question_label)
            self.scroll_texte.add_widget(self.question_label)
        self.scroll_texte.size_hint_y = None
        self.scroll_texte.height = 0
        self.scroll_texte.opacity = 0
        self.scroll_interaction.size_hint_y = 1
        self.scroll_interaction.do_scroll_y = False
        self.interaction_layout.size_hint_y = None
        self.scroll_interaction.unbind(height=self._maj_hauteur_interaction)
        self.scroll_interaction.bind(height=self._maj_hauteur_interaction)
        self.interaction_layout.height = max(dp(100), self.scroll_interaction.height)

    def _maj_hauteur_interaction(self, instance, hauteur):
        if self._mode_question:
            self.interaction_layout.height = max(dp(100), hauteur)

    def _disposition_standard(self):
        """Quitte la disposition plein écran du quiz (appelé par tous les écrans de menu)."""
        if not self._mode_question:
            return
        self._mode_question = False
        self.scroll_interaction.unbind(height=self._maj_hauteur_interaction)
        self.scroll_interaction.do_scroll_y = True
        self.scroll_texte.opacity = 1
        self.scroll_texte.size_hint_y = 0.32
        self.scroll_interaction.size_hint_y = 0.68
        self.interaction_layout.height = dp(500)

    def _barre_boutons(self, boutons, font='16sp'):
        """Barre de boutons de bas d'écran : boutons = [(texte, couleur, callback_sans_argument), ...] ; chacun prend la même largeur."""
        barre = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(50), spacing=dp(10))
        for texte, couleur, cb in boutons:
            b = Button(text=texte, halign='center', valign='middle', background_color=couleur, font_size=font, bold=True)
            b.bind(on_press=lambda x, c=cb: c())
            barre.add_widget(b)
        return barre

    def _page_math(self, titre, cartes, boutons, defiler_bas=False):
        """Page de lecture plein écran (rendu mathématique KaTeX) + barre de boutons en bas. L'espace est partagé automatiquement :
        la page prend tout ce que la barre de boutons ne prend pas."""
        self.question_label.text = ""
        self.interaction_layout.clear_widgets()
        self._disposition_question()
        zone = BoxLayout(orientation='vertical', size_hint=(1, 1), spacing=dp(6))
        web = AndroidMathWebView(size_hint=(1, 1))
        web.set_document(titre, cartes, defiler_bas=defiler_bas)
        zone.add_widget(web)
        zone.add_widget(self._barre_boutons(boutons))
        self.interaction_layout.add_widget(zone)
        return web

    def _construire_zone_quiz(self, q, titre, cb_choix, avec_explication=False, boutons=None):
        """Page KaTeX (énoncé + propositions cliquables) + barre de boutons (par défaut Quitter / Fiches Cours)."""
        L = self.interaction_layout
        L.clear_widgets()
        zone = BoxLayout(orientation='vertical', size_hint=(1, 1), spacing=dp(6))
        web = AndroidMathWebView(size_hint=(1, 1))
        web.set_question(q, titre_tete=titre, avec_explication=avec_explication, cliquable=True, on_choix=cb_choix)
        zone.add_widget(web)
        if boutons is None:
            boutons = [("« Quitter", (0.75, 0.2, 0.2, 1), lambda: self.quitter_action(None)),
                       ("Fiches Cours", (0.3, 0.2, 0.6, 1), lambda: self.afficher_formulaire_cours(None))]
        barre = self._barre_boutons(boutons, font='18sp')
        zone.add_widget(barre)
        L.add_widget(zone)
        self.web_quiz, self.barre_quiz = web, barre

    def action_retour_menu_persistant(self, instance):
        self.nettoyer_boutons_bas()
        self.scroll_texte.size_hint_y = 0.32
        self.scroll_interaction.size_hint_y = 0.68
        self.scroll_texte.clear_widgets()
        self.scroll_texte.add_widget(self.question_label)
        self.afficher_menu_principal_modes()

    def determiner_rang_et_details(self):
        rp_restant = self.points_de_rang
        index_rang = 0
        seuil_actuel = 10.0

        for i in range(len(self.LISTE_RANGS)):
            index_rang = i
            palier_majeur = i // 5
            seuil_actuel = 10.0 * (1.0 + (palier_majeur * 0.05))
            seuil_arrondi = max(1, int(round(seuil_actuel)))

            if rp_restant < seuil_arrondi:
                break
            else:
                rp_restant -= seuil_arrondi
                if i == len(self.LISTE_RANGS) - 1:
                    rp_restant = seuil_arrondi
                    break

        palier_majeur_actuel = index_rang // 5
        seuil_suivant = max(1, int(round(10.0 * (1.0 + (palier_majeur_actuel * 0.05)))))

        return self.LISTE_RANGS[index_rang], int(rp_restant), seuil_suivant, index_rang

    def obtenir_rang_actuel(self):
        rang, _, _, _ = self.determiner_rang_et_details()
        return rang

    def sauvegarder_donnees_locales(self):
        data = {
            "nom_mascotte": self.nom_mascotte,
            "niveau_mascotte": self.niveau_mascotte,
            "identifiant_joueur": getattr(self, 'identifiant_joueur', ""),
            "xp_mascotte": self.xp_mascotte,
            "nom_utilisateur": self.nom_utilisateur,
            "classe_utilisateur": self.classe_utilisateur,
            "niveau_utilisateur": self.niveau_utilisateur,
            "age_utilisateur": self.age_utilisateur,
            "sexe_utilisateur": self.sexe_utilisateur,
            "score": self.score,
            "combo": self.combo,
            "niveau_actuel": self.niveau_actuel,
            "classe_actuelle": self.classe_actuelle,
            "mode_jeu": self.mode_jeu,
            "pile_chapitres_courants": self.pile_chapitres_courants,
            "examen_questions": self.examen_questions,
            "examen_index_actuel": self.examen_index_actuel,
            "temps_examen_restant": self.temps_examen_restant,
            "stats_chapitres": self.stats_chapitres,
            "xp": self.xp,
            "niveau_profil": self.niveau_profil,
            "points_de_rang": self.points_de_rang,
            "historique_scores": self.historique_scores,
            "file_attente_avis": self.file_attente_avis,
            "jeton_compte": getattr(self, 'jeton_compte', ""),
            "ile_utilisateur": getattr(self, 'ile_utilisateur', ""),
            "email_utilisateur": getattr(self, 'email_utilisateur', ""),
            "compte_hors_ligne": getattr(self, 'compte_hors_ligne', False)
        }
        data.update(self.locky_vers_dict())
        try:
            with open(self.nom_fichier_sauvegarde, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except Exception:
            pass

    def charger_donnees_locales(self):
        if os.path.exists(self.nom_fichier_sauvegarde):
            try:
                with open(self.nom_fichier_sauvegarde, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.nom_utilisateur = data.get("nom_utilisateur", "")
                self.nom_mascotte = data.get("nom_mascotte", "Locky")
                self.niveau_mascotte = data.get("niveau_mascotte", 1)
                self.xp_mascotte = data.get("xp_mascotte", 0)
                self.niveau_utilisateur = data.get("niveau_utilisateur", "")
                self.classe_utilisateur = data.get("classe_utilisateur", "")
                self.sexe_utilisateur = data.get("sexe_utilisateur", "")
                self.age_utilisateur = data.get("age_utilisateur", "")
                self.score = data.get("score", 0)
                self.combo = data.get("combo", 0)
                self.niveau_actuel = data.get("niveau_actuel", "")
                self.classe_actuelle = data.get("classe_actuelle", "")
                self.mode_jeu = data.get("mode_jeu", "")
                self.pile_chapitres_courants = data.get("pile_chapitres_courants", [])
                self.examen_questions = data.get("examen_questions", [])
                self.examen_index_actuel = data.get("examen_index_actuel", 0)
                self.temps_examen_restant = data.get("temps_examen_restant", 300)
                self.xp = data.get("xp", 0)
                self.niveau_profil = data.get("niveau_profil", 1)
                self.points_de_rang = data.get("points_de_rang", 0)
                self.historique_scores = data.get("historique_scores", [])
                self.identifiant_joueur = data.get("identifiant_joueur", "")
                if not self.identifiant_joueur:
                    self.identifiant_joueur = "id" + "".join([str(random.randint(0, 9)) for _ in range(6)])
                self.file_attente_avis = data.get("file_attente_avis", [])
                self.jeton_compte = data.get("jeton_compte", "")
                self.ile_utilisateur = data.get("ile_utilisateur", "")
                self.email_utilisateur = data.get("email_utilisateur", "")
                self.compte_hors_ligne = data.get("compte_hors_ligne", False)
                self.locky_depuis_dict(data)
                saved_stats = data.get("stats_chapitres", {})
                for k, v in saved_stats.items():
                    if k in self.stats_chapitres:
                        self.stats_chapitres[k] = v
            except Exception:
                pass

    def demander_nom_utilisateur_hors_ligne(self):
        self.nettoyer_boutons_bas()
        self.interaction_layout.clear_widgets()
        self.scroll_texte.size_hint_y = 0.32
        self.scroll_interaction.size_hint_y = 0.68

        self.info_label.text = f"Créateur : {self.nom_developpeur}"
        self.question_label.text = (
            "Bienvenue sur Math Quiz Comores\n\n"
            f"Développé par : {self.nom_developpeur}\n\n"
            "Entre ton prénom pour t'enregistrer :"
        )
        self.input_nom = TextInput(
            hint_text="Ton prénom ici...",
            multiline=False,
            size_hint_y=None,
            height=dp(80),
            font_size="22sp",
            background_color=(1, 1, 1, 0)
        )
        with self.input_nom.canvas.before:
            Color(0, 0, 0, 0.3)
            self.input_nom.ombre = RoundedRectangle(pos=(self.input_nom.x + dp(17), self.input_nom.y - dp(17)), size=self.input_nom.size, radius=[dp(27)])
            Color(1, 1, 1, 0.5)
            self.input_nom.fond = RoundedRectangle(pos=self.input_nom.pos, size=self.input_nom.size, radius=[dp(27)])
            self.input_nom.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            self.input_nom.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_valider_nom = Button(
            text="S'enregistrer et continuer",
            size_hint_y=None,
            height=dp(50),
            font_size="20sp",
            background_color=(0, 0, 0, 0)
        )
        btn_valider_nom.bind(on_press=self.sauvegarder_nouveau_nom)
        with btn_valider_nom.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_valider_nom.ombre = RoundedRectangle(pos=(btn_valider_nom.x + dp(17), btn_valider_nom.y - dp(17)), size=btn_valider_nom.size, radius=[dp(27)])
            Color(0.2, 0.7, 0.4, 1)
            btn_valider_nom.fond = RoundedRectangle(pos=btn_valider_nom.pos, size=btn_valider_nom.size, radius=[dp(27)])
            btn_valider_nom.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_valider_nom.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        self.interaction_layout.add_widget(self.input_nom)
        self.interaction_layout.add_widget(btn_valider_nom)
        self.interaction_layout.add_widget(bouton_neon("« Retour", (0.8, 0.14, 0.24, 1), self.afficher_accueil_compte,
                                                       h=48, neon=(0.8, 0.14, 0.24, 1)))

    def sauvegarder_nouveau_nom(self, instance):
        if not hasattr(self, "input_nom"):
            print("ERREUR : input_nom n'existe pas")
            return
        nom_saisi = self.input_nom.text.strip()
        if not nom_saisi:
            self.question_label.text = "Veuillez entrer votre prénom."
            return

        self.nom_utilisateur = nom_saisi
        self.compte_hors_ligne = True       # profil local sans compte : aucune fonction en ligne

        if not getattr(self, 'identifiant_joueur', ''):
            chiffres_uniques = "".join([str(random.randint(0, 9)) for _ in range(6)])
            self.identifiant_joueur = f"id{chiffres_uniques}"

        self.sauvegarder_donnees_locales()
        self.afficher_popup_succes_identifiant(self.identifiant_joueur)

    def afficher_popup_succes_identifiant(self, identifiant_cree):
        """Écran (et non plus un popup) : l'identifiant s'affiche, « Continuer » ouvre le menu."""
        if self.page_identifiant(identifiant_cree):
            return
        self._ecran("Compte prêt", "", 0.08)
        L = self.interaction_layout
        L.add_widget(etiquette(f"Félicitations {self.nom_utilisateur} !", taille="22sp", gras=True, couleur=(0.2, 0.9, 0.5, 1)))
        L.add_widget(etiquette("Ton identifiant unique et permanent est :", taille="16sp"))
        L.add_widget(etiquette(str(identifiant_cree), taille="32sp", gras=True, couleur=(1, 0.84, 0, 1)))
        L.add_widget(etiquette("Note-le bien : avec ton mot de passe, il te permet de retrouver ton compte sur un autre téléphone.",
                               taille="14sp", couleur=(0.75, 0.78, 0.95, 1)))
        L.add_widget(bouton_neon("Copier mon identifiant", (0.12, 0.08, 0.26, 1), self.copier_identifiant, h=52))
        L.add_widget(bouton_neon("Continuer", (0.13, 0.80, 0.42, 1), self.afficher_menu_principal_modes, h=58, font="19sp",
                                 neon=(0.13, 0.80, 0.42, 1)))
        self._fixer_hauteur()

    def afficher_menu_principal_modes(self):
        self._defi_actif = False
        self._multi_actif = False
        self.locky_signal("menu")
        self._arreter_poll_salon()
        self.salon = None
        if self.question_label.parent is not self.scroll_texte:
            if self.question_label.parent:
                self.question_label.parent.remove_widget(self.question_label)
            self.scroll_texte.clear_widgets()
            self.scroll_texte.add_widget(self.question_label)

        if getattr(self, 'btn_menu_ia', None) is not None and self.btn_menu_ia.parent:
            self.btn_menu_ia.parent.remove_widget(self.btn_menu_ia)

        if self.btn_parametres not in self.info_layout.children:
            if self.btn_parametres.parent:
                self.btn_parametres.parent.remove_widget(self.btn_parametres)
            self.info_layout.add_widget(self.btn_parametres)

        self.arreter_chrono()
        self.nettoyer_boutons_bas()
        self.scroll_texte.size_hint_y = 0.32
        self.scroll_interaction.size_hint_y = 0.68
        self.chrono_label.text = ""
        self.interaction_layout.clear_widgets()

        rang_actuel = self.obtenir_rang_actuel()
        self.info_label.text = f"{self.nom_utilisateur}    LV:{self.niveau_profil}\n{rang_actuel}  XP:{self.xp}  RP:{self.points_de_rang}"
        self.question_label.text = f" Bienvenue sur Math Quiz, cher\n{self.nom_utilisateur}\n\nSélectionne une activité pour commencer :"
        if self.page_accueil():                      # page d'accueil plein écran ; sinon on garde les boutons ci-dessous
            return

        layout_l1 = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(50), spacing=dp(10))

        btn_entrainement = Button(text=" Entraînement ", font_size='22sp', text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', bold=True, background_color=(0, 0, 0, 0), size_hint=(1, None), height=dp(50))
        btn_entrainement.bind(on_press=lambda x: self.selectionner_mode("Entraînement"))
        with btn_entrainement.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_entrainement.ombre = RoundedRectangle(pos=(btn_entrainement.x + dp(17), btn_entrainement.y - dp(17)), size=btn_entrainement.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_entrainement.fond = RoundedRectangle(pos=btn_entrainement.pos, size=btn_entrainement.size, radius=[dp(27)])
            btn_entrainement.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_entrainement.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        layout_l1.add_widget(btn_entrainement)

        btn_examen = Button(text="Examen Blanc ", font_size='22sp', text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', bold=True, background_color=(0, 0, 0, 0), size_hint_y=None, height=dp(50))
        btn_examen.bind(on_press=lambda x: self.selectionner_mode("Examen"))
        with btn_examen.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_examen.ombre = RoundedRectangle(pos=(btn_examen.x + dp(17), btn_examen.y - dp(17)), size=btn_examen.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_examen.fond = RoundedRectangle(pos=btn_examen.pos, size=btn_examen.size, radius=[dp(27)])
            btn_examen.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_examen.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        layout_l1.add_widget(btn_examen)

        self.interaction_layout.add_widget(layout_l1)

        layout_l2 = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(50), spacing=dp(10))

        btn_jouer_4 = Button(text="Multijoueur & Classe", font_size='22sp', bold=True, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', background_color=(0, 0, 0, 0))
        btn_jouer_4.bind(on_press=self.afficher_hub_multijoueur)
        with btn_jouer_4.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_jouer_4.ombre = RoundedRectangle(pos=(btn_jouer_4.x + dp(17), btn_jouer_4.y - dp(17)), size=btn_jouer_4.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_jouer_4.fond = RoundedRectangle(pos=btn_jouer_4.pos, size=btn_jouer_4.size, radius=[dp(27)])
            btn_jouer_4.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_jouer_4.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        layout_l2.add_widget(btn_jouer_4)

        btn_stats = Button(text=" Salle des Rangs\n & Statistiques", font_size='22sp', text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', bold=True, background_color=(0, 0, 0, 0), size_hint_y=None, height=dp(50))
        btn_stats.bind(on_press=self.afficher_sous_menu_evolution)
        with btn_stats.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_stats.ombre = RoundedRectangle(pos=(btn_stats.x + dp(17), btn_stats.y - dp(17)), size=btn_stats.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_stats.fond = RoundedRectangle(pos=btn_stats.pos, size=btn_stats.size, radius=[dp(27)])
            btn_stats.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_stats.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        layout_l2.add_widget(btn_stats)
        self.interaction_layout.add_widget(layout_l2)

        btn_avis_general = Button(text=" Avis au Développeur", font_size='22sp', text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', bold=True, background_color=(0, 0, 0, 0), size_hint=(1, None), height=dp(50))
        btn_avis_general.bind(on_press=self.afficher_interface_avis_general)
        with btn_avis_general.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_avis_general.ombre = RoundedRectangle(pos=(btn_avis_general.x + dp(17), btn_avis_general.y - dp(17)), size=btn_avis_general.size, radius=[dp(27)])
            Color(0.831, 0.682, 0.216, 1)
            btn_avis_general.fond = RoundedRectangle(pos=btn_avis_general.pos, size=btn_avis_general.size, radius=[dp(27)])
            btn_avis_general.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_avis_general.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        self.interaction_layout.add_widget(btn_avis_general)

        layout_l3 = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(50), spacing=dp(10))

        btn_niveaux_activites = Button(text="Niveaux d'Activités", font_size='22sp', bold=True, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', background_color=(0, 0, 0, 0))
        btn_niveaux_activites.bind(on_press=self.afficher_sous_menu_niveaux_activites)
        with btn_niveaux_activites.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_niveaux_activites.ombre = RoundedRectangle(pos=(btn_niveaux_activites.x + dp(17), btn_niveaux_activites.y - dp(17)), size=btn_niveaux_activites.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_niveaux_activites.fond = RoundedRectangle(pos=btn_niveaux_activites.pos, size=btn_niveaux_activites.size, radius=[dp(27)])
            btn_niveaux_activites.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_niveaux_activites.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        layout_l3.add_widget(btn_niveaux_activites)

        btn_sujets = Button(text="Sujets Casse-Tête", font_size='22sp', bold=True, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', background_color=(0, 0, 0, 0))
        btn_sujets.bind(on_press=self.afficher_sous_menu_sujets_casse_tete)
        with btn_sujets.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_sujets.ombre = RoundedRectangle(pos=(btn_sujets.x + dp(17), btn_sujets.y - dp(17)), size=btn_sujets.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_sujets.fond = RoundedRectangle(pos=btn_sujets.pos, size=btn_sujets.size, radius=[dp(27)])
            btn_sujets.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_sujets.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        layout_l3.add_widget(btn_sujets)
        self.interaction_layout.add_widget(layout_l3)

        layout_l4 = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(50), spacing=dp(10))

        btn_ia = Button(text='Lancer l\'IA (en ligne) ', font_size='22sp', height=dp(50), bold=True, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', size_hint=(1, None), background_color=(0, 0, 0, 0))
        with btn_ia.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_ia.ombre = RoundedRectangle(pos=(btn_ia.x + dp(12), btn_ia.y - dp(12)), size=btn_ia.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_ia.fond = RoundedRectangle(pos=btn_ia.pos, size=btn_ia.size, radius=[dp(27)])
            btn_ia.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_ia.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        layout_l4.add_widget(btn_ia)
        btn_ia.bind(on_press=self.afficher_menu_ia_parametres)

        btn = Button(text='Joueurs & Stats en ligne', font_size='22sp', text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', bold=True, background_color=(0, 0, 0, 0))
        with btn.canvas.before:
            Color(0, 0, 0, 0.3)
            btn.ombre = RoundedRectangle(pos=(btn.x + dp(12), btn.y - dp(12)), size=btn.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn.fond = RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(27)])
            btn.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        btn.bind(on_press=self.afficher_module_joueurs)
        layout_l4.add_widget(btn)
        self.interaction_layout.add_widget(layout_l4)

        btn_autres = Button(text='Mode Classe (Professeur / Élève)', font_size='22sp', bold=True, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', size_hint=(1, None), height=dp(50), background_color=(0, 0, 0, 0))
        with btn_autres.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_autres.ombre = RoundedRectangle(pos=(btn_autres.x + dp(12), btn_autres.y - dp(12)), size=btn_autres.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_autres.fond = RoundedRectangle(pos=btn_autres.pos, size=btn_autres.size, radius=[dp(27)])
            btn_autres.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_autres.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        btn_autres.bind(on_press=self.afficher_hub_multijoueur)
        self.interaction_layout.add_widget(btn_autres)

    def obtenir_index_palier_requis(self, nom_activite):
        if self.btn_parametres in self.info_layout.children:
            self.info_layout.remove_widget(self.btn_parametres)

        seuils_rangs = {
            "Calcul Mental Éclair": "Bronze I ",
            "Arithmétique de Base": "Bronze III ",
            "Fractions & Proportions": "Argent I ",
            "Équations du 1er Degré": "Argent III ",
            "Puissances & Racines": "Or I ",
            "Identités Remarquables": "Or III ",
            "Systèmes Linéaires": "Platine I ",
            "Dérivation & Limites": "Platine III ",
            "Nombres Complexes": "Diamant I ",
            "Calcul Intégral": "Diamant III ",
            "Mécanique du Point": "Héroïque I ",
            "Thermodynamique Appliquée": "Maître I ",
            "Optique Géométrique": "Grand Maître I ",
            "Électrostatique Avancée": "Master I ",
            "Théorèmes Vectoriels Complexes": "Grand Master I ",
            "Physique Quantique 101": "Leadership "
        }
        nom_rang_requis = seuils_rangs.get(nom_activite, "Bronze I ")
        try:
            return self.LISTE_RANGS.index(nom_rang_requis)
        except ValueError:
            return 0

    def afficher_sous_menu_niveaux_activites(self, instance):
        self.locky_signal("activites")
        if self.page_activites():
            return
        self.nettoyer_boutons_bas()
        self.scroll_texte.size_hint_y = 0.16
        self.scroll_interaction.size_hint_y = 0.84
        self.interaction_layout.clear_widgets()

        self.info_label.text = "Niveaux d'Activités"
        self.question_label.text = f"Progresse pour débloquer tes 16 activités, {self.nom_utilisateur} :"

        _, _, _, index_grade_actuel = self.determiner_rang_et_details()

        liste_16_activites = [
            "Calcul Mental Éclair", "Arithmétique de Base", "Fractions & Proportions",
            "Équations du 1er Degré", "Puissances & Racines", "Identités Remarquables",
            "Systèmes Linéaires", "Dérivation & Limites", "Nombres Complexes",
            "Calcul Intégral", "Mécanique du Point", "Thermodynamique Appliquée",
            "Optique Géométrique", "Électrostatique Avancée", "Théorèmes Vectoriels Complexes",
            "Physique Quantique 101"
        ]

        hauteur_totale = (len(liste_16_activites) // 2) * dp(60)

        grille_activites = GridLayout(cols=2, spacing=dp(10), size_hint_y=None, height=hauteur_totale)

        for activite in liste_16_activites:
            index_requis = self.obtenir_index_palier_requis(activite)
            est_debloque = index_grade_actuel >= index_requis

            if est_debloque:
                btn = Button(text=f"✔ {activite}", font_size='14sp', bold=True, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', background_color=(0, 0, 0, 0), size_hint_y=None, height=dp(50))
                btn.bind(on_press=lambda x, act=activite: self.lancer_activite_niveau(act))
                with btn.canvas.before:
                    Color(0, 0, 0, 0.3)
                    btn.ombre = RoundedRectangle(pos=(btn.x + dp(17), btn.y - dp(17)), size=btn.size, radius=[dp(27)])
                    Color(0.2, 0.7, 0.4, 1)
                    btn.fond = RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(27)])
                    btn.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
                    btn.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
            else:
                nom_rang_nom = self.LISTE_RANGS[index_requis].strip()
                btn = Button(text=f" {activite}\n[Requis: {nom_rang_nom}]", font_size='12sp', bold=True, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', background_color=(0, 0, 0, 0), size_hint_y=None, height=dp(50))
                btn.bind(on_press=lambda x, r=nom_rang_nom: self.alerte_activite_verrouillee(r))
                with btn.canvas.before:
                    Color(0, 0, 0, 0.3)
                    btn.ombre = RoundedRectangle(pos=(btn.x + dp(17), btn.y - dp(17)), size=btn.size, radius=[dp(27)])
                    Color(0.14, 0.09, 0.32, 1)
                    btn.fond = RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(27)])
                    btn.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
                    btn.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

            grille_activites.add_widget(btn)

        self.interaction_layout.height = hauteur_totale + dp(120)
        self.interaction_layout.add_widget(grille_activites)

        btn_retour = Button(text="« Revenir à l'Accueil", font_size='22sp', bold=True, text_size=(1 * Window.width - dp(10), None), halign='center', valign='middle', background_color=(0, 0, 0, 0), size_hint_y=None, height=dp(50))
        btn_retour.bind(on_press=lambda x: self.afficher_menu_principal_modes())
        self.interaction_layout.add_widget(btn_retour)
        with btn_retour.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_retour.ombre = RoundedRectangle(pos=(btn_retour.x + dp(17), btn_retour.y - dp(17)), size=btn_retour.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour.fond = RoundedRectangle(pos=btn_retour.pos, size=btn_retour.size, radius=[dp(27)])
            btn_retour.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

    # ------------------------------------------------------------------------------------------
    # Modules « Niveaux d'Activités » (16) et « Sujets Casse-Tête » (3) : séries de questions à
    # rendu mathématique, avec correction immédiate, bilan final et boutons de retour partout.
    # ------------------------------------------------------------------------------------------
    NB_QUESTIONS_DEFI = 5

    def _difficulte_defi(self):
        """1 à 5 : monte avec le grade du joueur."""
        try:
            return max(1, min(5, 1 + self.determiner_rang_et_details()[3] // 10))
        except Exception:
            return 1

    def lancer_activite_niveau(self, nom_activite):
        self._demarrer_session_defi("activite", nom_activite, nom_activite,
                                    lambda: self.afficher_sous_menu_niveaux_activites(None), "« Retour aux niveaux")

    def alerte_activite_verrouillee(self, rang_requis):
        self.question_label.text = f"ACTIVITÉ VERROUILLÉE !\n\nTu dois atteindre au minimum le grade '{rang_requis}' pour débloquer cette option. Améliore ton rang !"

    def afficher_sous_menu_sujets_casse_tete(self, instance):
        self.locky_signal("casse_tete")
        if self.page_casse_tete():
            return
        if self.btn_parametres in self.info_layout.children:
            self.info_layout.remove_widget(self.btn_parametres)

        self.nettoyer_boutons_bas()
        self.scroll_texte.size_hint_y = 0.32
        self.scroll_interaction.size_hint_y = 0.68
        self.interaction_layout.clear_widgets()
        self.info_label.text = "Sujets Casse-Tête"
        self.question_label.text = f"Prépare tes neurones, {self.nom_utilisateur}. Sélectionne un défi logique :"

        btn_paradoxes = Button(text="Paradoxes Mathématiques", font_size='22sp', bold=True, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', background_color=(0, 0, 0, 0), size_hint_y=None, height=dp(50))
        btn_paradoxes.bind(on_press=lambda x: self.lancer_sujet_casse_tete("Paradoxes"))
        with btn_paradoxes.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_paradoxes.ombre = RoundedRectangle(pos=(btn_paradoxes.x + dp(17), btn_paradoxes.y - dp(17)), size=btn_paradoxes.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_paradoxes.fond = RoundedRectangle(pos=btn_paradoxes.pos, size=btn_paradoxes.size, radius=[dp(27)])
            btn_paradoxes.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_paradoxes.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_enigmes = Button(text="Énigmes Algébriques", font_size='22sp', bold=True, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', background_color=(0, 0, 0, 0), size_hint_y=None, height=dp(50))
        btn_enigmes.bind(on_press=lambda x: self.lancer_sujet_casse_tete("Énigmes"))
        with btn_enigmes.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_enigmes.ombre = RoundedRectangle(pos=(btn_enigmes.x + dp(17), btn_enigmes.y - dp(17)), size=btn_enigmes.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_enigmes.fond = RoundedRectangle(pos=btn_enigmes.pos, size=btn_enigmes.size, radius=[dp(27)])
            btn_enigmes.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_enigmes.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_geometrie = Button(text="Défis Géométriques Poussés", font_size='22sp', bold=True, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', background_color=(0, 0, 0, 0), size_hint_y=None, height=dp(50))
        btn_geometrie.bind(on_press=lambda x: self.lancer_sujet_casse_tete("Géométrie"))
        with btn_geometrie.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_geometrie.ombre = RoundedRectangle(pos=(btn_geometrie.x + dp(17), btn_geometrie.y - dp(17)), size=btn_geometrie.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_geometrie.fond = RoundedRectangle(pos=btn_geometrie.pos, size=btn_geometrie.size, radius=[dp(27)])
            btn_geometrie.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_geometrie.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_retour = Button(text="« Revenir à l'Accueil", font_size='22sp', bold=True, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', background_color=(0, 0, 0, 0), size_hint_y=None, height=dp(50))
        btn_retour.bind(on_press=lambda x: self.afficher_menu_principal_modes())
        with btn_retour.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_retour.ombre = RoundedRectangle(pos=(btn_retour.x + dp(17), btn_retour.y - dp(17)), size=btn_retour.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour.fond = RoundedRectangle(pos=btn_retour.pos, size=btn_retour.size, radius=[dp(27)])
            btn_retour.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        self.interaction_layout.add_widget(btn_paradoxes)
        self.interaction_layout.add_widget(btn_enigmes)
        self.interaction_layout.add_widget(btn_geometrie)
        self.interaction_layout.add_widget(btn_retour)

    def lancer_sujet_casse_tete(self, type_defi):
        self._demarrer_session_defi("casse_tete", type_defi, TYPES_CASSE_TETE.get(type_defi, type_defi),
                                    lambda: self.afficher_sous_menu_sujets_casse_tete(None), "« Retour aux sujets")

    def _demarrer_session_defi(self, genre, cle, titre, retour, texte_retour):
        self.arreter_chrono()
        self.chrono_label.text = ""
        if self.btn_parametres in self.info_layout.children:
            self.info_layout.remove_widget(self.btn_parametres)
        self._defi = {"genre": genre, "cle": cle, "titre": titre, "retour": retour, "texte_retour": texte_retour,
                      "index": 0, "nb": self.NB_QUESTIONS_DEFI, "score": 0, "historique": [], "q": None,
                      "difficulte": self._difficulte_defi(), "combo": 0}
        self._defi_actif = True
        self.locky_signal("defi_calcul_mental" if (cle in __import__('locky_core').ACTIVITES_SANS_CALCULATRICE
                                                   or 'mental' in str(titre).lower()) else "defi", titre=titre)
        self._question_defi()

    def _bouton_retour_defi(self, texte, cb):
        b = Button(text=texte, font_size='18sp', bold=True, size_hint_y=None, height=dp(50),
                   background_color=(0.75, 0.2, 0.2, 1))
        b.bind(on_press=lambda x: cb())
        return b

    def _question_defi(self):
        s = self._defi
        self.question_label.text = ""
        self.interaction_layout.clear_widgets()
        self._disposition_question()
        try:
            q = (generer_activite(s["cle"], s["difficulte"]) if s["genre"] == "activite"
                 else generer_casse_tete(s["cle"]))
        except Exception as e:
            self._disposition_standard()
            self.question_label.text = f"Impossible de générer ce défi pour le moment :\n{e}"
            self.interaction_layout.clear_widgets()
            self.interaction_layout.add_widget(self._bouton_retour_defi(s["texte_retour"], s["retour"]))
            return
        s["q"] = q
        self.info_label.text = f"{s['titre']}\n Question {s['index'] + 1}/{s['nb']}"
        self._construire_zone_quiz(q, f"{s['titre']} · Q{s['index'] + 1}/{s['nb']}", self._repondre_defi,
                                   avec_explication=True,
                                   boutons=[(s["texte_retour"], (0.75, 0.2, 0.2, 1), s["retour"])])

    def _repondre_defi(self, index_choisi):
        s = self._defi
        q = s["q"]
        valide = 0 <= index_choisi < len(q["options"])
        ok = (index_choisi == q["index_correct"])
        if ok:
            s["score"] += 1
        s["historique"].append({"enonce": q["enonce"], "choix": q["options"][index_choisi] if valide else "—",
                                "bonne": q["bonne_reponse"], "explication": q.get("explication", ""), "ok": ok})
        s["combo"] = s.get("combo", 0) + 1 if ok else 0
        self.locky_signal("bonne" if ok else "fausse", combo=s["combo"])
        SoundManager.play("succes" if ok else "erreur")
        self.info_label.text = f"{s['titre']}\n{'Correct !' if ok else 'Faux'}  ({s['score']}/{s['index'] + 1})"
        web = getattr(self, 'web_quiz', None)
        if web is not None:
            web.reveler(index_choisi, q["index_correct"])          # vert / rouge + démonstration, en rendu mathématique
        barre = getattr(self, 'barre_quiz', None)
        if barre is None:
            return
        barre.clear_widgets()
        derniere = (s["index"] + 1 >= s["nb"])
        b_retour = Button(text=s["texte_retour"], halign='center', valign='middle', background_color=(0.75, 0.2, 0.2, 1),
                          font_size='16sp', bold=True)
        b_retour.bind(on_press=lambda x: s["retour"]())
        b_suite = Button(text="Voir le bilan »" if derniere else "Question suivante »", halign='center', valign='middle',
                         background_color=(0.2, 0.7, 0.4, 1), font_size='16sp', bold=True)
        b_suite.bind(on_press=lambda x: self._suite_defi())
        barre.add_widget(b_retour)
        barre.add_widget(b_suite)

    def _suite_defi(self):
        s = self._defi
        s["index"] += 1
        if s["index"] < s["nb"]:
            self._question_defi()
        else:
            self._bilan_defi()

    def _bilan_defi(self):
        self._defi_actif = False
        _sd = self._defi
        self.locky_signal("bilan_defi_top" if _sd["score"] * 2 >= _sd["nb"] else "bilan_defi_bas", score=_sd["score"], nb=_sd["nb"])
        s = self._defi
        self.info_label.text = f"{s['titre']}\nScore : {s['score']}/{s['nb']}"
        cartes = [("Résultat", f"{self.nom_utilisateur} : {s['score']}/{s['nb']}", "ok" if s["score"] * 2 >= s["nb"] else "ko")]
        for i, r in enumerate(s["historique"], 1):
            corps = f"{r['enonce']}\n\nTa réponse : {r['choix']}"
            if not r["ok"]:
                corps += f"\nRéponse attendue : {r['bonne']}"
                if r["explication"]:
                    corps += f"\n\nDémonstration :\n{r['explication']}"
            cartes.append((f"Question {i} · {'Correct' if r['ok'] else 'À revoir'}", corps, "ok" if r["ok"] else "ko"))
        rejouer = lambda: self._demarrer_session_defi(s["genre"], s["cle"], s["titre"], s["retour"], s["texte_retour"])
        self._page_math(f"Bilan · {s['titre']}", cartes,
                        [(s["texte_retour"], (0.75, 0.2, 0.2, 1), s["retour"]), ("Rejouer »", (0.2, 0.7, 0.4, 1), rejouer)])

    def afficher_sous_menu_joueurs(self, instance):
        if self.page_nombre_joueurs():
            return
        if self.btn_parametres in self.info_layout.children:
            self.info_layout.remove_widget(self.btn_parametres)
        self.nettoyer_boutons_bas()
        self.scroll_texte.size_hint_y = 0.32
        self.scroll_interaction.size_hint_y = 0.68
        self.interaction_layout.clear_widgets()
        self.info_label.text = "Joue jusqu'à 4"
        self.question_label.text = "Affrontez-vous en multijoueur local sur le même appareil !\nAppuyez ci-dessous pour choisir le nombre de participants :"

        btn_ouvrir_popup = Button(
            text="Choisir le nombre de joueurs",
            font_size='22sp', bold=True,
            text_size=(1 * Window.width - dp(20), None),
            halign='center', valign='middle',
            size_hint=(1, None), height=dp(60),
            background_color=(0, 0, 0, 0)
        )
        btn_ouvrir_popup.bind(on_press=self.ouvrir_popup_nombre_joueurs)
        with btn_ouvrir_popup.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_ouvrir_popup.ombre = RoundedRectangle(pos=(btn_ouvrir_popup.x + dp(17), btn_ouvrir_popup.y - dp(17)), size=btn_ouvrir_popup.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_ouvrir_popup.fond = RoundedRectangle(pos=btn_ouvrir_popup.pos, size=btn_ouvrir_popup.size, radius=[dp(27)])
            btn_ouvrir_popup.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_ouvrir_popup.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        self.interaction_layout.add_widget(btn_ouvrir_popup)

        btn_retour = Button(text="« Revenir à l'Accueil", font_size='22sp', bold=True, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', size_hint=(1, None), height=dp(50), background_color=(0, 0, 0, 0))
        btn_retour.bind(on_press=lambda x: self.afficher_menu_principal_modes())
        self.interaction_layout.add_widget(btn_retour)
        with btn_retour.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_retour.ombre = RoundedRectangle(pos=(btn_retour.x + dp(17), btn_retour.y - dp(17)), size=btn_retour.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour.fond = RoundedRectangle(pos=btn_retour.pos, size=btn_retour.size, radius=[dp(27)])
            btn_retour.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

    def ouvrir_popup_nombre_joueurs(self, instance):
        contenu = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))

        lbl_titre = Label(
            text=" CHOISISSEZ LES PARTICIPANTS ",
            font_size='18sp', bold=True,
            color=(0.0, 0.94, 1.0, 1),
            size_hint_y=None, height=dp(40)
        )
        contenu.add_widget(lbl_titre)

        self.popup_multi = Popup(
            title="Mode Multijoueur Local",
            title_align='center',
            title_size='20sp',
            content=contenu,
            size_hint=(0.85, 0.6),
            auto_dismiss=True
        )

        couleurs_btn = [
            (0.18, 0.8, 0.44, 1), (0.95, 0.61, 0.07, 1),
            (0.11, 0.63, 0.95, 1), (0.9, 0.22, 0.27, 1)
        ]

        for nb in range(2, 5):
            btn_nb = Button(
                text=f" {nb} Joueurs",
                font_size='18sp', bold=True,
                background_color=(0, 0, 0, 0),
                size_hint=(1, None), height=dp(48)
            )
            btn_nb.bind(on_press=lambda x, n=nb: [self.popup_multi.dismiss(), self.afficher_sous_menu_config_noms(n)])

            with btn_nb.canvas.before:
                Color(*couleurs_btn[nb-2])
                btn_nb.fond_rect = RoundedRectangle(pos=btn_nb.pos, size=btn_nb.size, radius=[dp(12)])
                btn_nb.bind(pos=lambda inst, val: setattr(inst.fond_rect, 'pos', val))
                btn_nb.bind(size=lambda inst, val: setattr(inst.fond_rect, 'size', val))
            contenu.add_widget(btn_nb)

        AndroidMathWebView.masquer_tous()
        self.popup_multi.bind(on_dismiss=lambda *a: AndroidMathWebView.afficher_tous())
        self.popup_multi.open()

    def afficher_sous_menu_config_noms(self, nb_joueurs):
        self.nb_joueurs_actuel = nb_joueurs
        self.interaction_layout.clear_widgets()

        if hasattr(self, 'scroll_texte') and self.scroll_texte:
            self.scroll_texte.size_hint_y = None
            self.scroll_texte.height = 0

        conteneur_config = BoxLayout(
            orientation='vertical',
            padding=dp(12),
            spacing=dp(8),
            size_hint=(1, 1)
        )

        lbl_titre = Label(
            text=f"NOMS & CLASSE ({nb_joueurs} JOUEURS)",
            font_size='16sp', bold=True,
            color=(0.95, 0.61, 0.07, 1),
            size_hint_y=None, height=dp(30)
        )
        conteneur_config.add_widget(lbl_titre)

        scroll_inputs = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        box_inputs = BoxLayout(orientation='vertical', spacing=dp(8), size_hint_y=None)
        box_inputs.bind(minimum_height=box_inputs.setter('height'))

        self.inputs_noms = []
        couleurs_joueurs = [
            ("Joueur 1 (Vert)", (0.18, 0.8, 0.44, 1)),
            ("Joueur 2 (Orange)", (0.95, 0.61, 0.07, 1)),
            ("Joueur 3 (Bleu)", (0.11, 0.63, 0.95, 1)),
            ("Joueur 4 (Rouge)", (0.9, 0.22, 0.27, 1))
        ]

        for i in range(nb_joueurs):
            nom_def, col = couleurs_joueurs[i]
            lbl = Label(text=f"{nom_def}", bold=True, color=col, size_hint_y=None, height=dp(22))
            box_inputs.add_widget(lbl)

            inp_nom = TextInput(hint_text="Nom / Pseudo", multiline=False, size_hint_y=None, height=dp(38))
            box_inputs.add_widget(inp_nom)
            self.inputs_noms.append(inp_nom)

        lbl_classe = Label(text=" Classe commune :", bold=True, color=(0.0, 0.94, 1.0, 1), size_hint_y=None, height=dp(22))
        box_inputs.add_widget(lbl_classe)

        self.input_classe_commune = TextInput(hint_text="Ex: 3éme , Terminale...", multiline=False, size_hint_y=None, height=dp(38))
        self.input_classe_commune.bind(text=self.mettre_a_jour_suggestions_classes)
        box_inputs.add_widget(self.input_classe_commune)

        self.layout_suggestions = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(0))
        box_inputs.add_widget(self.layout_suggestions)

        # --- calculatrice : autorisée ou non pendant cette session de groupe ---
        self.btn_calc_groupe = Button(size_hint_y=None, height=dp(44), bold=True, font_size='15sp')

        def _maj_btn_calc():
            ok_ = getattr(self, 'calc_groupe_autorisee', True)
            self.btn_calc_groupe.text = "Calculatrice : AUTORISÉE" if ok_ else "Calculatrice : INTERDITE"
            self.btn_calc_groupe.background_color = (0.15, 0.6, 0.35, 1) if ok_ else (0.75, 0.2, 0.2, 1)

        def _basculer_calc(*_):
            self.calc_groupe_autorisee = not getattr(self, 'calc_groupe_autorisee', True)
            _maj_btn_calc()
        self.btn_calc_groupe.bind(on_release=_basculer_calc)
        _maj_btn_calc()
        box_inputs.add_widget(self.btn_calc_groupe)

        scroll_inputs.add_widget(box_inputs)
        conteneur_config.add_widget(scroll_inputs)

        btn_retour = Button(text=" Etape precedente", font_size='16sp', bold=True, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', size_hint=(0.7, None), height=dp(50), background_color=(0, 0, 0, 0))
        btn_retour.bind(on_press=self.afficher_sous_menu_joueurs)
        conteneur_config.add_widget(btn_retour)
        with btn_retour.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_retour.ombre = RoundedRectangle(pos=(btn_retour.x + dp(17), btn_retour.y - dp(17)), size=btn_retour.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour.fond = RoundedRectangle(pos=btn_retour.pos, size=btn_retour.size, radius=[dp(27)])
            btn_retour.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_suivant = Button(text="Étape Suivante ", font_size='16sp', bold=True, text_size=(1 * Window.width - dp(20), None), size_hint=(0.7, None), halign='center', valign='middle', height=dp(46), background_color=(0, 0, 0, 0))
        btn_suivant.bind(on_press=self.ouvrir_popup_pave_numerique_questions)
        conteneur_config.add_widget(btn_suivant)

        self.interaction_layout.add_widget(conteneur_config)

        with btn_suivant.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_suivant.ombre = RoundedRectangle(pos=(btn_suivant.x + dp(17), btn_suivant.y - dp(17)), size=btn_suivant.size, radius=[dp(27)])
            Color(0.11, 0.63, 0.95, 1)
            btn_suivant.fond = RoundedRectangle(pos=btn_suivant.pos, size=btn_suivant.size, radius=[dp(27)])
            btn_suivant.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_suivant.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

    def ouvrir_popup_pave_numerique_questions(self, instance):
        contenu = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))

        with contenu.canvas.before:
            Color(0.1, 0.13, 0.2, 1)
            contenu.bg = RoundedRectangle(pos=contenu.pos, size=contenu.size, radius=[dp(16)])
            contenu.bind(pos=lambda inst, val: setattr(inst.bg, 'pos', val))
            contenu.bind(size=lambda inst, val: setattr(inst.bg, 'size', val))

        lbl_titre = Label(
            text="Nombre de Questions",
            font_size='18sp', bold=True,
            color=(0.95, 0.75, 0.2, 1),
            size_hint_y=None, height=dp(35),
            halign='center', valign='middle'
        )
        lbl_titre.bind(size=lambda inst, val: setattr(inst, 'text_size', val))
        contenu.add_widget(lbl_titre)

        cadre_affichage = BoxLayout(size_hint=(1, None), height=dp(55), padding=dp(5))
        with cadre_affichage.canvas.before:
            Color(0.06, 0.08, 0.12, 1)
            cadre_affichage.bg = RoundedRectangle(pos=cadre_affichage.pos, size=cadre_affichage.size, radius=[dp(12)])
            cadre_affichage.bind(pos=lambda inst, val: setattr(inst.bg, 'pos', val))
            cadre_affichage.bind(size=lambda inst, val: setattr(inst.bg, 'size', val))

        self.lbl_affichage_nb = Label(
            text="5", font_size='30sp', bold=True,
            color=(0.2, 0.9, 0.5, 1),
            halign='center', valign='middle'
        )
        self.lbl_affichage_nb.bind(size=lambda inst, val: setattr(inst, 'text_size', val))
        cadre_affichage.add_widget(self.lbl_affichage_nb)
        contenu.add_widget(cadre_affichage)

        pave_grid = GridLayout(cols=3, spacing=dp(8), size_hint=(1, 1))

        def appuyer_touche(valeur):
            txt_actuel = self.lbl_affichage_nb.text
            if valeur == "C":
                self.lbl_affichage_nb.text = "0"
            elif valeur == "DEL":
                if len(txt_actuel) > 1:
                    self.lbl_affichage_nb.text = txt_actuel[:-1]
                else:
                    self.lbl_affichage_nb.text = "0"
            else:
                if txt_actuel == "0":
                    self.lbl_affichage_nb.text = valeur
                elif len(txt_actuel) < 2:
                    self.lbl_affichage_nb.text += valeur

        touches = ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'C', '0', 'DEL']
        for t in touches:
            btn_t = Button(
                text=t, font_size='20sp', bold=True,
                background_color=(0, 0, 0, 0),
                color=(1, 1, 1, 1)
            )

            with btn_t.canvas.before:
                Color(0.16, 0.22, 0.32, 1) if t not in ['C', 'DEL'] else Color(0.3, 0.15, 0.18, 1)
                btn_t.fond = RoundedRectangle(pos=btn_t.pos, size=btn_t.size, radius=[dp(10)])
                btn_t.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val))
                btn_t.bind(size=lambda inst, val: setattr(inst.fond, 'size', val))

            btn_t.bind(on_press=lambda x, key=t: appuyer_touche(key))
            pave_grid.add_widget(btn_t)

        contenu.add_widget(pave_grid)

        layout_actions = BoxLayout(
            orientation='horizontal',
            spacing=dp(10),
            size_hint=(1, None),
            height=dp(50)
        )

        btn_retour_pop = Button(
            text="« Retour",
            font_size='15sp', bold=True,
            size_hint=(0.4, 1),
            background_color=(0, 0, 0, 0),
            color=(1, 1, 1, 1)
        )
        with btn_retour_pop.canvas.before:
            Color(0.65, 0.18, 0.18, 1)
            btn_retour_pop.fond = RoundedRectangle(pos=btn_retour_pop.pos, size=btn_retour_pop.size, radius=[dp(10)])
            btn_retour_pop.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val))
            btn_retour_pop.bind(size=lambda inst, val: setattr(inst.fond, 'size', val))
        btn_retour_pop.bind(on_press=lambda x: self.popup_pave.dismiss())
        layout_actions.add_widget(btn_retour_pop)

        btn_valider = Button(
            text="Valider & Lancer ",
            font_size='15sp', bold=True,
            size_hint=(0.6, 1),
            background_color=(0, 0, 0, 0),
            color=(1, 1, 1, 1)
        )
        with btn_valider.canvas.before:
            Color(0.12, 0.7, 0.35, 1)
            btn_valider.fond = RoundedRectangle(pos=btn_valider.pos, size=btn_valider.size, radius=[dp(10)])
            btn_valider.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val))
            btn_valider.bind(size=lambda inst, val: setattr(inst.fond, 'size', val))
        btn_valider.bind(on_press=self.valider_et_lancer_multijoueur)
        layout_actions.add_widget(btn_valider)

        contenu.add_widget(layout_actions)

        self.popup_pave = Popup(
            title="",
            separator_height=0,
            content=contenu,
            size_hint=(0.88, 0.82),
            auto_dismiss=False
        )

        AndroidMathWebView.masquer_tous()
        self.popup_pave.bind(on_dismiss=lambda *a: AndroidMathWebView.afficher_tous())
        self.popup_pave.open()

    def valider_et_lancer_multijoueur(self, instance):
        try:
            val_q = int(self.lbl_affichage_nb.text)
            self.total_questions_par_joueur = val_q if val_q > 0 else 5
        except ValueError:
            self.total_questions_par_joueur = 5

        self.joueurs_data = []
        classe_commune = self.input_classe_commune.text.strip() or "L1 MPC"
        palettes_couleurs = [
            (0.12, 0.53, 0.32, 1), (0.8, 0.45, 0.05, 1),
            (0.08, 0.45, 0.7, 1), (0.7, 0.15, 0.2, 1)
        ]

        for i in range(self.nb_joueurs_actuel):
            nom = self.inputs_noms[i].text.strip() or f"Joueur {i+1}"
            self.joueurs_data.append({
                'id': i,
                'nom': nom,
                'classe': classe_commune,
                'score': 0,
                'couleur': palettes_couleurs[i],
                'a_repondu_tour': False,
                'reponse_tour': None
            })

        if hasattr(self, 'popup_pave'):
            self.popup_pave.dismiss()

        self.initialiser_partie_multijoueur()

    def mettre_a_jour_suggestions_classes(self, instance, valeur):
        self.layout_suggestions.clear_widgets()
        saisie = valeur.strip().lower()

        if not saisie:
            self.layout_suggestions.height = dp(0)
            return

        suggestions = [c for c in getattr(self, 'ordre_classes', []) if saisie in c.lower()][:3]

        if suggestions:
            self.layout_suggestions.height = dp(len(suggestions) * 30)
            for sugg in suggestions:
                btn_sugg = Button(
                    text=sugg,
                    size_hint_y=None, height=dp(28),
                    background_color=(0, 0, 0, 0),
                    color=(1, 1, 1, 1)
                )
                btn_sugg.bind(on_press=lambda x, s=sugg: self.selectionner_suggestion_classe(s))
                self.layout_suggestions.add_widget(btn_sugg)
                with btn_sugg.canvas.before:
                    Color(0, 0, 0, 0.3)
                    btn_sugg.ombre = RoundedRectangle(pos=(btn_sugg.x + dp(17), btn_sugg.y - dp(17)), size=btn_sugg.size, radius=[dp(27)])
                    Color(0.11, 0.24, 0.42, 1)
                    btn_sugg.fond = RoundedRectangle(pos=btn_sugg.pos, size=btn_sugg.size, radius=[dp(27)])
                    btn_sugg.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
                    btn_sugg.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        else:
            self.layout_suggestions.height = dp(0)

    def selectionner_suggestion_classe(self, nom_classe):
        self.input_classe_commune.text = nom_classe
        self.layout_suggestions.clear_widgets()
        self.layout_suggestions.height = dp(0)

    def choisir_chapitre_aleatoire(self, classe):
        if hasattr(self, 'progression_officielle') and classe in self.progression_officielle:
            liste_chapitres = self.progression_officielle[classe]
            if liste_chapitres:
                return random.choice(liste_chapitres)
        return "Général"

    def initialiser_partie_multijoueur(self):
        self._multi_actif = True
        self.locky_signal("multi")
        self.tour_joueur_actuel = 0
        self.numero_question_multi = 1
        self.historique_global_multi = []
        self.timer_event = None
        self.temps_restant = 15
        self.lancer_prochain_tour_multijoueur()

    def lancer_prochain_tour_multijoueur(self):
        if hasattr(self, 'timer_event') and self.timer_event:
            self.timer_event.cancel()
            self.timer_event = None

        total_tours_jeu = self.total_questions_par_joueur

        if self.numero_question_multi > total_tours_jeu:
            self.afficher_ecran_resume_multijoueur()
            return

        for j in self.joueurs_data:
            j['a_repondu_tour'] = False
            j['reponse_tour'] = None

        classe_commune = self.joueurs_data[0]['classe']
        chapitre_choisi = self.choisir_chapitre_aleatoire(classe_commune)

        index_g = self.determiner_rang_et_details()[3]
        niveau_p = getattr(self, 'niveau_profil', 1)

        q = MoteurMathematique.generer_question(
            classe_commune, chapitre_choisi,
            index_grade=index_g,
            niveau_profil=niveau_p,
        )

        enonce = q["enonce"] if q["enonce"] else f"Exercice de mathématiques ({chapitre_choisi})"
        correct = q["options_txt"][q["index_correct"]]
        opts = q["options"]
        exp = q.get("explication_txt", "")
        index_correct_multi = q["index_correct"]
        options_txt_multi = q["options_txt"]

        self.question_en_cours_multi = {
            'chapitre': chapitre_choisi,
            'enonce': f"[{chapitre_choisi}]\n{enonce}",
            'enonce_txt': q.get("enonce_txt", enonce),
            'options_txt': options_txt_multi,
            'bonne_reponse': correct,
            'explication': exp,
            'index_correct': index_correct_multi,
            # versions LaTeX pour le rendu mathématique
            'enonce_latex': enonce,
            'options': opts,
            'bonne_latex': opts[index_correct_multi],
            'explication_latex': q.get("explication", ""),
            'uid': time.time(),
        }

        if hasattr(self, 'scroll_texte') and self.scroll_texte:
            self.scroll_texte.size_hint_y = None
            self.scroll_texte.height = 0

        self.scroll_interaction.size_hint_y = 1
        self.rafraichir_plateau_multijoueur()

    def rafraichir_plateau_multijoueur(self):
        """La page (énoncé + propositions en KaTeX) n'est construite qu'une fois par question ;
        seule la zone des joueurs (boutons A, B, C, D) est rafraîchie."""
        q = self.question_en_cours_multi
        zone = getattr(self, 'zone_multi', None)
        if zone is None or zone.parent is None or getattr(self, '_uid_plateau', None) != q.get('uid'):
            self._construire_plateau_multi()
        self._remplir_joueurs_multi()

    def _construire_plateau_multi(self):
        q = self.question_en_cours_multi
        self.interaction_layout.clear_widgets()
        self._disposition_question()
        self._uid_plateau = q.get('uid')
        self._sig_joueurs = None

        zone = BoxLayout(orientation='vertical', size_hint=(1, 1), spacing=dp(4))
        web = AndroidMathWebView(size_hint=(1, 1))          # prend tout ce que les joueurs et les boutons ne prennent pas
        web.set_question({"enonce": q['enonce_latex'], "options": q['options'], "explication": ""},
                         titre_tete=f"{q['chapitre']} · Q{self.numero_question_multi}/{self.total_questions_par_joueur}",
                         avec_explication=False)
        zone.add_widget(web)

        self.lbl_chrono_multi = Label(text="", font_size='15sp', bold=True, size_hint=(1, None), height=0, color=(1, 0.2, 0.2, 1))
        zone.add_widget(self.lbl_chrono_multi)

        cols_count = 2 if len(self.joueurs_data) >= 2 else 1
        scroll = ScrollView(size_hint=(1, None), height=dp(110), do_scroll_x=False)
        self.grille_joueurs = GridLayout(cols=cols_count, spacing=dp(5), padding=dp(2), size_hint_y=None)
        self.grille_joueurs.bind(minimum_height=self.grille_joueurs.setter('height'))
        scroll.add_widget(self.grille_joueurs)
        zone.add_widget(scroll)

        def _partager(*_):
            """Partage automatique : les joueurs prennent la place dont ils ont besoin (au plus la moitié), la question prend le reste."""
            besoin = self.grille_joueurs.height + dp(6)
            scroll.height = max(dp(60), min(besoin, zone.height * 0.5))
        self.grille_joueurs.bind(height=_partager)
        zone.bind(height=_partager)
        Clock.schedule_once(_partager, 0)

        barre = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(46))
        btn_q = Button(text="« Quitter la partie", halign='center', valign='middle', background_color=(0.75, 0.2, 0.2, 1),
                       font_size='16sp', bold=True)
        btn_q.bind(on_press=self.quitter_partie_multi)
        barre.add_widget(btn_q)
        zone.add_widget(barre)
        self.interaction_layout.add_widget(zone)
        self.zone_multi = zone

    def _remplir_joueurs_multi(self):
        q = self.question_en_cours_multi
        nb_reponses = sum(1 for j in self.joueurs_data if j['a_repondu_tour'])
        majorite = math.ceil(len(self.joueurs_data) / 2.0)

        if nb_reponses >= majorite and hasattr(self, 'temps_restant'):
            self.lbl_chrono_multi.text = f"COMPTE À REBOURS : {self.temps_restant}s !"
            self.lbl_chrono_multi.height = dp(26)
        else:
            self.lbl_chrono_multi.text = ""
            self.lbl_chrono_multi.height = 0

        sig = tuple((j['nom'], j['score'], j['a_repondu_tour']) for j in self.joueurs_data)
        if sig == getattr(self, '_sig_joueurs', None):
            return                      # rien n'a changé : on ne recrée pas les boutons (évite de perdre un appui)
        self._sig_joueurs = sig

        grille = self.grille_joueurs
        grille.clear_widgets()
        nb_opts = len(q["options_txt"])
        for j in self.joueurs_data:
            zone_j = BoxLayout(orientation='vertical', padding=dp(6), spacing=dp(4), size_hint_y=None, height=dp(104))
            with zone_j.canvas.before:
                Color(*j['couleur'])
                zone_j.bg = RoundedRectangle(pos=zone_j.pos, size=zone_j.size, radius=[dp(8)])
                zone_j.bind(pos=lambda inst, val: setattr(inst.bg, 'pos', val))
                zone_j.bind(size=lambda inst, val: setattr(inst.bg, 'size', val))
            zone_j.add_widget(Label(text=f"{j['nom']} ({j['score']} pts)", font_size='13sp', bold=True,
                                    size_hint_y=None, height=dp(22)))
            if not j['a_repondu_tour']:
                rangee = GridLayout(cols=nb_opts, spacing=dp(4), size_hint_y=None, height=dp(52))
                for idx in range(nb_opts):
                    btn = Button(text=LETTRES[idx], font_size='22sp', bold=True, background_color=(0.1, 0.1, 0.15, 0.95))
                    btn.bind(on_press=lambda x, i_choix=idx, player=j: self.enregistrer_choix_joueur(player, i_choix))
                    rangee.add_widget(btn)
                zone_j.add_widget(rangee)
            else:
                zone_j.add_widget(Label(text="Réponse envoyée !", font_size='12sp', bold=True, color=(0.9, 0.9, 0.9, 0.85)))
            grille.add_widget(zone_j)

    def quitter_partie_multi(self, *args):
        if getattr(self, 'timer_event', None):
            self.timer_event.cancel()
            self.timer_event = None
        self.restaurer_ecran_et_accueil()

    def enregistrer_choix_joueur(self, joueur, index_choix):
        joueur['a_repondu_tour'] = True
        joueur['reponse_tour'] = index_choix

        nb_reponses = sum(1 for j in self.joueurs_data if j['a_repondu_tour'])
        total_joueurs = len(self.joueurs_data)
        majorite = math.ceil(total_joueurs / 2.0)

        if nb_reponses >= majorite and not getattr(self, 'timer_event', None) and nb_reponses < total_joueurs:
            self.temps_restant = 15
            self.timer_event = Clock.schedule_interval(self.mettre_a_jour_chrono_15s, 1.0)

        if nb_reponses == total_joueurs:
            self.valider_fin_du_tour()
        else:
            self.rafraichir_plateau_multijoueur()

    def mettre_a_jour_chrono_15s(self, dt):
        self.temps_restant -= 1
        if self.temps_restant <= 0:
            if self.timer_event:
                self.timer_event.cancel()
                self.timer_event = None
            self.valider_fin_du_tour()
        else:
            self.rafraichir_plateau_multijoueur()

    def valider_fin_du_tour(self):
        if hasattr(self, 'timer_event') and self.timer_event:
            self.timer_event.cancel()
            self.timer_event = None

        q = self.question_en_cours_multi
        index_correct = q["index_correct"]
        options_txt = q["options_txt"]

        for j in self.joueurs_data:
            rep = j.get('reponse_tour')

            if rep is not None:
                est_correct = (int(rep) == int(index_correct))
                if est_correct:
                    j['score'] += 10

                choix_txt = options_txt[rep] if 0 <= rep < len(options_txt) else "—"
                self.historique_global_multi.append({
                    'joueur': j['nom'],
                    'enonce': q['enonce'],
                    'choix': choix_txt,
                    'correcte': q['bonne_reponse'],
                    'statut': est_correct,
                    'explication': q.get('explication', ''),
                    'disqualifie': False,
                    'enonce_latex': q.get('enonce_latex', ''),
                    'choix_latex': q['options'][rep] if 0 <= rep < len(q['options']) else '—',
                    'correcte_latex': q.get('bonne_latex', ''),
                    'explication_latex': q.get('explication_latex', ''),
                })
            else:
                self.historique_global_multi.append({
                    'joueur': j['nom'],
                    'enonce': q['enonce'],
                    'choix': 'Aucune réponse (Temps écoulé)',
                    'correcte': q['bonne_reponse'],
                    'statut': False,
                    'explication': 'Aucune évaluation car disqualifié pour ce tour.',
                    'disqualifie': True,
                    'enonce_latex': q.get('enonce_latex', ''),
                    'choix_latex': 'Aucune réponse (temps écoulé)',
                    'correcte_latex': q.get('bonne_latex', ''),
                    'explication_latex': '',
                })

        self.numero_question_multi += 1
        self.lancer_prochain_tour_multijoueur()

    def afficher_ecran_resume_multijoueur(self):
        self._multi_actif = False
        self.locky_signal("bilan_multi")
        self._disposition_standard()
        self.interaction_layout.clear_widgets()
        self.scroll_texte.clear_widgets()
        self.scroll_texte.size_hint_y = 1.0

        self.scroll_interaction.size_hint_y = None
        self.scroll_interaction.height = 0

        self.info_label.text = " Résumé de la Partie & Résultats"
        self.question_label.text = ""

        racine_resume = BoxLayout(
            orientation='vertical',
            size_hint=(1, 1),
            padding=[dp(6), dp(6), dp(6), dp(6)],
            spacing=dp(8)
        )

        web_resume = AndroidMathWebView(size_hint=(1, 1))
        cartes = []
        for item in self.historique_global_multi:
            statut_txt = "Correct" if item['statut'] else ("Disqualifié" if item.get('disqualifie') else "Incorrect")
            corps = (f"{item.get('enonce_latex') or item['enonce']}\n\n"
                     f"Réponse donnée : {item.get('choix_latex') or item['choix']}\n"
                     f"Réponse attendue : {item.get('correcte_latex') or item['correcte']}")
            exp = item.get('explication_latex') or ''
            if exp:
                corps += f"\n\nExplication :\n{exp}"
            cartes.append((f"{item['joueur']} · {statut_txt}", corps, 'ok' if item['statut'] else 'ko'))
        web_resume.set_document("Résumé de la partie", cartes)
        racine_resume.add_widget(web_resume)

        layout_3_boutons = BoxLayout(
            orientation='horizontal',
            spacing=dp(6),
            size_hint=(1, None),
            height=dp(48)
        )

        btn_stats = Button(
            text="Scores", font_size='12sp', bold=True,
            size_hint=(0.33, 1), background_color=(0, 0, 0, 0)
        )
        btn_stats.bind(on_press=self.afficher_popup_statistiques)
        with btn_stats.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_stats.ombre = RoundedRectangle(pos=(btn_stats.x + dp(17), btn_stats.y - dp(17)), size=btn_stats.size, radius=[dp(27)])
            Color(0.95, 0.61, 0.07, 1)
            btn_stats.fond = RoundedRectangle(pos=btn_stats.pos, size=btn_stats.size, radius=[dp(27)])
            btn_stats.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_stats.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_revanche = Button(
            text=" Revanche", font_size='12sp', bold=True,
            size_hint=(0.33, 1), background_color=(0, 0, 0, 0)
        )
        btn_revanche.bind(on_press=lambda x: self.initialiser_partie_multijoueur())
        with btn_revanche.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_revanche.ombre = RoundedRectangle(pos=(btn_revanche.x + dp(17), btn_revanche.y - dp(17)), size=btn_revanche.size, radius=[dp(27)])
            Color(0.11, 0.63, 0.95, 1)
            btn_revanche.fond = RoundedRectangle(pos=btn_revanche.pos, size=btn_revanche.size, radius=[dp(27)])
            btn_revanche.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_revanche.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_retour = Button(
            text="Accueil", font_size='12sp', bold=True,
            size_hint=(0.33, 1), background_color=(0, 0, 0, 0)
        )
        btn_retour.bind(on_press=lambda x: self.restaurer_ecran_et_accueil())
        with btn_retour.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_retour.ombre = RoundedRectangle(pos=(btn_retour.x + dp(17), btn_retour.y - dp(17)), size=btn_retour.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour.fond = RoundedRectangle(pos=btn_retour.pos, size=btn_retour.size, radius=[dp(27)])
            btn_retour.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        layout_3_boutons.add_widget(btn_stats)
        layout_3_boutons.add_widget(btn_revanche)
        layout_3_boutons.add_widget(btn_retour)

        racine_resume.add_widget(layout_3_boutons)
        self.scroll_texte.add_widget(racine_resume)

    def restaurer_ecran_et_accueil(self):
        if hasattr(self, 'scroll_texte') and self.scroll_texte:
            self.scroll_texte.size_hint_y = 0.3
            self.scroll_texte.opacity = 1
        self.afficher_menu_principal_modes()

    def afficher_popup_statistiques(self, instance):
        contenu = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))

        popup_stats = Popup(
            title="Classement & Statistiques",
            title_align='center',
            title_size='20sp',
            content=contenu,
            size_hint=(0.88, 0.7),
            auto_dismiss=True
        )

        joueurs_tries = sorted(self.joueurs_data, key=lambda x: x['score'], reverse=True)

        for index, j in enumerate(joueurs_tries):
            medaille = ["1ère place", "2ème place", "3ème place", "4ème place"][index]
            txt_ligne = f"{medaille} : {j['nom']} ({j['classe']}) -> {j['score']} pts"

            card_j = BoxLayout(
                orientation='horizontal',
                padding=[dp(8), dp(4), dp(8), dp(4)],
                size_hint_y=None, height=dp(38)
            )
            with card_j.canvas.before:
                Color(*j['couleur'])
                card_j.bg = RoundedRectangle(pos=card_j.pos, size=card_j.size, radius=[dp(8)])
                card_j.bind(pos=lambda inst, val: setattr(inst.bg, 'pos', val))
                card_j.bind(size=lambda inst, val: setattr(inst.bg, 'size', val))

            lbl_j = Label(
                text=txt_ligne,
                font_size='14sp', bold=True,
                color=(1, 1, 1, 1)
            )
            card_j.add_widget(lbl_j)
            contenu.add_widget(card_j)

        btn_fermer = Button(
            text="Fermer",
            font_size='16sp', bold=True,
            size_hint=(1, None), height=dp(42),
            background_color=(0, 0, 0, 0)
        )
        btn_fermer.bind(on_press=popup_stats.dismiss)
        with btn_fermer.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_fermer.ombre = RoundedRectangle(pos=(btn_fermer.x + dp(17), btn_fermer.y - dp(17)), size=btn_fermer.size, radius=[dp(27)])
            Color(0.85, 0.2, 0.2, 1)
            btn_fermer.fond = RoundedRectangle(pos=btn_fermer.pos, size=btn_fermer.size, radius=[dp(27)])
            btn_fermer.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_fermer.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        contenu.add_widget(btn_fermer)

        AndroidMathWebView.masquer_tous()
        popup_stats.bind(on_dismiss=lambda *a: AndroidMathWebView.afficher_tous())
        popup_stats.open()

    def afficher_sous_menu_evolution_legacy(self, instance):
        """Ancien menu Kivy (secours). Le nouveau menu est FonctionsRangs.afficher_sous_menu_evolution."""
        self.locky_signal("evolution")
        if self.btn_parametres in self.info_layout.children:
            self.info_layout.remove_widget(self.btn_parametres)

        self.nettoyer_boutons_bas()
        self.scroll_texte.size_hint_y = 0.32
        self.scroll_interaction.size_hint_y = 0.68
        self.interaction_layout.clear_widgets()
        self.info_label.text = " Menu Évolution"
        self.question_label.text = f"Mon cher {self.nom_utilisateur}, bienvenue dans ton espace de suivi.\nSélectionne la section à consulter :"

        btn_profil_rangs = Button(text=" Mon Grade, XP & Rythme Actuel", font_size='22sp', bold=True, background_color=(0, 0, 0, 0), text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', size_hint_y=None, height=dp(50))
        btn_profil_rangs.bind(on_press=self.afficher_tableau_de_bord_stats)
        with btn_profil_rangs.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_profil_rangs.ombre = RoundedRectangle(pos=(btn_profil_rangs.x + dp(17), btn_profil_rangs.y - dp(17)), size=btn_profil_rangs.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_profil_rangs.fond = RoundedRectangle(pos=btn_profil_rangs.pos, size=btn_profil_rangs.size, radius=[dp(27)])
            btn_profil_rangs.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_profil_rangs.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_liste_grades = Button(text=" Liste Officielle des Rangs", font_size='22sp', bold=True, background_color=(0, 0, 0, 0), text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', size_hint_y=None, height=dp(50))
        btn_liste_grades.bind(on_press=self.afficher_liste_complete_des_rangs)
        with btn_liste_grades.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_liste_grades.ombre = RoundedRectangle(pos=(btn_liste_grades.x + dp(17), btn_liste_grades.y - dp(17)), size=btn_liste_grades.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_liste_grades.fond = RoundedRectangle(pos=btn_liste_grades.pos, size=btn_liste_grades.size, radius=[dp(27)])
            btn_liste_grades.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_liste_grades.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_modules_maitrise = Button(text=" Maîtrise des Chapitres", font_size='22sp', bold=True, background_color=(0, 0, 0, 0), size_hint_y=None, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', height=dp(50))
        btn_modules_maitrise.bind(on_press=self.afficher_maitrise_des_modules)
        with btn_modules_maitrise.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_modules_maitrise.ombre = RoundedRectangle(pos=(btn_modules_maitrise.x + dp(17), btn_modules_maitrise.y - dp(17)), size=btn_modules_maitrise.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_modules_maitrise.fond = RoundedRectangle(pos=btn_modules_maitrise.pos, size=btn_modules_maitrise.size, radius=[dp(27)])
            btn_modules_maitrise.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_modules_maitrise.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_retour = Button(text="« Revenir à l'Accueil", font_size='22sp', bold=True, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', background_color=(0, 0, 0, 0), size_hint_y=None, height=dp(50))
        btn_retour.bind(on_press=lambda x: self.afficher_menu_principal_modes())
        with btn_retour.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_retour.ombre = RoundedRectangle(pos=(btn_retour.x + dp(17), btn_retour.y - dp(17)), size=btn_retour.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour.fond = RoundedRectangle(pos=btn_retour.pos, size=btn_retour.size, radius=[dp(27)])
            btn_retour.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        self.interaction_layout.add_widget(btn_profil_rangs)
        self.interaction_layout.add_widget(btn_liste_grades)
        self.interaction_layout.add_widget(btn_modules_maitrise)
        self.interaction_layout.add_widget(btn_retour)

    def afficher_liste_complete_des_rangs(self, instance):
        self.nettoyer_boutons_bas()
        self.interaction_layout.clear_widgets()
        self.scroll_texte.clear_widgets()

        self.scroll_texte.size_hint_y = 1.0
        self.scroll_interaction.size_hint_y = None
        self.scroll_interaction.height = 0

        self.info_label.text = "Hiérarchie des Grades"

        layout_liste_scroll = BoxLayout(
            orientation='vertical',
            size_hint=(1, None),
            spacing=dp(8),
            padding=dp(15)
        )
        layout_liste_scroll.bind(
            minimum_height=layout_liste_scroll.setter('height')
        )

        lbl_intro = Label(
            text="Hiérarchie dynamique indexée sur les bonus de paliers (+5% RP requis par couleur) :",
            font_size='18sp',
            color=(0.8, 0.8, 0.8, 1),
            size_hint=(1, None),
            height=dp(50)
        )
        lbl_intro.bind(width=lambda inst, val: setattr(inst, 'text_size', (val - 10, None)))
        layout_liste_scroll.add_widget(lbl_intro)
        self.scroll_texte.add_widget(layout_liste_scroll)

        for rg in self.LISTE_RANGS:
            layout_rang = BoxLayout(
                orientation='horizontal',
                size_hint_y=None,
                height=dp(30),
                spacing=dp(8),
                padding=[dp(10), dp(2)]
            )

            img_rang = Image(
                source='icone_appli/synchronisation.png',
                size_hint=(None, None),
                size=(dp(24), dp(24))
            )

            lbl_rg = Label(
                text=f"• {rg}",
                font_size='20sp',
                halign='left',
                size_hint=(1, None),
                height=dp(55),
                valign='middle'
            )
            lbl_rg.bind(width=lambda inst, val: setattr(inst, 'text_size', (val - 20, None)))

            layout_rang.add_widget(img_rang)
            layout_rang.add_widget(lbl_rg)

            layout_liste_scroll.add_widget(layout_rang)

        self.btn_retour_isole.text = "« Retour Évolution"
        self._lier_retour_isole(self.restaurer_ecran_initial_apres_stats)
        self.main_layout.add_widget(self.btn_retour_isole)

    def afficher_maitrise_des_modules(self, instance):
        self.nettoyer_boutons_bas()
        self.interaction_layout.clear_widgets()
        self.scroll_texte.clear_widgets()

        self.scroll_texte.size_hint_y = 1.0
        self.scroll_interaction.size_hint_y = None
        self.scroll_interaction.height = 0

        self.info_label.text = "Maîtrise des Chapitres"

        layout_modules_scroll = BoxLayout(orientation='vertical', size_hint=(1, None), spacing=dp(8), padding=dp(15))
        layout_modules_scroll.bind(minimum_height=layout_modules_scroll.setter('height'))

        lbl_titre = Label(text="Suivi complet par module officiel :", font_size='20sp', bold=True, size_hint=(1, None), height=dp(55), color=(0.9, 0.9, 0.9, 1))
        layout_modules_scroll.add_widget(lbl_titre)

        aucun_suivi = True
        for chap, valeurs in self.stats_chapitres.items():
            reussites, total = valeurs[0], valeurs[1]
            if total > 0:
                aucun_suivi = False
                taux = (reussites / total) * 100
                box_item = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(100), spacing=dp(5))
                lbl_item = Label(text=f"• {chap} : {reussites}/{total} Corrects", font_size='18sp', halign='left')
                lbl_item.bind(width=lambda inst, val: setattr(inst, 'text_size', (val - 10, None)))
                pb = ProgressBar(max=100, value=taux, size_hint=(1, None), height=dp(25))
                box_item.add_widget(lbl_item)
                box_item.add_widget(pb)
                layout_modules_scroll.add_widget(box_item)

        if aucun_suivi:
            lbl_vide = Label(text="Aucune statistique enregistrée pour le moment.\nCommence une partie !", font_size='20sp', halign='center', size_hint=(1, None), height=dp(150), color=(0.6, 0.6, 0.6, 1))
            layout_modules_scroll.add_widget(lbl_vide)

        self.scroll_texte.add_widget(layout_modules_scroll)

        self.btn_retour_isole.text = "« Retour Évolution"
        self._lier_retour_isole(self.restaurer_ecran_initial_apres_stats)
        self.main_layout.add_widget(self.btn_retour_isole)

    def afficher_interface_avis_general(self, instance):
        if self.btn_parametres in self.info_layout.children:
            self.info_layout.remove_widget(self.btn_parametres)

        self.nettoyer_boutons_bas()
        self.interaction_layout.clear_widgets()
        self.scroll_texte.size_hint_y = 0.22
        self.scroll_interaction.size_hint_y = 0.78
        self.info_label.text = "Retour Développeur"
        self.question_label.text = f"Mon cher ami {self.nom_utilisateur}, dis-moi ce que je devrais modifier ou ajouter dans mon application, et laisse ton numéro WhatsApp pour plus de communication, merci :"

        self.input_avis_global = TextInput(hint_text="Écris tes remarques ici...", background_color=(0.6, 0, 0.9, 0.8), multiline=True, size_hint_y=None, height=dp(300), font_size='18sp')
        self.input_whatsapp_global = TextInput(hint_text="Ton numéro WhatsApp (Optionnel)...", multiline=False, background_color=(0.6, 0, 0.9, 0.8), size_hint_y=None, height=dp(100), font_size='18sp')

        btn_box = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(15))
        btn_annuler = Button(text="Annuler", text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', background_color=(0, 0, 0, 0), font_size='22sp', bold=True)
        btn_annuler.bind(on_press=lambda x: self.afficher_menu_principal_modes())
        with btn_annuler.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_annuler.ombre = RoundedRectangle(pos=(btn_annuler.x + dp(17), btn_annuler.y - dp(17)), size=btn_annuler.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_annuler.fond = RoundedRectangle(pos=btn_annuler.pos, size=btn_annuler.size, radius=[dp(27)])
            btn_annuler.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_annuler.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_envoyer = Button(text="Envoyer l'avis", text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', background_color=(0, 0, 0, 0), font_size='22sp', bold=True)
        btn_envoyer.bind(on_press=self.preparer_avis_general_local)
        with btn_envoyer.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_envoyer.ombre = RoundedRectangle(pos=(btn_envoyer.x + dp(17), btn_envoyer.y - dp(17)), size=btn_envoyer.size, radius=[dp(27)])
            Color(0.2, 0.7, 0.4, 1)
            btn_envoyer.fond = RoundedRectangle(pos=btn_envoyer.pos, size=btn_envoyer.size, radius=[dp(27)])
            btn_envoyer.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_envoyer.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_box.add_widget(btn_annuler)
        btn_box.add_widget(btn_envoyer)

        self.interaction_layout.add_widget(self.input_avis_global)
        self.interaction_layout.add_widget(self.input_whatsapp_global)
        self.interaction_layout.add_widget(btn_box)

    def preparer_avis_general_local(self, instance):
        texte_saisi = self.input_avis_global.text.strip()
        num_wa = self.input_whatsapp_global.text.strip()
        if texte_saisi:
            message_formate = f"[AVIS GÉNÉRAL ACCUEIL] [WhatsApp: {num_wa}] -> {texte_saisi}"

            avis_dict = {
                "user": self.nom_utilisateur,
                "msg": message_formate
            }
            self.file_attente_avis.append(avis_dict)
            self.sauvegarder_donnees_locales()

            self.tenter_synchronisation_file_attente(0)

        self.afficher_menu_principal_modes()

    def selectionner_mode(self, mode):
        self.mode_jeu = mode
        self.locky_signal("choix_mode", mode=mode)
        self.sauvegarder_donnees_locales()
        self.afficher_menu_niveaux()

    def afficher_menu_niveaux(self):
        if self.page_niveaux():
            return
        if self.btn_parametres in self.info_layout.children:
            self.info_layout.remove_widget(self.btn_parametres)

        self.interaction_layout.clear_widgets()
        self.scroll_texte.size_hint_y = 0.32
        self.scroll_interaction.size_hint_y = 0.68
        self.info_label.text = f"Mode : {self.mode_jeu}\nChoix du Cycle"
        self.question_label.text = "Sélectionne ta catégorie d'étude :"

        niveaux = {
            "Cycle Collège (6ème à 3ème)": ["6ème", "5ème", "4ème", "3ème"],
            "Cycle Lycée (2nde à Terminale)": ["2nde", "1ére", "Terminale"],
            " Université (Comores MPC)": ["1ére année", "2éme année"]
        }

        for nv in niveaux.keys():
            btn = Button(text=nv, font_size='22sp', background_color=(0, 0, 0, 0), size_hint_y=None, height=dp(50))
            btn.bind(on_press=lambda inst, n=nv, list_cl=niveaux[nv]: self.afficher_menu_classes(n, list_cl))
            with btn.canvas.before:
                Color(0, 0, 0, 0.3)
                btn.ombre = RoundedRectangle(pos=(btn.x + dp(17), btn.y - dp(17)), size=btn.size, radius=[dp(27)])
                Color(0.14, 0.09, 0.32, 1)
                btn.fond = RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(27)])
                btn.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
                btn.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
            self.interaction_layout.add_widget(btn)

        btn_retour = Button(text="« Revenir à l'Accueil", size_hint_y=None, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', height=dp(50), font_size='22sp', bold=True, background_color=(0, 0, 0, 0))
        btn_retour.bind(on_press=lambda x: self.afficher_menu_principal_modes())
        with btn_retour.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_retour.ombre = RoundedRectangle(pos=(btn_retour.x + dp(17), btn_retour.y - dp(17)), size=btn_retour.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour.fond = RoundedRectangle(pos=btn_retour.pos, size=btn_retour.size, radius=[dp(27)])
            btn_retour.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        self.interaction_layout.add_widget(btn_retour)

    def afficher_menu_classes(self, niveau, list_cl):
        self.locky_signal("choix_classe")
        if self.page_classes(niveau, list_cl):
            return
        if self.btn_parametres in self.info_layout.children:
            self.info_layout.remove_widget(self.btn_parametres)

        self.interaction_layout.clear_widgets()
        self.scroll_texte.size_hint_y = 0.32
        self.scroll_interaction.size_hint_y = 0.68
        self.question_label.text = f"Sélectionne la classe pour charger le programme associé :"

        for cl in list_cl:
            btn = Button(text=cl, font_size='22sp', background_color=(0, 0, 0, 0), size_hint_y=None, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', height=dp(50))
            btn.bind(on_press=self.initialiser_session_classe)
            with btn.canvas.before:
                Color(0, 0, 0, 0.3)
                btn.ombre = RoundedRectangle(pos=(btn.x + dp(17), btn.y - dp(17)), size=btn.size, radius=[dp(27)])
                Color(0.14, 0.09, 0.32, 1)
                btn.fond = RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(27)])
                btn.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
                btn.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
            self.interaction_layout.add_widget(btn)

        btn_retour = Button(text="« Étape Précédente", size_hint_y=None, text_size=(1 * Window.width - dp(20), None), halign='center', valign='middle', height=dp(50), font_size='22sp', bold=True, background_color=(0, 0, 0, 0))
        btn_retour.bind(on_press=lambda x: self.afficher_menu_niveaux())
        with btn_retour.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_retour.ombre = RoundedRectangle(pos=(btn_retour.x + dp(17), btn_retour.y - dp(17)), size=btn_retour.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour.fond = RoundedRectangle(pos=btn_retour.pos, size=btn_retour.size, radius=[dp(27)])
            btn_retour.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        self.interaction_layout.add_widget(btn_retour)

    def initialiser_session_classe(self, instance):
        self.classe_actuelle = instance.text
        if not self.progression_officielle.get(self.classe_actuelle):
            self.question_label.text = "Cette classe n'a pas encore de chapitres.\nChoisis-en une autre."
            return
        self.combo = 0
        self.score = 0
        self.pile_chapitres_courants = []
        self.sauvegarder_donnees_locales()

        self._defi_actif = False
        self.locky_signal("examen" if self.mode_jeu == "Examen" else "entrainement")
        self.synchroniser_profil(force=True)   # n'envoie que si connecté ET consentement donné

        self.initialiser_playlist_question()
        Clock.unschedule(self.verifier_fin_musique_question)
        Clock.schedule_interval(self.verifier_fin_musique_question, 1)

        if self.mode_jeu == "Examen":
            liste_chapitres = list(self.progression_officielle[self.classe_actuelle])
            while len(liste_chapitres) < 10:
                liste_chapitres += list(self.progression_officielle[self.classe_actuelle])
            random.shuffle(liste_chapitres)
            self.examen_questions = liste_chapitres[:10]
            self.examen_index_actuel = 0
            self.examen_reponses_eleve = []
            self.temps_examen_restant = 300
            self.sauvegarder_donnees_locales()
            self.lancer_chrono_examen_global()
            self.generer_question_examen()
        else:
            self.generer_question_dynamique()

    def afficher_formulaire_cours(self, instance):
        self.locky_signal("cours")
        self.arreter_chrono()
        self.nettoyer_boutons_bas()
        self.interaction_layout.clear_widgets()
        self.info_label.text = f" Formulaire de Cours\nClasse : {self.classe_actuelle}"
        self.chrono_label.text = ""
        self._disposition_question()

        zone = BoxLayout(orientation='vertical', size_hint=(1, 1), spacing=dp(6))
        fiches = FICHES_LATEX.get(self.classe_actuelle)
        if fiches:
            cartes = [(titre, texte, "") for titre, texte in fiches]
        else:
            cartes = [("Cours", texte_vers_latex(self.formulaire_cours.get(self.classe_actuelle) or "Aucun résumé disponible pour cette classe."), "")]
        web = AndroidMathWebView(size_hint=(1, 1))
        web.set_document(f"Fiche de cours · {self.classe_actuelle}", cartes)     # rendu mathématique KaTeX
        zone.add_widget(web)
        barre = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(50))
        btn_retour = Button(text="« Retour au Quiz", halign='center', valign='middle', background_color=(0.75, 0.2, 0.2, 1),
                            font_size='18sp', bold=True)
        btn_retour.bind(on_press=self.retourner_au_quiz_apres_cours)
        barre.add_widget(btn_retour)
        zone.add_widget(barre)
        self.interaction_layout.add_widget(zone)

    def retourner_au_quiz_apres_cours(self, instance):
        self.scroll_texte.clear_widgets()
        self.scroll_texte.add_widget(self.question_label)

        self.scroll_texte.size_hint_y = 0.32
        self.scroll_interaction.size_hint_y = 0.68

        if self.mode_jeu == "Examen":
            self.lancer_chrono_examen_global()
            self.generer_question_examen()
        else:
            self.generer_question_dynamique()

    def lancer_chrono_entrainement(self):
        self.arreter_chrono()
        self.temps_restant = 60
        self.temps_debut_question = Clock.get_time()
        self.chrono_label.text = f"{self.temps_restant}s"
        self.evenement_chrono = Clock.schedule_interval(self.mettre_a_jour_chrono_entrainement, 1.0)

    def mettre_a_jour_chrono_entrainement(self, dt):
        self.temps_restant -= 1
        self.chrono_label.text = f"{self.temps_restant}s"
        if self.temps_restant <= 0:
            self.arreter_chrono()
            self.combo = max(0, self.combo - 2)
            self.points_de_rang = max(0, self.points_de_rang - 3)
            self.enregistrer_statistique_reponse(self.chapitre_en_cours, False)
            self.info_label.text = f" {self.obtenir_rang_actuel()}\n Temps écoulé -3 PR"
            web = getattr(self, 'web_quiz', None)
            if web is not None:
                web.reveler(-1, self.index_correct)
            self.creer_interface_suivante()

    def lancer_chrono_examen_global(self):
        self.arreter_chrono()
        self.chrono_label.text = f" {self.temps_examen_restant // 60:02d}:{self.temps_examen_restant % 60:02d}"
        self.evenement_chrono = Clock.schedule_interval(self.mettre_a_jour_chrono_examen, 1.0)

    def mettre_a_jour_chrono_examen(self, dt):
        self.temps_examen_restant -= 1
        if self.temps_examen_restant % 5 == 0:
            self.sauvegarder_donnees_locales()

        mins = self.temps_examen_restant // 60
        secs = self.temps_examen_restant % 60
        self.chrono_label.text = f" {mins:02d}:{secs:02d}"
        if self.temps_examen_restant <= 0:
            self.arreter_chrono()
            self.terminer_et_afficher_bilan_examen()

    def arreter_chrono(self):
        if self.evenement_chrono:
            Clock.unschedule(self.evenement_chrono)
            self.evenement_chrono = None

    def enregistrer_statistique_reponse(self, chapitre, est_correct):
        if chapitre in self.stats_chapitres:
            self.stats_chapitres[chapitre][1] += 1
            if est_correct:
                self.stats_chapitres[chapitre][0] += 1
                self.xp += 10
                xp_requis = self.niveau_profil * 50
                while self.xp >= xp_requis:
                    self.xp -= xp_requis
                    self.niveau_profil += 1

        self.sauvegarder_donnees_locales()

    def afficher_tableau_de_bord_stats(self, instance):
        self.locky_signal("stats")
        self.arreter_chrono()
        self.nettoyer_boutons_bas()
        self.interaction_layout.clear_widgets()
        self.scroll_texte.clear_widgets()

        self.scroll_texte.size_hint_y = 1.0
        self.scroll_interaction.size_hint_y = None
        self.scroll_interaction.height = 0

        self.info_label.text = f" Profil de Compétition"
        self.chrono_label.text = ""

        layout_stats_scroll = BoxLayout(orientation='vertical', size_hint=(1, None), spacing=dp(20), padding=dp(15))
        layout_stats_scroll.bind(minimum_height=layout_stats_scroll.setter('height'))

        rang_actuel, rp_courant, seuil_requis, _ = self.determiner_rang_et_details()
        lbl_rang_titre = Label(text=f"GRADE DE SAISON : {rang_actuel}\n SCORE DE RANG : {self.points_de_rang} PR",
                               font_size='22sp', bold=True, size_hint=(1, None), height=dp(100), halign='center', color=(1, 0.84, 0, 1))
        lbl_rang_titre.bind(width=lambda inst, val: setattr(inst, 'text_size', (val - 10, None)))
        layout_stats_scroll.add_widget(lbl_rang_titre)

        jauge_interactive = BoxLayout(size_hint=(1, None), height=dp(60))
        with jauge_interactive.canvas.before:
            Color(0.2, 0.2, 0.25, 1)
            self.bg_bar = Rectangle(pos=(jauge_interactive.pos[0] + 20, jauge_interactive.pos[1] + 10), size=(jauge_interactive.size[0] - 40, 40))
            Color(1, 0.45, 0, 1)
            ratio_f = min(1.0, float(rp_courant) / float(seuil_requis))
            largeur_remplissage = (jauge_interactive.size[0] - 40) * ratio_f
            self.fill_bar = Rectangle(pos=(jauge_interactive.pos[0] + 20, jauge_interactive.pos[1] + 10), size=(largeur_remplissage, 40))

        def rafraichir_jauge(inst, val):
            _, r_c, s_r, _ = self.determiner_rang_et_details()
            self.bg_bar.pos = (inst.pos[0] + 20, inst.pos[1] + 10)
            self.bg_bar.size = (inst.size[0] - 40, 40)
            self.fill_bar.pos = (inst.pos[0] + 20, inst.pos[1] + 10)
            rat = min(1.0, float(r_c) / float(s_r))
            self.fill_bar.size = ((inst.size[0] - 40) * rat, 40)

        jauge_interactive.bind(pos=rafraichir_jauge, size=rafraichir_jauge)

        lbl_points_restants = Label(text=f" {seuil_requis - rp_courant} PR avant le prochain Échelon !", font_size='18sp', color=(0.2, 0.8, 1, 1), size_hint=(1, None), height=dp(45))
        layout_stats_scroll.add_widget(jauge_interactive)
        layout_stats_scroll.add_widget(lbl_points_restants)

        xp_requis = self.niveau_profil * 50
        box_xp = BoxLayout(orientation='vertical', size_hint=(1, None), height=dp(100), spacing=dp(8))
        lbl_xp = Label(text=f"Niveau du Profil : Lvl {self.niveau_profil} ({self.xp} / {xp_requis} XP)", font_size='18sp', bold=True)
        pb_xp = ProgressBar(max=xp_requis, value=self.xp, size_hint_y=None, height=25)
        box_xp.add_widget(lbl_xp)
        box_xp.add_widget(pb_xp)
        layout_stats_scroll.add_widget(box_xp)

        lbl_analyse_vitesse = Label(size_hint_y=None, font_size='18sp', bold=True, halign='center')
        lbl_analyse_vitesse.bind(width=lambda inst, val: setattr(inst, 'text_size', (val - 10, None)))
        lbl_analyse_vitesse.bind(texture_size=lambda inst, size: setattr(inst, 'height', max(size[1] + 30, 100)))

        if len(self.historique_scores) < 2:
            lbl_analyse_vitesse.text = "ANALYSE : En attente d'enseignements.\nEnchaîne des sessions de quiz pour tracer ta courbe !"
            lbl_analyse_vitesse.color = (0.7, 0.7, 0.7, 1)
        else:
            derniers = self.historique_scores[-5:]
            if all(derniers[i] < derniers[i+1] for i in range(len(derniers)-1)):
                lbl_analyse_vitesse.text = " RYTHME : ÉVOLUTION GÉOMÉTRIQUE !\nTu massacres le classement. Tes performances augmentent de façon fulgurante."
                lbl_analyse_vitesse.color = (0.3, 0.9, 0.5, 1)
            elif all(derniers[i] > derniers[i+1] for i in range(len(derniers)-1)):
                lbl_analyse_vitesse.text = "SÉRIE DE DÉFAITES : CHUTE DE SÉCURITÉ !\nAttention , tu perds des points de rang. Révise tes fiches."
                lbl_analyse_vitesse.color = (1, 0.3, 0.3, 1)
            else:
                lbl_analyse_vitesse.text = "TRAJECTOIRE : CONSTANTE ET STABLE.\nTon niveau actuel est parfaitement ancré."
                lbl_analyse_vitesse.color = (0.2, 0.6, 1, 1)
        layout_stats_scroll.add_widget(lbl_analyse_vitesse)

        btn_regles_rang = Button(text="ℹ Comment fonctionne le système de Rang ?", size_hint=(1, None), height=dp(50), background_color=(0, 0, 0, 0), font_size='18sp')
        btn_regles_rang.bind(on_press=self.afficher_explication_rangs_pop)
        with btn_regles_rang.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_regles_rang.ombre = RoundedRectangle(pos=(btn_regles_rang.x + dp(17), btn_regles_rang.y - dp(17)), size=btn_regles_rang.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_regles_rang.fond = RoundedRectangle(pos=btn_regles_rang.pos, size=btn_regles_rang.size, radius=[dp(27)])
            btn_regles_rang.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_regles_rang.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))
        layout_stats_scroll.add_widget(btn_regles_rang)

        self.scroll_texte.add_widget(layout_stats_scroll)

        self.btn_retour_isole.text = "« Retour Évolution"
        self._lier_retour_isole(self.restaurer_ecran_initial_apres_stats)
        self.main_layout.add_widget(self.btn_retour_isole)

    def afficher_explication_rangs_pop(self, instance):
        self.nettoyer_boutons_bas()
        self.scroll_texte.clear_widgets()

        self.scroll_texte.size_hint_y = 1.0
        self.scroll_interaction.size_hint_y = None
        self.scroll_interaction.height = 0

        texte_explicatif = (
            "SYSTÈME DE RANGS MATH QUIZ COMORES\n\n"
            "Chaque tranche de points de Compétition (PR) requis augmente de +5% à chaque changement global de couleur de grade.\n\n"
            "COMMENT GAGNER DES POINTS ?\n"
            "1. Répondre correctement et rapidement en Entraînement (+2 PR).\n"
            "2. Enchaîner les victoires (Combo) augmente tes gains.\n"
            "3. Décrocher une excellente moyenne en Examen Blanc (+6 PR).\n\n"
            "ATTENTION : Une mauvaise réponse ou un chrono expiré te fait perdre des points (-3 PR) !"
        )
        lbl_info = Label(text=texte_explicatif, font_size='18sp', size_hint_y=None, halign='left', valign='top')
        lbl_info.bind(width=lambda inst, val: setattr(inst, 'text_size', (val - 20, None)))
        lbl_info.bind(texture_size=lambda inst, size: setattr(inst, 'height', max(size[1] + 60, 500)))
        self.scroll_texte.add_widget(lbl_info)

        self.btn_retour_isole.text = "« Retour Évolution"
        self._lier_retour_isole(self.restaurer_ecran_initial_apres_stats)
        self.main_layout.add_widget(self.btn_retour_isole)

    def restaurer_ecran_initial_apres_stats(self, instance):
        self.scroll_texte.clear_widgets()
        self.scroll_texte.add_widget(self.question_label)

        self.scroll_texte.size_hint_y = 0.32
        self.scroll_interaction.size_hint_y = 0.68

        self.afficher_sous_menu_evolution(None)

    def generer_question_dynamique(self):
        if self.btn_parametres in self.info_layout.children:
            self.info_layout.remove_widget(self.btn_parametres)

        self.interaction_layout.clear_widgets()
        self._disposition_question()

        try:
            idx_actuel = self.ordre_classes.index(self.classe_actuelle)
        except ValueError:
            idx_actuel = 0

        if idx_actuel > 0 and random.random() < 0.30:
            classes_inferieures = self.ordre_classes[:idx_actuel]
            poids = [2**i for i in range(len(classes_inferieures))]
            classe_cible = random.choices(classes_inferieures, weights=poids, k=1)[0]
            chapitre_cible = random.choice(self.progression_officielle[classe_cible])
        else:
            classe_cible = self.classe_actuelle
            if not self.pile_chapitres_courants:
                self.pile_chapitres_courants = list(self.progression_officielle[classe_cible])
                random.shuffle(self.pile_chapitres_courants)
            chapitre_cible = self.pile_chapitres_courants.pop(0)

        self.chapitre_en_cours = chapitre_cible
        self.sauvegarder_donnees_locales()

        rang_actuel = self.obtenir_rang_actuel()
        self.info_label.text = f" {rang_actuel}\n Combo : x{self.combo}"

        q = MoteurMathematique.generer_question(
            classe_cible, chapitre_cible,
            index_grade=self.determiner_rang_et_details()[3],
            niveau_profil=self.niveau_profil,
        )

        self.question_courante = q
        self.bonne_reponse = q["options_txt"][q["index_correct"]]
        self.index_correct = q["index_correct"]
        self.explication_erreur = q.get("explication_txt", "")
        self.question_generee_ia = q["enonce"]

        # page KaTeX : énoncé + propositions cliquables (rendu mathématique), barre de boutons en bas
        self._construire_zone_quiz(q, self.chapitre_en_cours, self.verifier_choix_par_index, avec_explication=True)
        self.lancer_chrono_entrainement()

    def quitter_action(self, instance):
        self.arreter_chrono()                      # sinon le chrono (entraînement / examen) continue en arrière-plan
        self.chrono_label.text = ""
        if self.sound:
            self.sound.stop()
        self.jouer_musique_suivante()
        self.afficher_menu_principal_modes()

    def verifier_choix_par_index(self, index_choisi):
        self.arreter_chrono()
        temps_mis = Clock.get_time() - self.temps_debut_question

        est_correct = (index_choisi == self.index_correct)
        SoundManager.play("succes" if est_correct else "erreur")
        if est_correct:
            self.score += 1
            self.combo += 1
            bonus_vitesse = 2 if temps_mis < 7.0 else 0
            gain = 2 + bonus_vitesse
            self.points_de_rang += gain
            bilan = f"Correct +{gain} PR ({temps_mis:.1f}s) x{self.combo}"
        else:
            self.combo = max(0, self.combo - 2)
            self.points_de_rang = max(0, self.points_de_rang - 3)
            bilan = "Faux -3 PR"

        self.historique_scores.append(self.points_de_rang)
        self.enregistrer_statistique_reponse(self.chapitre_en_cours, est_correct)
        self.synchroniser_profil()
        self.locky_signal("bonne" if est_correct else "fausse", combo=self.combo, rapide=(temps_mis < 7.0))
        self.info_label.text = f" {self.obtenir_rang_actuel()}\n {bilan}"

        # la correction (vert / rouge + démonstration en LaTeX) s'affiche dans la page elle-même
        web = getattr(self, 'web_quiz', None)
        if web is not None:
            web.reveler(index_choisi, self.index_correct)
        self.creer_interface_suivante()

    def creer_interface_suivante(self):
        """Après la réponse : Quitter / Un doute ? / Continuer (la page de correction reste affichée au-dessus)."""
        barre = getattr(self, 'barre_quiz', None)
        if barre is None:
            return
        barre.clear_widgets()
        btn_quitter = Button(text="« Quitter", halign='center', valign='middle', background_color=(0.75, 0.2, 0.2, 1),
                             font_size='16sp', bold=True)
        btn_quitter.bind(on_press=self.quitter_action)
        btn_avis = Button(text="Un doute ?", halign='center', valign='middle', background_color=(0.831, 0.682, 0.216, 1),
                          font_size='16sp', bold=True)
        btn_avis.bind(on_press=lambda x: self.ouvrir_popup_avis())
        btn_suivant = Button(text="Continuer »", halign='center', valign='middle', background_color=(0.2, 0.7, 0.4, 1),
                             font_size='16sp', bold=True)
        btn_suivant.bind(on_press=lambda x: self.generer_question_dynamique())
        for b in (btn_quitter, btn_avis, btn_suivant):
            barre.add_widget(b)

    def ouvrir_popup_avis(self):
        contenu = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(8))
        contenu.add_widget(etiquette("C'est encore flou ? Écris-nous ci-dessous :", taille="16sp"))
        self.input_avis_texte = TextInput(hint_text="Précise ta difficulté ici...", multiline=True, background_color=(0.6, 0, 0.9, 0.8), font_size='18sp')
        self.input_whatsapp_tek = TextInput(hint_text="Ton numéro WhatsApp...", multiline=False, size_hint=(1, None), height=dp(44), background_color=(0.6, 0, 0.9, 0.8), font_size='18sp')
        contenu.add_widget(self.input_avis_texte)
        contenu.add_widget(self.input_whatsapp_tek)
        self.feedback_layout = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(46), spacing=dp(6))
        for diff in ["Simple", "Abordable", "Moyen", "Complexe"]:
            btn_diff = Button(text=diff, font_size='14sp', bold=True, background_color=(0.831, 0.682, 0.216, 1))
            btn_diff.bind(on_press=lambda inst, df=diff: self.preparer_retours_developpeur_local(df))
            self.feedback_layout.add_widget(btn_diff)
        contenu.add_widget(self.feedback_layout)
        popup = self._popup("Ton avis", contenu, (0.95, 0.8))
        btn_fermer = Button(text="Fermer", size_hint=(1, None), height=dp(46), bold=True, background_color=(0.75, 0.2, 0.2, 1))
        btn_fermer.bind(on_press=popup.dismiss)
        contenu.add_widget(btn_fermer)
        popup.open()

    def preparer_retours_developpeur_local(self, evaluation):
        texte_saisi = ""
        whatsapp_saisi = ""
        if hasattr(self, 'input_avis_texte') and self.input_avis_texte.text.strip():
            texte_saisi = self.input_avis_texte.text.strip()
        if hasattr(self, 'input_whatsapp_tek') and self.input_whatsapp_tek.text.strip():
            whatsapp_saisi = self.input_whatsapp_tek.text.strip()

        texte_avis_complet = f"[Eval: {evaluation}] [WhatsApp: {whatsapp_saisi}] [Difficulté: {texte_saisi}] [Question: {self.question_generee_ia}]"

        avis_dict = {
            "user": self.nom_utilisateur,
            "msg": texte_avis_complet
        }
        self.file_attente_avis.append(avis_dict)
        self.sauvegarder_donnees_locales()

        self.tenter_synchronisation_file_attente(0)

        self.feedback_layout.disabled = True
        if hasattr(self, 'input_avis_texte'):
            self.input_avis_texte.disabled = True
        if hasattr(self, 'input_whatsapp_tek'):
            self.input_whatsapp_tek.disabled = True

    def tenter_synchronisation_file_attente(self, dt):
        if not self.file_attente_avis:
            return

        if getattr(self, '_envoi_en_cours', False):
            return
        self._envoi_en_cours = True
        avis_a_envoyer = self.file_attente_avis[0]
        url_officiel = self.url_api("/api/avis")

        try:
            data_json = json.dumps({
                "user": avis_a_envoyer['user'],
                "msg": avis_a_envoyer['msg']
            })
            headers = self.en_tetes_api()

            UrlRequest(
                url_officiel,
                req_body=data_json,
                req_headers=headers,
                method='POST',
                on_success=self.envoi_reussi,
                on_error=self.envoi_echoue,
                on_failure=self.envoi_echoue
            )
        except Exception as e:
            print(f"Erreur lors de la préparation de l'envoi : {e}")
            self._envoi_en_cours = False

    def envoi_reussi(self, req, resultat):
        self._envoi_en_cours = False
        if self.file_attente_avis:
            self.file_attente_avis.pop(0)
            self.sauvegarder_donnees_locales()
            print("Envoi réussi et liste mise à jour.")

    def envoi_echoue(self, req, erreur):
        self._envoi_en_cours = False
        print(f"Échec de l'envoi : {erreur}")

    def generer_question_examen(self):
        if self.btn_parametres in self.info_layout.children:
            self.info_layout.remove_widget(self.btn_parametres)

        self.interaction_layout.clear_widgets()
        self._disposition_question()

        chapitre_cible = self.examen_questions[self.examen_index_actuel]
        self.chapitre_en_cours = chapitre_cible
        self.sauvegarder_donnees_locales()

        self.info_label.text = f"MODE EXAMEN\n Question {self.examen_index_actuel + 1}/10"

        q = MoteurMathematique.generer_question(
            self.classe_actuelle, chapitre_cible,
            index_grade=self.determiner_rang_et_details()[3],
            niveau_profil=self.niveau_profil,
        )

        self.question_courante = q
        self.enonce_courant = q["enonce"]
        self.bonne_reponse = q["options_txt"][q["index_correct"]]
        self.index_correct = q["index_correct"]
        self.explication_erreur = q.get("explication_txt", "")

        self._construire_zone_quiz(q, f"Question {self.examen_index_actuel + 1}/10",
                                   self.valider_choix_examen_par_index, avec_explication=False)

    def valider_choix_examen_par_index(self, index_choisi):
        q = self.question_courante
        valide = 0 <= index_choisi < len(q["options"])
        est_correct = (index_choisi == q["index_correct"])
        self.examen_reponses_eleve.append({
            "enonce": q["enonce"],
            "choix": q["options"][index_choisi] if valide else "—",
            "bonne": q["options"][q["index_correct"]],
            "explication": q.get("explication", ""),
            "ok": est_correct,
        })
        if est_correct:
            self.score += 1

        self.enregistrer_statistique_reponse(self.chapitre_en_cours, est_correct)
        self.examen_index_actuel += 1
        self.locky_signal("reponse_notee")

        if self.examen_index_actuel < 10:
            self.generer_question_examen()
        else:
            self.arreter_chrono()
            self.terminer_et_afficher_bilan_examen()

    def terminer_et_afficher_bilan_examen(self):
        self.arreter_chrono()
        self.chrono_label.text = "FIN"

        note_sur_20 = (self.score / 10) * 20
        self.info_label.text = f"Bilan Examen\nNote : {note_sur_20:.1f}/20"
        self.locky_noter_examen(note_sur_20)
        self.locky_signal("bilan_examen_top" if note_sur_20 >= 16 else "bilan_examen_ok" if note_sur_20 >= 10 else "bilan_examen_bas",
                          note=f"{note_sur_20:.1f}")

        if note_sur_20 >= 16:
            self.points_de_rang += 6
            mention = "EXCELLENT TRAVAIL"
        elif note_sur_20 >= 10:
            self.points_de_rang += 2
            mention = "MOYENNE VALIDÉE"
        else:
            self.points_de_rang = max(0, self.points_de_rang - 4)
            mention = "RÉTROGRADATION"

        self.historique_scores.append(self.points_de_rang)
        self.sauvegarder_donnees_locales()
        rang_actuel = self.obtenir_rang_actuel()

        self.interaction_layout.clear_widgets()
        self._disposition_question()
        zone = BoxLayout(orientation='vertical', size_hint=(1, 1), spacing=dp(6))

        _, rp_c, s_r, _ = self.determiner_rang_et_details()
        valeur_jauge = min(100, int((float(rp_c) / float(s_r)) * 100))
        entete = BoxLayout(orientation='vertical', size_hint=(1, None), height=dp(70), padding=[dp(10), 0])
        entete.add_widget(Label(text=f"{mention}  |  GRADE : {rang_actuel}  |  {self.points_de_rang} PR",
                                font_size='14sp', bold=True, halign='center'))
        entete.add_widget(ProgressBar(max=100, value=valeur_jauge, size_hint=(1, None), height=dp(18)))
        zone.add_widget(entete)

        # corrections détaillées : rendu mathématique complet (énoncés, réponses, démonstrations)
        cartes = [("Résultat", f"{self.nom_utilisateur} : {note_sur_20:.1f}/20", "")]
        for i, r in enumerate(self.examen_reponses_eleve):
            corps = f"{r['enonce']}\n\nTa réponse : {r['choix']}"
            if r["ok"]:
                titre = f"Question {i + 1} · Correct"
            else:
                titre = f"Question {i + 1} · À revoir"
                corps += f"\nRéponse attendue : {r['bonne']}"
                if r["explication"]:
                    corps += f"\n\nDémonstration :\n{r['explication']}"
            cartes.append((titre, corps, "ok" if r["ok"] else "ko"))
        web = AndroidMathWebView(size_hint=(1, 1))
        web.set_document("Corrections de l'examen", cartes)
        zone.add_widget(web)

        barre = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(50), spacing=dp(10))
        btn_menu = Button(text="« Retour au menu", halign='center', valign='middle', background_color=(0.75, 0.2, 0.2, 1),
                          font_size='18sp', bold=True)
        btn_menu.bind(on_press=lambda x: self.afficher_menu_principal_modes())
        barre.add_widget(btn_menu)
        zone.add_widget(barre)
        self.interaction_layout.add_widget(zone)

    def afficher_menu_ia_parametres(self, instance):
        if self.page_ia_classes():
            return
        if hasattr(self, 'info_layout') and hasattr(self, 'btn_parametres'):
            if self.btn_parametres in self.info_layout.children:
                self.info_layout.remove_widget(self.btn_parametres)

        self.nettoyer_boutons_bas()
        self.scroll_texte.size_hint_y = 0.2
        self.scroll_interaction.size_hint_y = 0.8
        self.interaction_layout.clear_widgets()

        self.info_label.text = "Assistant IA - Étape 1"
        self.question_label.text = f"Salut {getattr(self, 'nom_utilisateur', 'Élève')}, sélectionne d'abord ta classe :"

        classes_disponibles = ["6ème", "5ème", "4ème", "3ème", "2nde", "1ére", "Terminale", "1ére année", "2éme année"]
        for c in classes_disponibles:
            btn = Button(
                text=f"Classe : {c}",
                font_size='18sp',
                bold=True,
                text_size=(1 * Window.width - dp(20), None),
                halign='center',
                valign='middle',
                background_color=(0, 0, 0, 0),
                size_hint_y=None,
                height=dp(50)
            )
            btn.bind(on_press=lambda instance, c_val=c: self.enregistrer_et_continuer(c_val))
            self.interaction_layout.add_widget(btn)
            with btn.canvas.before:
                Color(0, 0, 0, 0.3)
                btn.ombre = RoundedRectangle(pos=(btn.x + dp(17), btn.y - dp(17)), size=btn.size, radius=[dp(27)])
                Color(0.14, 0.09, 0.32, 1)
                btn.fond = RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(27)])
                btn.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
                btn.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_retour = Button(
            text="« Retour au menu",
            font_size='18sp',
            bold=True,
            text_size=(1 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            background_color=(0, 0, 0, 0),
            size_hint_y=None,
            height=dp(50)
        )
        btn_retour.bind(on_press=lambda x: self.afficher_menu_principal_modes())
        self.interaction_layout.add_widget(btn_retour)
        with btn_retour.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_retour.ombre = RoundedRectangle(pos=(btn_retour.x + dp(17), btn_retour.y - dp(17)), size=btn_retour.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour.fond = RoundedRectangle(pos=btn_retour.pos, size=btn_retour.size, radius=[dp(27)])
            btn_retour.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        if getattr(self, 'btn_menu_ia', None) is not None and self.btn_menu_ia.parent:
            self.btn_menu_ia.parent.remove_widget(self.btn_menu_ia)
        self.btn_menu_ia = self.creer_icone_ia(self.ouvrir_panneau_menu_ia)
        self.info_layout.add_widget(self.btn_menu_ia)      # dans l'en-tête : plus de chevauchement avec la bannière réseau

    def enregistrer_et_continuer(self, classe_choisie):
        self.classe_choisie = classe_choisie
        self.etape_selection_mode(classe_choisie)

    def ouvrir_panneau_menu_ia(self, instance):
        self.locky_signal("ia")
        if self.page_menu_ia():
            return
        if hasattr(self, 'layout_panneau_menu') and self.layout_panneau_menu in self.root_layout.children:
            return
        self.layout_panneau_menu = FloatLayout()

        with self.layout_panneau_menu.canvas.before:
            Color(0, 0, 0, 0.98)
            self.rect_panneau = Rectangle(size=(Window.width * 0.5, Window.height), pos=(0, 0))

        lbl_titre_menu = Label(
            text="MENU RAPIDE",
            font_size='18sp',
            text_size=(0.5 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            bold=True,
            size_hint=(0.5, None),
            height=dp(50),
            pos_hint={'top': 0.9, 'x': 0}
        )
        self.layout_panneau_menu.add_widget(lbl_titre_menu)

        btn_requete_libre = Button(
            text="Requête & Idée personnelle",
            font_size='18sp',
            bold=True,
            text_size=(0.4 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            size_hint=(0.4, None),
            height=dp(50),
            pos_hint={'center_x': 0.25, 'top': 0.63},
            background_color=(0, 0, 0, 0)
        )
        btn_requete_libre.bind(on_press=lambda x: [self.fermer_panneau_menu_ia(None), self.afficher_formulaire_requete_libre(None)])
        self.layout_panneau_menu.add_widget(btn_requete_libre)
        with btn_requete_libre.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_requete_libre.ombre = RoundedRectangle(pos=(btn_requete_libre.x + dp(17), btn_requete_libre.y - dp(17)), size=btn_requete_libre.size, radius=[dp(27)])
            Color(0.831, 0.682, 0.216, 1)
            btn_requete_libre.fond = RoundedRectangle(pos=btn_requete_libre.pos, size=btn_requete_libre.size, radius=[dp(27)])
            btn_requete_libre.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_requete_libre.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_accueil = Button(
            text=" Accueil",
            font_size='18sp',
            text_size=(0.4 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            bold=True,
            size_hint=(0.4, None),
            height=dp(50),
            pos_hint={'center_x': 0.25, 'top': 0.75},
            background_color=(0, 0, 0, 0)
        )
        btn_accueil.bind(on_press=lambda x: [self.fermer_panneau_menu_ia(None), self.afficher_menu_principal_modes()])
        self.layout_panneau_menu.add_widget(btn_accueil)
        with btn_accueil.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_accueil.ombre = RoundedRectangle(pos=(btn_accueil.x + dp(17), btn_accueil.y - dp(17)), size=btn_accueil.size, radius=[dp(27)])
            Color(0.2, 0.7, 0.4, 1)
            btn_accueil.fond = RoundedRectangle(pos=btn_accueil.pos, size=btn_accueil.size, radius=[dp(27)])
            btn_accueil.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_accueil.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_fermer_menu = Button(
            text=" Fermer",
            font_size='16sp',
            text_size=(0.4 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            bold=True,
            size_hint=(0.4, None),
            height=dp(50),
            pos_hint={'center_x': 0.25, 'top': 0.2},
            background_color=(0, 0, 0, 0)
        )
        btn_fermer_menu.bind(on_press=self.fermer_panneau_menu_ia)
        self.layout_panneau_menu.add_widget(btn_fermer_menu)
        with btn_fermer_menu.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_fermer_menu.ombre = RoundedRectangle(pos=(btn_fermer_menu.x + dp(17), btn_fermer_menu.y - dp(17)), size=btn_fermer_menu.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_fermer_menu.fond = RoundedRectangle(pos=btn_fermer_menu.pos, size=btn_fermer_menu.size, radius=[dp(27)])
            btn_fermer_menu.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_fermer_menu.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        self.root_layout.add_widget(self.layout_panneau_menu)

    def fermer_panneau_menu_ia(self, instance):
        if hasattr(self, 'layout_panneau_menu') and self.layout_panneau_menu in self.root_layout.children:
            self.root_layout.remove_widget(self.layout_panneau_menu)
            del self.layout_panneau_menu

    def afficher_formulaire_requete_libre(self, instance):
        if self.page_requete_libre():
            return
        self.historique_dialogue = []

        self.nettoyer_boutons_bas()
        self.interaction_layout.clear_widgets()

        self.info_label.text = "Requêtes & Suggestions Libres"
        self.question_label.text = "Tape ton sujet, chapitre ou question, puis choisis la catégorie :"

        self.saisie_requete_libre = TextInput(
            text='',
            hint_text="Ex: Intégrales, thermodynamique, ou question précise...",
            font_size='16sp',
            size_hint_y=None,
            height=dp(50),
            multiline=False
        )
        self.interaction_layout.add_widget(self.saisie_requete_libre)

        self.categorie_selectionnee = ""
        categories = ["Résumé du chapitre", "Question", "Infos sur la matière", "Infos du chapitre", "Autre"]
        self.boutons_categories = []

        for cat in categories:
            est_coche = (cat == self.categorie_selectionnee)
            img_fond = 'icone_appli/box_cocher.png' if est_coche else 'icone_appli/box_non_cocher.png'

            btn_cat = Button(
                text=f"    {cat}",
                font_size='12sp',
                bold=True,
                text_size=(1 * Window.width - dp(20), None),
                halign='left',
                valign='middle',
                size_hint_y=None,
                height=dp(50),
                background_normal=img_fond,
                background_down=img_fond
            )
            btn_cat.bind(texture_size=lambda s, t: setattr(s, 'text_size', (s.width - dp(40), s.height)))
            btn_cat.categorie_nom = cat
            btn_cat.bind(on_press=self.selectionner_categorie_libre)
            self.boutons_categories.append(btn_cat)
            self.interaction_layout.add_widget(btn_cat)

        btn_envoyer = Button(
            text="Envoyer ma demande",
            font_size='18sp',
            bold=True,
            size_hint_y=None,
            height=dp(50),
            background_color=(0, 0, 0, 0)
        )
        btn_envoyer.bind(on_press=self.envoyer_requete_utilisateur_api)
        self.interaction_layout.add_widget(btn_envoyer)

        with btn_envoyer.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_envoyer.ombre = RoundedRectangle(pos=(btn_envoyer.x + dp(17), btn_envoyer.y - dp(17)), size=btn_envoyer.size, radius=[dp(27)])
            Color(0.2, 0.7, 0.4, 1)
            btn_envoyer.fond = RoundedRectangle(pos=btn_envoyer.pos, size=btn_envoyer.size, radius=[dp(27)])
            btn_envoyer.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_envoyer.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_retour = Button(
            text="« Retour",
            font_size='18sp',
            bold=True,
            size_hint_y=None,
            height=dp(50),
            background_color=(0, 0, 0, 0)
        )
        btn_retour.bind(on_press=lambda x: self.etape_selection_mode(getattr(self, 'classe_choisie', '')))
        self.interaction_layout.add_widget(btn_retour)

        with btn_retour.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_retour.ombre = RoundedRectangle(pos=(btn_retour.x + dp(17), btn_retour.y - dp(17)), size=btn_retour.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour.fond = RoundedRectangle(pos=btn_retour.pos, size=btn_retour.size, radius=[dp(27)])
            btn_retour.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

    def selectionner_categorie_libre(self, instance):
        self.categorie_selectionnee = instance.categorie_nom
        for b in self.boutons_categories:
            if b.categorie_nom == self.categorie_selectionnee:
                b.background_normal = 'icone_appli/box_cocher.png'
                b.background_down = 'icone_appli/box_cocher.png'
            else:
                b.background_normal = 'icone_appli/box_non_cocher.png'
                b.background_down = 'icone_appli/box_non_cocher.png'

    def envoyer_requete_utilisateur_api(self, instance):
        texte_utilisateur = self.saisie_requete_libre.text.strip()
        if not texte_utilisateur:
            self.question_label.text = "Veuillez saisir un texte avant d'envoyer !"
            return

        if not hasattr(self, 'historique_requetes_temps'):
            self.historique_requetes_temps = []

        temps_actuel = time.time()
        self.historique_requetes_temps = [t for t in self.historique_requetes_temps if temps_actuel - t < 60]

        if len(self.historique_requetes_temps) >= 8:
            self.question_label.text = "Doucement ! Tu as atteint la limite de 8 requêtes par minute. Attends un peu."
            return

        self.historique_requetes_temps.append(temps_actuel)

        self.historique_dialogue = [{"role": "user", "texte": texte_utilisateur}]

        url = self.url_api("/api/avis")

        donnees = {
            "profil": {
                "utilisateur": getattr(self, 'nom_utilisateur', ''),
                "identifiant": getattr(self, 'identifiant_joueur', ''),
                "sexe": getattr(self, 'sexe_utilisateur', ''),
                "classe": getattr(self, 'classe_utilisateur', getattr(self, 'classe_choisie', '')),
                "niveau_utilisateur": getattr(self, 'niveau_utilisateur', ''),
                "niveau_profil_xp": getattr(self, 'niveau_profil', 1),
                "points_de_rang": getattr(self, 'points_de_rang', 0),
                "grade_actuel": self.obtenir_rang_actuel() if hasattr(self, 'obtenir_rang_actuel') else "Bronze I"
            },
            "categorie": self.categorie_selectionnee,
            "requete": texte_utilisateur
        }

        headers = self.en_tetes_api()

        UrlRequest(
            url,
            req_body=json.dumps(donnees),
            req_headers=headers,
            method='POST',
            on_error=lambda req, err: setattr(self.question_label, 'text', f"Erreur d'envoi : {err}")
        )

        self.question_label.text = f"L'IA traite ta demande ({self.categorie_selectionnee})...\nSujet : {texte_utilisateur}"
        self.generer_reponse_ia_libre(texte_utilisateur, self.categorie_selectionnee)

    def generer_reponse_ia_libre(self, requete, categorie):
        self.interaction_layout.clear_widgets()
        self.info_label.text = f"Requête Libre - {categorie}"
        self.question_label.text = f"Génération en cours pour '{requete}' dans la catégorie [{categorie}]..."

        url = self.url_api("/api/requete_libre")

        donnees_requete = {
            "utilisateur": getattr(self, 'nom_utilisateur', ''),
            "identifiant": getattr(self, 'identifiant_joueur', ''),
            "classe": getattr(self, 'classe_utilisateur', getattr(self, 'classe_choisie', '')),
            "niveau_utilisateur": getattr(self, 'niveau_utilisateur', ''),
            "grade_actuel": self.obtenir_rang_actuel() if hasattr(self, 'obtenir_rang_actuel') else "Bronze I",
            "chapitre": requete,
            "mode": categorie
        }

        headers = self.en_tetes_api()

        UrlRequest(
            url,
            req_body=json.dumps(donnees_requete),
            req_headers=headers,
            method='POST',
            on_success=lambda req, res: self.afficher_discussion_ia(res, requete, categorie),
            on_error=lambda req, err: setattr(self.question_label, 'text', f'Erreur génération IA : {err}')
        )

        btn_retour = Button(
            text="« Retour",
            font_size='18sp',
            bold=True,
            size_hint_y=None,
            height=dp(50),
            background_color=(0, 0, 0, 0)
        )
        btn_retour.bind(on_press=lambda x: self.afficher_formulaire_requete_libre(None))
        self.interaction_layout.add_widget(btn_retour)

        with btn_retour.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_retour.ombre = RoundedRectangle(pos=(btn_retour.x + dp(17), btn_retour.y - dp(17)), size=btn_retour.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour.fond = RoundedRectangle(pos=btn_retour.pos, size=btn_retour.size, radius=[dp(27)])
            btn_retour.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

    def afficher_discussion_ia(self, resultat, requete_initiale, categorie):
        if isinstance(resultat, str):
            try:
                resultat = json.loads(resultat)
            except Exception:
                resultat = {"reponse": resultat}

        reponse_texte = resultat.get("reponse", resultat.get("enonce", "Aucune réponse générée."))

        if not hasattr(self, 'historique_dialogue') or not self.historique_dialogue:
            self.historique_dialogue = [
                {"role": "user", "texte": requete_initiale},
                {"role": "ia", "texte": reponse_texte}
            ]
        elif len(self.historique_dialogue) == 1 and self.historique_dialogue[0]["role"] == "user":
            self.historique_dialogue.append({"role": "ia", "texte": reponse_texte})

        self.info_label.text = f"Requête Libre - {categorie}"
        self.question_label.text = ""
        self.interaction_layout.clear_widgets()
        self._disposition_question()               # la discussion occupe tout l'espace libre (rendu mathématique)
        self._chat_attente = False

        zone = BoxLayout(orientation='vertical', size_hint=(1, 1), spacing=dp(6))
        self.web_chat = AndroidMathWebView(size_hint=(1, 1))
        zone.add_widget(self.web_chat)

        self.box_saisie = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(48), spacing=dp(5))
        self.input_relance = TextInput(hint_text="Poser une question de suivi...", multiline=True,
                                       font_size='14sp', size_hint=(0.75, 1))
        btn_relancer = Button(text="Envoyer", font_size='14sp', bold=True, size_hint=(0.25, 1),
                              background_color=(0.2, 0.7, 0.4, 1))
        btn_relancer.bind(on_press=lambda inst: self.envoyer_relance_directe(requete_initiale, categorie))
        self.box_saisie.add_widget(self.input_relance)
        self.box_saisie.add_widget(btn_relancer)
        zone.add_widget(self.box_saisie)
        zone.add_widget(self._barre_boutons([("« Retour aux requêtes", (0.75, 0.2, 0.2, 1),
                                              lambda: self.afficher_formulaire_requete_libre(None))]))
        self.interaction_layout.add_widget(zone)

        self.rafraichir_bulles_dialogue()

    def rafraichir_bulles_dialogue(self):
        """Redessine toute la discussion dans une page KaTeX (formules en rendu mathématique, défilement automatique en bas)."""
        web = getattr(self, 'web_chat', None)
        if web is None:
            return
        cartes = [("Vous" if m["role"] == "user" else "IA", texte_vers_latex(m["texte"]), "moi" if m["role"] == "user" else "ia")
                  for m in self.historique_dialogue]
        if getattr(self, '_chat_attente', False):
            cartes.append(("IA", "Génération en cours...", "ia"))
        web.set_document("Discussion avec l'IA", cartes, defiler_bas=True)

    def envoyer_relance_directe(self, requete_initiale, categorie):
        txt = self.input_relance.text.strip()
        if not txt:
            return

        self.historique_dialogue.append({"role": "user", "texte": txt})
        self._chat_attente = True
        self.input_relance.text = ""
        self.rafraichir_bulles_dialogue()

        contexte_global = f"Catégorie: {categorie}\nSujet initial: {requete_initiale}\n\n--- Historique ---\n"
        for item in self.historique_dialogue:
            if item.get("erreur"):
                continue
            role_nom = "Utilisateur" if item["role"] == "user" else "Assistant IA"
            contexte_global += f"{role_nom}: {item['texte']}\n"

        contexte_global += "\nConsigne: Réponds à la dernière intervention en tenant compte du contexte."

        url = self.url_api("/api/requete_libre")
        donnees = json.dumps({
            "utilisateur": getattr(self, 'nom_utilisateur', ''),
            "identifiant": getattr(self, 'identifiant_joueur', ''),
            "classe": getattr(self, 'classe_utilisateur', getattr(self, 'classe_choisie', '')),
            "niveau_utilisateur": getattr(self, 'niveau_utilisateur', ''),
            "grade_actuel": self.obtenir_rang_actuel() if hasattr(self, 'obtenir_rang_actuel') else "Bronze I",
            "chapitre": contexte_global,
            "mode": categorie
        })

        headers = self.en_tetes_api()

        UrlRequest(
            url,
            req_body=donnees,
            req_headers=headers,
            method='POST',
            on_success=lambda req, res: self.ajouter_reponse_au_chat(res),
            on_error=lambda req, err: self.afficher_erreur_chat(err),
            on_failure=lambda req, res: self.afficher_erreur_chat(res)
        )

    def ajouter_reponse_au_chat(self, resultat):
        self._chat_attente = False

        if isinstance(resultat, str):
            try:
                resultat = json.loads(resultat)
            except Exception:
                resultat = {"reponse": resultat}

        if isinstance(resultat, dict):
            reponse = resultat.get("reponse") or resultat.get("enonce") or resultat.get("message")
            if not reponse:
                reponse = str(resultat)
        else:
            reponse = str(resultat)

        self.historique_dialogue.append({"role": "ia", "texte": reponse})
        self.rafraichir_bulles_dialogue()

    def afficher_erreur_chat(self, erreur):
        self._chat_attente = False
        msg = "Erreur de connexion au serveur"
        if isinstance(erreur, dict):
            msg = erreur.get("message") or erreur.get("reponse") or msg
        elif isinstance(erreur, str):
            msg = erreur
        self.historique_dialogue.append({"role": "ia", "texte": f"⚠ {msg}", "erreur": True})
        self.rafraichir_bulles_dialogue()

    def etape_selection_mode(self, classe_choisie):
        self.nettoyer_boutons_bas()

        self.classe_choisie = classe_choisie
        self.classe_actuelle = classe_choisie
        if self.page_ia_modes(classe_choisie):
            return

        self.interaction_layout.clear_widgets()

        self.info_label.text = "Assistant IA - Choix du Mode"

        self.question_label.text = f"Choisis le mode de travail pour la classe {self.classe_choisie} :"

        btn_ent = Button(
            text="Mode Entraînement",
            font_size='18sp',
            bold=True,
            text_size=(1 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            background_color=(0, 0, 0, 0),
            size_hint_y=None,
            height=dp(50)
        )
        btn_ent.bind(on_press=lambda x: self.lancer_mode_entrainement())
        self.interaction_layout.add_widget(btn_ent)
        with btn_ent.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_ent.ombre = RoundedRectangle(pos=(btn_ent.x + dp(17), btn_ent.y - dp(17)), size=btn_ent.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_ent.fond = RoundedRectangle(pos=btn_ent.pos, size=btn_ent.size, radius=[dp(27)])
            btn_ent.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_ent.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_exam = Button(
            text=" Mode Examen",
            font_size='18sp',
            bold=True,
            text_size=(1 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            background_color=(0, 0, 0, 0),
            size_hint_y=None,
            height=dp(50)
        )
        btn_exam.bind(on_press=lambda x: self.etape_sous_menu_examen())
        self.interaction_layout.add_widget(btn_exam)
        with btn_exam.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_exam.ombre = RoundedRectangle(pos=(btn_exam.x + dp(17), btn_exam.y - dp(17)), size=btn_exam.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_exam.fond = RoundedRectangle(pos=btn_exam.pos, size=btn_exam.size, radius=[dp(27)])
            btn_exam.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_exam.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_retour = Button(
            text="« Retour",
            font_size='18sp',
            bold=True,
            text_size=(1 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            background_color=(0, 0, 0, 0),
            size_hint_y=None,
            height=dp(50)
        )
        btn_retour.bind(on_press=lambda x: self.afficher_menu_ia_parametres(None))
        self.interaction_layout.add_widget(btn_retour)
        with btn_retour.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_retour.ombre = RoundedRectangle(pos=(btn_retour.x + dp(17), btn_retour.y - dp(17)), size=btn_retour.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour.fond = RoundedRectangle(pos=btn_retour.pos, size=btn_retour.size, radius=[dp(27)])
            btn_retour.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

    def etape_sous_menu_examen(self):
        if self.page_ia_examen():
            return
        self.interaction_layout.clear_widgets()
        self.info_label.text = "Mode Examen - Type d'épreuve"
        self.question_label.text = "Choisis le format de l'examen :"

        btn_simple = Button(
            text="Examen Simple ",
            font_size='18sp',
            bold=True,
            text_size=(1 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            background_color=(0, 0, 0, 0),
            size_hint_y=None,
            height=dp(50)
        )
        btn_simple.bind(on_press=lambda x: self.etape_choix_nombre_questions())
        self.interaction_layout.add_widget(btn_simple)
        with btn_simple.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_simple.ombre = RoundedRectangle(pos=(btn_simple.x + dp(17), btn_simple.y - dp(17)), size=btn_simple.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_simple.fond = RoundedRectangle(pos=btn_simple.pos, size=btn_simple.size, radius=[dp(27)])
            btn_simple.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_simple.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_sujet = Button(
            text="Sujet Type Contrôle Officiel ",
            font_size='18sp',
            bold=True,
            text_size=(1 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            background_color=(0, 0, 0, 0),
            size_hint_y=None,
            height=dp(50)
        )
        btn_sujet.bind(on_press=lambda x: self.lancer_generation_sujet_entier())
        self.interaction_layout.add_widget(btn_sujet)
        with btn_sujet.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_sujet.ombre = RoundedRectangle(pos=(btn_sujet.x + dp(17), btn_sujet.y - dp(17)), size=btn_sujet.size, radius=[dp(27)])
            Color(0.14, 0.09, 0.32, 1)
            btn_sujet.fond = RoundedRectangle(pos=btn_sujet.pos, size=btn_sujet.size, radius=[dp(27)])
            btn_sujet.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_sujet.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_retour = Button(
            text="« Retour",
            font_size='18sp',
            bold=True,
            text_size=(1 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            background_color=(0, 0, 0, 0),
            size_hint_y=None,
            height=dp(50)
        )
        btn_retour.bind(on_press=lambda x: self.etape_selection_mode(self.classe_choisie))
        self.interaction_layout.add_widget(btn_retour)
        with btn_retour.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_retour.ombre = RoundedRectangle(pos=(btn_retour.x + dp(17), btn_retour.y - dp(17)), size=btn_retour.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour.fond = RoundedRectangle(pos=btn_retour.pos, size=btn_retour.size, radius=[dp(27)])
            btn_retour.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

    def etape_choix_nombre_questions(self):
        if self.page_ia_nombre():
            return
        self.interaction_layout.clear_widgets()
        self.info_label.text = "Examen Simple - Longueur"
        self.question_label.text = "Combien de questions souhaites-tu pour cet examen ?"

        for nb in [10, 20]:
            btn_nb = Button(
                text=f" {nb} Questions",
                font_size='18sp',
                bold=True,
                text_size=(1 * Window.width - dp(20), None),
                halign='center',
                valign='middle',
                background_color=(0, 0, 0, 0),
                size_hint_y=None,
                height=dp(50)
            )
            btn_nb.bind(on_press=lambda x, n=nb: self.lancer_examen_simple(n))
            self.interaction_layout.add_widget(btn_nb)
            with btn_nb.canvas.before:
                Color(0, 0, 0, 0.3)
                btn_nb.ombre = RoundedRectangle(pos=(btn_nb.x + dp(17), btn_nb.y - dp(17)), size=btn_nb.size, radius=[dp(27)])
                Color(0.14, 0.09, 0.32, 1)
                btn_nb.fond = RoundedRectangle(pos=btn_nb.pos, size=btn_nb.size, radius=[dp(27)])
                btn_nb.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
                btn_nb.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

        btn_retour = Button(
            text="« Retour",
            font_size='18sp',
            bold=True,
            text_size=(1 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            background_color=(0, 0, 0, 0),
            size_hint_y=None,
            height=dp(50))
        btn_retour.bind(on_press=lambda x: self.etape_sous_menu_examen())
        self.interaction_layout.add_widget(btn_retour)
        with btn_retour.canvas.before:
            Color(0, 0, 0, 0.3)
            btn_retour.ombre = RoundedRectangle(pos=(btn_retour.x + dp(17), btn_retour.y - dp(17)), size=btn_retour.size, radius=[dp(27)])
            Color(0.75, 0.2, 0.2, 1)
            btn_retour.fond = RoundedRectangle(pos=btn_retour.pos, size=btn_retour.size, radius=[dp(27)])
            btn_retour.bind(pos=lambda inst, val: setattr(inst.fond, 'pos', val) or setattr(inst.ombre, 'pos', (val[0] + dp(3), val[1] - dp(3))))
            btn_retour.bind(size=lambda inst, val: setattr(inst.fond, 'size', val) or setattr(inst.ombre, 'size', val))

    def lancer_mode_entrainement(self):
        self.score_session = 0
        self.total_questions_session = 0
        self.requeter_ia_generer("Entraînement")

    def lancer_examen_simple(self, nb_questions):
        self.max_questions_examen = nb_questions
        self.index_examen_actuel = 0
        self.score_examen = 0
        self.historique_examen = []
        self.requeter_ia_generer("Examen Simple")

    def lancer_generation_sujet_entier(self):
        self.interaction_layout.clear_widgets()
        self.info_label.text = "Sujet Officiel - Math Quiz Comores"
        self.question_label.text = f"Génération d'un sujet complet signé *Math Quiz Comores* pour la classe de {self.classe_actuelle}, cher {self.nom_utilisateur}..."
        self.appeler_api_flask(mode="Sujet Complet")

    def requeter_ia_generer(self, mode_str):
        # on sort de la page plein écran (si on y était) pour afficher le message d'attente
        self._disposition_standard()
        self.scroll_texte.size_hint_y = 0.3
        self.scroll_interaction.size_hint_y = 0.7
        if self.question_label.parent is not self.scroll_texte:
            self.scroll_texte.clear_widgets()
            if self.question_label.parent:
                self.question_label.parent.remove_widget(self.question_label)
            self.scroll_texte.add_widget(self.question_label)
        self.interaction_layout.clear_widgets()
        self.info_label.text = f"Génération IA - {mode_str}"

        if mode_str == "Examen Simple":
            self.index_examen_actuel += 1
            self.question_label.text = f"Question {self.index_examen_actuel}/{self.max_questions_examen} en cours de génération..."
        else:
            self.question_label.text = f"Génération par l'IA d'une question d'entraînement..."

        self.appeler_api_flask(mode=mode_str)

    def appeler_api_flask(self, mode):
        url = self.url_api("/api/generer_question")

        classe = getattr(self, 'classe_choisie', '') or getattr(self, 'classe_actuelle', '')
        niveau = getattr(self, 'niveau_choisie', '') or classe
        chapitre = getattr(self, 'chapitre_en_cours', '')

        donnees_requete = {
            "niveau": niveau,
            "classe": classe,
            "chapitre": chapitre,
            "mode": mode
        }
        headers = self.en_tetes_api()

        UrlRequest(
            url,
            req_body=json.dumps(donnees_requete),
            req_headers=headers,
            method='POST',
            on_success=self.recevoir_et_afficher_ia,
            on_error=lambda req, err: setattr(self.question_label, 'text', f'Erreur réseau : {err}'),
            on_failure=lambda req, res: setattr(self.question_label, 'text', f'Échec serveur : {res}')
        )

        btn_retour = Button(
            text="« Retour",
            font_size='18sp',
            bold=True,
            text_size=(1 * Window.width - dp(20), None),
            halign='center',
            valign='middle',
            background_color=(0.75, 0.2, 0.2, 1),
            size_hint_y=None,
            height=dp(50)
        )
        btn_retour.bind(on_press=lambda x: self.afficher_menu_ia_parametres(None))
        self.interaction_layout.add_widget(btn_retour)

    def recevoir_et_afficher_ia(self, req, resultat):
        if isinstance(resultat, str):
            try:
                resultat = json.loads(resultat)
            except Exception:
                resultat = {"enonce": resultat}

        # les formules écrites en texte brut (x², √x, a/b ...) sont converties en LaTeX : rendu mathématique garanti
        self.enonce_actuel = texte_vers_latex(str(resultat.get("enonce", "Erreur : aucune donnée reçue")))
        self.bonne_reponse_ia = texte_vers_latex(str(resultat.get("bonne_reponse", ""))).strip()
        self.options_ia = [texte_vers_latex(str(o)) for o in resultat.get("options", [])]
        self.explication_ia = texte_vers_latex(str(resultat.get("explication", "Aucune explication fournie.")))
        retour_ia = lambda: self.afficher_menu_ia_parametres(None)

        if "Sujet Complet" in getattr(self.info_label, 'text', ''):
            self._page_math(f"Sujet · {self.classe_actuelle}", [("Sujet", self.enonce_actuel, "")],
                            [(" Retour Assistant IA", (0.75, 0.2, 0.2, 1), retour_ia)])
            return

        if not self.options_ia:
            # IA indisponible / erreur serveur : message (avec rendu mathématique) + bouton retour
            self._page_math("Assistant IA", [("Message", self.enonce_actuel, "ko")],
                            [("« Retour", (0.75, 0.2, 0.2, 1), retour_ia)])
            return

        max_exam = getattr(self, 'max_questions_examen', 0)
        index_exam = getattr(self, 'index_examen_actuel', 0)
        examen = (max_exam > 0 and index_exam <= max_exam)
        titre = f"Examen IA · Q{index_exam}/{max_exam}" if examen else "Entraînement IA"
        q = {"enonce": self.enonce_actuel, "options": self.options_ia, "explication": self.explication_ia}

        def choisi(i):
            if 0 <= i < len(self.options_ia):
                self.verifier_reponse_interactive(self.options_ia[i])

        # page KaTeX plein écran : énoncé + propositions cliquables (rendu mathématique), bouton retour en bas
        self.question_label.text = ""
        self.interaction_layout.clear_widgets()
        self._disposition_question()
        self._construire_zone_quiz(q, titre, choisi, avec_explication=False,
                                   boutons=[("« Retour", (0.75, 0.2, 0.2, 1), retour_ia)])

    def verifier_reponse_interactive(self, choix_utilisateur):
        try:
            bonne_reponse = getattr(self, 'bonne_reponse_ia', '').strip()
            enonce = getattr(self, 'enonce_actuel', '')
            explication = getattr(self, 'explication_ia', 'Aucune explication disponible.')
            nom = getattr(self, 'nom_utilisateur', 'Élève')
            est_correct = (str(choix_utilisateur).strip() == bonne_reponse)
            retour_ia = lambda: self.afficher_menu_ia_parametres(None)

            max_exam = getattr(self, 'max_questions_examen', 0)
            index_exam = getattr(self, 'index_examen_actuel', 0)
            is_mode_examen = (max_exam > 0 and index_exam <= max_exam)

            if not is_mode_examen:
                self.total_questions_session = getattr(self, 'total_questions_session', 0) + 1
                if est_correct:
                    self.score_session = getattr(self, 'score_session', 0) + 1
                note_sur_20 = (self.score_session / self.total_questions_session) * 20

                cartes = [("Résultat", f"EXCELLENT TRAVAIL, {nom} !" if est_correct else f"Dommage {nom}, c'est une erreur.",
                           "ok" if est_correct else "ko"),
                          ("Question posée", enonce, "")]
                if not est_correct:
                    cartes.append(("Bonne réponse", bonne_reponse, ""))
                    cartes.append(("Explication", explication, ""))
                cartes.append(("Note actuelle", f"{note_sur_20:.2f} / 20", ""))
                self._page_math("Correction", cartes, [
                    ("« Retour", (0.75, 0.2, 0.2, 1), retour_ia),
                    ("Question suivante »" if est_correct else "Continuer »", (0.2, 0.7, 0.4, 1),
                     lambda: self.requeter_ia_generer("Entraînement"))])
                return

            self.score_examen = getattr(self, 'score_examen', 0)
            if est_correct:
                self.score_examen += 1
            if not hasattr(self, 'historique_examen'):
                self.historique_examen = []
            self.historique_examen.append({
                "question": enonce,
                "choix": choix_utilisateur,
                "bonne_reponse": bonne_reponse,
                "correct": est_correct,
                "explication": explication
            })

            if self.index_examen_actuel < self.max_questions_examen:
                self.requeter_ia_generer("Examen Simple")
                return

            note_examen_20 = (self.score_examen / self.max_questions_examen) * 20
            mention = "Échec"
            if note_examen_20 >= 16:
                mention = "Très Bien "
            elif note_examen_20 >= 14:
                mention = "Bien "
            elif note_examen_20 >= 12:
                mention = "Assez Bien "
            elif note_examen_20 >= 10:
                mention = "Passable "

            cartes = [("Récapitulatif de l'examen", f"Note finale : {note_examen_20:.2f} / 20\nMention : {mention}",
                       "ok" if note_examen_20 >= 10 else "ko")]
            for i, res in enumerate(self.historique_examen, 1):
                corps = f"{res['question']}\n\nVotre réponse : {res['choix']}"
                if not res["correct"]:
                    corps += f"\nRéponse attendue : {res['bonne_reponse']}"
                    if res["explication"]:
                        corps += f"\n\nExplication :\n{res['explication']}"
                cartes.append((f"Question {i} · {'Correct' if res['correct'] else 'À revoir'}", corps,
                               "ok" if res["correct"] else "ko"))
            self.max_questions_examen = 0
            self.index_examen_actuel = 0
            self._page_math("Corrections de l'examen", cartes, [(" Retour Assistant IA", (0.75, 0.2, 0.2, 1), retour_ia)])

        except Exception as e:
            self._disposition_standard()
            self.question_label.text = f"Erreur de traitement :\n{str(e)}"
            self.interaction_layout.clear_widgets()
            btn_err = Button(text="« Retour", font_size='18sp', bold=True, size_hint_y=None, height=dp(50),
                             background_color=(0.75, 0.2, 0.2, 1))
            btn_err.bind(on_press=lambda x: self.afficher_menu_ia_parametres(None))
            self.interaction_layout.add_widget(btn_err)

    def moteur_generateur_mathematique(self, classe_cible, chapitre_cible):
        _, _, _, index_grade = self.determiner_rang_et_details()
        return MoteurMathematique.moteur_generateur_mathematique(
            classe_cible,
            chapitre_cible,
            index_grade,
            self.niveau_profil
        )

if __name__ == '__main__':
    FixedDynamicQuizApp().run()