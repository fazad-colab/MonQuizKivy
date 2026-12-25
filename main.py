import random
import math
import json
import time
import os
from android_math_webview import AndroidMathWebView, LETTRES
from comptes_ui import FonctionsComptes
from classes_ui import FonctionsClasses
from recuperation_ui import FonctionsRecuperation
from cache_ligne import FonctionsCacheLigne
from duel_ui import FonctionsDuels
from defis_classes import generer_activite_classe, generer_casse_tete_classe, nom_activite, nom_casse_tete
from locky_ui import FonctionsLocky
from parametres_ui import FonctionsParametres
from reglages_ui import FonctionsReglages
from raccourci_ui import FonctionsRaccourci
from rangs_ui import FonctionsRangs
from audio_ctx_ui import FonctionsAudioContexte
from bepc_ui import FonctionsBepc
from salle_ui import FonctionsSalle
from bugs_ui import FonctionsBugs
from pages_ui import FonctionsPages
from multi_pages import FonctionsMultiPages
from succes_ui import FonctionsSucces
from boite_ui import FonctionsBoite
from cours_ui import FonctionsCours
from programme_ui import FonctionsProgramme
import succes_core
from compte_pages import FonctionsComptePages
from labo3d_ui import FonctionsLabo3D
from atelier_ui import FonctionsAtelier
from primaire_ui import FonctionsPrimaire
from rappels_ui import FonctionsRappels
from graphes_ui import FonctionsGraphes
from etude_ui import FonctionsEtude
from scanner_ui import FonctionsScanner
from latex_utils import texte_vers_latex
from kivy.core.window import Window
from kivy.uix.gridlayout import GridLayout
from kivy.core.audio import SoundLoader
from kivy.uix.floatlayout import FloatLayout
from moteur_quiz import MoteurMathematique, PROGRESSION_OFFICIELLE
from kivy.metrics import dp
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from en_ligne import Button, SoundManager, FonctionsEnLigne, bouton as bouton_neon
from kivy.uix.scrollview import ScrollView
from kivy.uix.progressbar import ProgressBar
from kivy.uix.textinput import TextInput
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle
from kivy.network.urlrequest import UrlRequest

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



# ___CLASS PRINCIPAL ___
class FixedDynamicQuizApp(FonctionsSalle, FonctionsBepc, FonctionsBugs, FonctionsAudioContexte, FonctionsMultiPages, FonctionsClasses, FonctionsRecuperation, FonctionsCacheLigne, FonctionsDuels, FonctionsSucces, FonctionsBoite, FonctionsCours, FonctionsProgramme, FonctionsScanner, FonctionsEtude, FonctionsGraphes, FonctionsRappels, FonctionsPrimaire, FonctionsAtelier, FonctionsLabo3D, FonctionsComptePages, FonctionsPages, FonctionsRangs, FonctionsReglages, FonctionsRaccourci, FonctionsParametres, FonctionsLocky, FonctionsComptes, FonctionsEnLigne, App):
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
        self.cache_init()
        self.recup_init()
        self.duel_init()
        self.profil_a_envoyer = False
        self.succes_init()
        self.boite_init()
        self.bugs_init()                    # signalement automatique des bugs (+ infos de l'appareil) vers le serveur
        self.fiches_latex = FICHES_LATEX
        self._chapitre_force_next = None
        self.chapitre_force = None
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


        self.main_layout.bind(size=self._update_rect, pos=self._update_rect)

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

        self.charger_donnees_locales()
        self.locky_init()          # Locky : un seul, celui de la page (WebView, toujours au premier plan)
        self.raccourci_init()      # petite icône flamboyante d'accès rapide à la calculatrice (bord gauche)

        Clock.schedule_interval(self.tenter_synchronisation_file_attente, 15.0)
        self.init_en_ligne()          # réseau, sons, copie d'ID, salles, joueurs
        self.reglages_appliquer()     # Paramètres généraux : bouton ID, alerte réseau
        Clock.schedule_once(lambda dt: self.demarrer_application(), 0)

        return self.root_layout

    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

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

    def demarrer_application(self):
        """Démarrage direct (plus d'intro) : on affiche tout de suite le menu, ou la création de compte."""
        self.nettoyer_boutons_bas()
        self.initialiser_lecteur_musique()
        if self.btn_parametres not in self.info_layout.children:
            self.info_layout.add_widget(self.btn_parametres)
        self.charger_donnees_locales()
        self.audio_appliquer_sauvegarde()       # volume / musique choisis dans Réglages audio
        self.locky_enregistrer_connexion()      # +1 point de connexion / jour ; 7 points = +1 niveau de Locky
        if self.compte_requis():
            self.demander_nom_utilisateur()     # créer / récupérer un compte (ou continuer hors-ligne)
        else:
            self.afficher_menu_principal_modes()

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
            "- [i]Paramètres généraux :[/i] Des interrupteurs pour activer ou désactiver les fonctions : Maths du primaire en permanence (activé par défaut), cartes de l'accueil (Défis & suivi, Scanner, Étude de fonctions, Graphes, Atelier, Labo 3D, Calculatrice, Avis), messages de Locky, raccourci calculatrice, animation du fond, vidéo d'introduction, bouton « ID copier », alerte réseau et rappels. « Remettre par défaut » réinitialise tout, sauf les rappels. Les changements sont immédiats.\n\n"
            "- [i]Réglages audio :[/i] Musique, volumes et sons.\n\n"
            "- [i]Serveur & Internet :[/i] Choisir le serveur (Internet ou Wi-Fi de la classe) et ouvrir les réglages du téléphone pour activer Internet.\n\n"
            "- [i]Mon compte :[/i] Modifier tes informations (nom, classe, âge, sexe, île, e-mail, mot de passe), consulter tes données, copier ton identifiant, supprimer tes données en ligne ou effacer la progression de ce téléphone.\n\n"
            "- [i]Profil de Locky & calculatrice :[/i] Le niveau de ta mascotte, son analyse et tes records.\n\n"
            "- [i]À propos & Version :[/i] Version, nouveautés, politique de confidentialité, conditions d'utilisation, développeur (Fazad Nassur) et licence.\n\n"
            "- [i]Rester connecté au Développeur :[/i] Liens directs : groupe WhatsApp officiel, YouTube, GitHub, Facebook et site Omnimath.\n\n"
            "- [i]Comment fonctionne l'appli :[/i] Ouvre ce guide pour t'orienter à tout moment.\n\n"
            "• [b]Astuce :[/b] Restez connectés au Développeur via le bouton WhatsApp pour suivre les mises à jour et évolutions du Développeur !\n\n"
            "● [b]Navigation et option:[/b]\n\n"
            " - [i]Entraînement :[/i] Idéal pour s'exercer à son rythme sur des séries de questions dynamiques adaptées à votre classe. Un chronomètre rythmé et un système de combo pimentent vos sessions !\n\n"
            " - [i]Examen Blanc :[/i] Un mode sérieux composé d'une série de 10 questions chronométrées pour tester vos connaissances en conditions réalistes et obtenir un bilan noté sur 20.\n\n"
            " - [i]Joue jusqu'à 4 :[/i] Un mode multijoueur local (de 2 à 4 participants) pour affronter vos amis et voir qui a les meilleures compétences mathématiques.\n\n"
            " - [i]Niveaux d'Activités :[/i] Un parcours d'activités propres à VOTRE CLASSE (enregistrée dans le profil, sinon le module reste bloqué) qui se débloquent selon votre rang. Chaque activité est une série de 5 questions (voir « Activités & Casse-Tête » plus bas).\n\n"
            " - [i]Sujets Casse-Tête :[/i] Des défis de logique : paradoxes mathématiques, énigmes algébriques et défis géométriques poussés, en séries de 5 questions avec démonstration.\n\n"
            "[b]Comment répondre à une question (Entraînement et Examen) :[/b]\n\n"
            " - [i]Répondre :[/i] Touche directement une proposition (A, B, C, D) dans la page : elle se met en surbrillance pour confirmer ton choix. Les formules s'affichent en vrai rendu mathématique (fractions, racines, puissances, intégrales...).\n\n"
            " - [i]Entraînement :[/i] 60 secondes par question. Bonne réponse : +2 PR (+2 de bonus si tu réponds en moins de 7 s) et le combo monte. Mauvaise réponse ou temps écoulé : -3 PR et -2 de combo. La correction (vert / rouge) et la démonstration apparaissent sous les propositions, puis « Continuer » lance la question suivante.\n\n"
            " - [i]Examen Blanc :[/i] 10 questions et un chronomètre global de 5 minutes. Pas de correction entre les questions : la note sur 20 et toutes les corrections détaillées s'affichent à la fin. Note ≥ 16 : +6 PR ; note ≥ 10 : +2 PR ; sinon -4 PR.\n\n"
            " - [i]Un doute ? :[/i] Après une réponse en entraînement, ce bouton te permet d'écrire au développeur si une question te semble confuse ou erronée.\n\n"
            " - [i]Fiches Cours :[/i] Ouvre le formulaire de ta classe. Le chronomètre d'entraînement est arrêté pendant la lecture ; « Retour au Quiz » te ramène avec une nouvelle question.\n\n"
            " - [i]Boutons de retour :[/i] « Quitter » (quiz) et « Retour » (autres écrans) ramènent toujours à l'écran précédent ou au menu ; « Quitter » arrête aussi le chronomètre. Chaque écran en possède un : questions IA (« Retour »), corrections (« Retour Assistant IA »), discussion IA (« Retour aux requêtes »), fiches de cours (« Retour au Quiz »), bilan d'examen (« Retour au menu »), salles en ligne (« Retour » / « Quitter la salle »), partie multijoueur (« Quitter la partie »). L'icône de réglages en haut à droite du menu principal ouvre les paramètres.\n\n"
            "[b]Activités & Casse-Tête :[/b]\n\n"
            " - [i]Niveaux d'Activités :[/i] Les activités de ta classe réelle (CP à 3ème année ; classe à renseigner dans ton profil) se débloquent avec ton grade. Une activité verrouillée affiche le grade requis ; touche-la pour le voir.\n\n"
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
            "[b]Maths du primaire (CP à CM2) :[/b]\n\n"
            " - [i]Où les trouver :[/i] Bannières défilantes en haut de l'accueil et carte « Maths du primaire ». Elles s'affichent toujours pour les élèves de primaire ; pour les autres niveaux, elles restent visibles tant que « Maths du primaire en permanence » est activé dans Paramètres généraux (activé par défaut).\n\n"
            " - [i]Mission du jour :[/i] 5 questions pour trouver le nombre caché. Cinq jeux : Cases vides, La balance, Fruits mystères, Les suites et Nombre mystère. Une étoile = réussi du premier coup, sans indice ; 3 étoiles pour une mission sans faute. Joue chaque jour pour garder ta série et gagner des trophées.\n\n"
            " - [i]Mes bâtonnets (CP) :[/i] À la place de la calculatrice, un outil très simple : ajoute des bâtonnets avec ➕ 1, ➕ 5 ou ➕ 10, et touche un bâtonnet pour le retirer. Exemple −8 + 10 : tu ajoutes 10 bâtonnets, tu en retires 8, il en reste 2. Couleurs : bâtonnets seuls en bleu, paquets de 10 en orange, retirés en rouge, bonne réponse en vert. Le bouton 🎲 DÉFI propose un calcul à trouver, avec un indice.\n\n"
            " - [i]Poser une opération (CE1 à CM2) :[/i] À la place de la calculatrice : choisis +, −, × ou ÷, écris tes deux nombres, touche « POSER » et l'opération se pose en colonnes. Écris toi-même chaque chiffre avec le pavé (les cases pointillées servent à noter tes retenues), puis « VÉRIFIER » colore tes cases. « INDICE » donne l'étape suivante et « MONTRE-MOI » explique toute l'opération. Le bouton « EXEMPLE » propose un calcul adapté à ta classe et « = RÉPONSE » donne tout de suite le résultat.\n\n"
            "[b]Calculatrice, raccourci & Locky :[/b]\n\n"
            " - [i]Calculatrice :[/i] Pour les niveaux supérieurs au primaire : scientifique, convertisseur et historique. Elle est interdite pendant les défis de calcul mental. Elle s'ouvre depuis la carte de l'accueil ou le menu de Locky.\n\n"
            " - [i]Raccourci flamboyant :[/i] Une petite icône colorée et lumineuse sur le bord gauche de l'écran ouvre la calculatrice d'un seul toucher. En primaire, elle ouvre à la place une fenêtre flottante (bâtonnets en CP, opérations posées du CE1 au CM2) posée PAR-DESSUS ton défi : la question, la mission ou l'atelier restent en dessous et tu ne quittes rien. Dans la fenêtre : ? aide, ⇅ monter ou descendre, ⬍ agrandir ou réduire, ✕ ranger (ton travail est gardé). L'icône disparaît toute seule quand elle ne sert pas : fenêtre ouverte, intro, défis de calcul mental. Désactive-la dans Paramètres généraux.\n\n"
            " - [i]Locky :[/i] Ta mascotte reste au premier plan : touche-la pour son menu, déplace-la où tu veux. Tu peux couper ses messages dans Paramètres généraux.\n\n"
            "[b]Outils de travail (accueil › Mon espace) :[/b]\n\n"
            " - [i]Scanner un énoncé :[/i] Photographie un exercice ou choisis une image : le texte est lu sur ton téléphone, sans Internet et sans envoyer ta photo. Tu peux recadrer, corriger le texte puis lancer l'étude de la fonction. Si la lecture automatique n'est pas disponible, tu recopies l'énoncé.\n\n"
            " - [i]Étude de fonctions :[/i] Tape ou colle un énoncé : domaine, limites, dérivée, tableau de variations et courbe animée, rédigés pas à pas. Fonctionne hors ligne.\n\n"
            " - [i]Graphes :[/i] Trace plusieurs courbes, zoome du bout des doigts et trouve racines, extremums et intersections. Ta session est mémorisée.\n\n"
            " - [i]Laboratoire 3D :[/i] Fonctions, surfaces, dérivée, sommes de Riemann, volumes de révolution, suites et limites, théorème des gendarmes… en 3D animée.\n\n"
            " - [i]Atelier de calcul & Défis :[/i] Résous tes propres calculs ligne par ligne avec un clavier mathématique ; chaque étape est vérifiée. Les défis, ta série et tes trophées sont dans « Mon suivi ». Les récompenses sont plafonnées chaque jour. Avec un compte connecté, tu peux partager une solution (Internet requis).\n\n"
            " - [i]Rappels :[/i] Notification du soir (17 h à 20 h au choix) seulement si ta mission du jour n'est pas faite, et alerte avant l'échéance d'un grand défi. Désactivés par défaut : active-les dans Paramètres généraux ou depuis l'écran « Rappels » (Android).\n\n"
            "[b]Guide de l'Espace Évolution :[/b]\n\n"
            " - [i]Mon Grade, XP & Rythme :[/i] Visualisez votre score de rang (PR), votre niveau d'expérience (XP) et votre jauge de progression avec une analyse intelligente de votre rythme.\n\n"
            " - [i]Liste Officielle des Rangs :[/i] Consultez la hiérarchie complète des grades disponibles, du niveau Bronze jusqu'aux sommets.\n\n"
            " - [i]Maîtrise des Chapitres :[/i] Un suivi personnalisé sous forme de barres de progression récapitulant vos réussites notion.\n\n"
            "[b]Aide et Fiches de Cours :[/b]\n\n"
            " - [i]Fiches Cours :[/i] Accessible pendant les quiz pour afficher un résumé théorique et des rappels adaptés à votre classe.\n\n"
            " - [i]Démonstrations Algébriques :[/i] En cas d'erreur, une correction détaillée et rigoureuse vous est fournie pour comprendre immédiatement le raisonnement.\n\n"
            "[b]Astuce :[/b] Utilisez le bouton d'avis au développeur pour laisser vos remarques et votre numéro WhatsApp afin d'échanger directement !"
        )
        self.page_aide(texte_explicatif)


    def afficher_donnees_utilisateur(self, instance):
        self.page_donnees()

    def afficher_formulaire_modification_infos(self, instance):
        self.fermer_menu_parametres(None)
        self.page_modifier_infos()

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

        self._musique_ctx = None
        self.playlist_question = self.pistes_question()      # niveau (collège / lycée / université) d'abord, puis les pistes générales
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
        self.bug_verifier_question(q)       # question défectueuse (réponse absente, doublons…) : signalée automatiquement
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
            "succes_data": self.succes_data,
            "boite": self.boite,
            "jeton_compte": getattr(self, 'jeton_compte', ""),
            "ile_utilisateur": getattr(self, 'ile_utilisateur', ""),
            "email_utilisateur": getattr(self, 'email_utilisateur', ""),
            "compte_hors_ligne": getattr(self, 'compte_hors_ligne', False),
            "profil_a_envoyer": getattr(self, 'profil_a_envoyer', False)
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
                self.profil_a_envoyer = bool(data.get("profil_a_envoyer", False))
                self.locky_depuis_dict(data)
                self.succes_data = succes_core._sain(data.get("succes_data", {}))
                for k_, v_ in (data.get("boite") or {}).items():
                    if k_ in self.boite:
                        self.boite[k_] = v_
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
        self.page_identifiant(identifiant_cree)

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
        self.page_accueil()


    def afficher_sous_menu_niveaux_activites(self, instance):
        self.locky_signal("activites")
        self.page_activites()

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

    def lancer_activite_niveau(self, cle):
        if not self.classe_reelle():
            self.page_classe_requise("Niveaux d'activités", "Niveaux d'activités")
            return
        self._demarrer_session_defi("activite", cle, nom_activite(self.classe_reelle(), cle),
                                    lambda: self.afficher_sous_menu_niveaux_activites(None), "« Retour aux niveaux")

    def afficher_sous_menu_sujets_casse_tete(self, instance):
        self.locky_signal("casse_tete")
        self.page_casse_tete()

    def lancer_sujet_casse_tete(self, cle):
        if not self.classe_reelle():
            self.page_classe_requise("Sujets casse-tête", "Sujets casse-tête")
            return
        self._demarrer_session_defi("casse_tete", cle, nom_casse_tete(cle),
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
            q = (generer_activite_classe(self.classe_reelle(), s["cle"], s["difficulte"]) if s["genre"] == "activite"
                 else generer_casse_tete_classe(self.classe_reelle(), s["cle"]))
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
        self.page_nombre_joueurs()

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

    def restaurer_ecran_et_accueil(self):
        if hasattr(self, 'scroll_texte') and self.scroll_texte:
            self.scroll_texte.size_hint_y = 0.3
            self.scroll_texte.opacity = 1
        self.afficher_menu_principal_modes()

    def selectionner_mode(self, mode):
        self.mode_jeu = mode
        self.locky_signal("choix_mode", mode=mode)
        self.sauvegarder_donnees_locales()
        self.afficher_menu_niveaux()

    def afficher_menu_niveaux(self):
        self.page_niveaux()

    def afficher_menu_classes(self, niveau, list_cl):
        self.locky_signal("choix_classe")
        self.page_classes(niveau, list_cl)

    def initialiser_session_classe(self, instance):
        self.classe_actuelle = instance.text
        if not self.progression_officielle.get(self.classe_actuelle):
            self.question_label.text = "Cette classe n'a pas encore de chapitres.\nChoisis-en une autre."
            return
        self.combo = 0
        self.score = 0
        self.pile_chapitres_courants = []
        MoteurMathematique.reset_session()                    # nouvelle session : on repart sans historique de questions
        self.chapitre_force, self._chapitre_force_next = self._chapitre_force_next, None
        self.succes_session(self.classe_actuelle)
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
        try:
            MoteurMathematique.noter(self.question_courante, est_correct)
            self.succes_apres_reponse(self.classe_actuelle, chapitre, est_correct)
        except Exception:
            pass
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

    def generer_question_dynamique(self):
        if self.btn_parametres in self.info_layout.children:
            self.info_layout.remove_widget(self.btn_parametres)

        self.interaction_layout.clear_widgets()
        self._disposition_question()

        try:
            idx_actuel = self.ordre_classes.index(self.classe_actuelle)
        except ValueError:
            idx_actuel = 0

        if self.chapitre_force and self.chapitre_force[0] == self.classe_actuelle:
            classe_cible, chapitre_cible = self.chapitre_force[0], self.chapitre_force[1]
        elif idx_actuel > 0 and self.classe_actuelle not in ("1ére année", "2éme année") and random.random() < 0.30:
            classes_inferieures = self.ordre_classes[:idx_actuel]
            poids = [2**i for i in range(len(classes_inferieures))]
            classe_cible = random.choices(classes_inferieures, weights=poids, k=1)[0]
            chapitre_cible = random.choice(self.progression_officielle[classe_cible])
        else:
            classe_cible = self.classe_actuelle
            chapitre_cible = MoteurMathematique.choisir_chapitre(classe_cible, self.stats_chapitres)

        self.chapitre_en_cours = chapitre_cible
        self.sauvegarder_donnees_locales()

        rang_actuel = self.obtenir_rang_actuel()
        self.info_label.text = f" {rang_actuel}\n Combo : x{self.combo}"

        q = MoteurMathematique.generer_question(
            classe_cible, chapitre_cible,
            index_grade=self.determiner_rang_et_details()[3],
            niveau_profil=self.niveau_profil,
            type_variante=(self.chapitre_force[2] if self.chapitre_force else None),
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
        btn_avis.bind(on_press=lambda x: self.page_doute())
        btn_suivant = Button(text="Continuer »", halign='center', valign='middle', background_color=(0.2, 0.7, 0.4, 1),
                             font_size='16sp', bold=True)
        btn_suivant.bind(on_press=lambda x: self.generer_question_dynamique())
        for b in (btn_quitter, btn_avis, btn_suivant):
            barre.add_widget(b)

    def page_doute(self):
        """« Un doute ? » : formulaire d'avis (page) au lieu de la fenêtre Kivy."""
        def envoyer(d):
            texte, wa, ev = (d.get("texte") or "").strip(), (d.get("wa") or "").strip(), d.get("ev") or "Moyen"
            self.file_attente_avis.append({"user": self.nom_utilisateur,
                                           "msg": f"[Eval: {ev}] [WhatsApp: {wa}] [Difficulté: {texte}] [Question: {self.question_generee_ia}]"})
            self.sauvegarder_donnees_locales()
            self.tenter_synchronisation_file_attente(0)
            self.toast("Merci ! Ton avis est envoyé ✔")
            self.page_fermer()
        self.page_menu("Un doute ?", "C'est encore flou ? Écris-nous ci-dessous.",
                       form={"champs": [{"id": "texte", "l": "Précise ta difficulté", "t": "area", "ph": "Précise ta difficulté ici..."},
                                        {"id": "wa", "l": "Ton numéro WhatsApp (facultatif)", "ph": "+269 ...", "inp": "tel", "max": 20},
                                        {"id": "ev", "l": "Difficulté ressentie", "t": "select", "opts": ["Simple", "Abordable", "Moyen", "Complexe"], "v": "Moyen"}],
                             "boutons": [{"k": "go", "l": "ENVOYER", "c": "ok"}, {"k": "non", "l": "FERMER", "c": "lien"}]},
                       form_cb={"go": envoyer, "non": lambda d: self.page_fermer()}, racine=True, retour=self.page_fermer, dock=False)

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
        self.succes_examen(note_sur_20)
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
        self.page_ia_classes()

    def enregistrer_et_continuer(self, classe_choisie):
        self.classe_choisie = classe_choisie
        self.etape_selection_mode(classe_choisie)

    def afficher_formulaire_requete_libre(self, instance):
        self.page_requete_libre()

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
        self.page_ia_modes(classe_choisie)


    def etape_sous_menu_examen(self):
        self.page_ia_examen()

    def etape_choix_nombre_questions(self):
        self.page_ia_nombre()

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