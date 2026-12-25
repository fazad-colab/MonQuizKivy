# Mise à jour — récompenses, animations de rang, saisie, bugs automatiques, graphes

## 1. Récompenses des solutions retenues
- **Défis (solution vérifiée / retenue)** : réclamation en deux temps (`/api/defis/reclamer` v2). Le serveur ne marque « pris » qu'après confirmation de l'appli ; un registre local (`recompenses_recues.json`) empêche tout doublon. Corrigé aussi : solution envoyée depuis un autre appareil (plus ignorée) et la récompense ne consomme plus le plafond quotidien des défis.
- **Boîte d'avis** : une proposition `solution` / `bug` / `erreur` / `manque` **validée** par l'admin rapporte des RP (20 / 10 / 10 / 5 par défaut, modifiable dans l'admin, max 200). Créditée une seule fois, annoncée à l'élève.
- Serveur : `boite_serveur.py`, `defis_serveur.py`. Appli : `atelier_ui.py`, `boite_ui.py`, `atelier_page.py`.

## 2. Animations de promotion + audio
- 11 scènes différentes (une par palier) : braises/forge, givre, pluie de pièces, warp, cristaux/prisme, tempête de feu, foudre + runes, aurore + galaxie, feux d'artifice + confettis néon, finale royale, Leadership (tout + « LEADER SUPRÊME »). Intensité, durée et nombre de particules augmentent avec le palier, le niveau (I→V), la nouvelle division et le nombre de rangs gagnés d'un coup. Secousse, flash, vibration, ondes de choc.
- 11 fanfares générées (`sons/rang/`), de 4,6 s (Bronze) à 12,4 s (Leadership). L'animation se cale sur l'« impact » du son (`rangs_audio.json`). La musique de fond baisse pendant la fanfare.
- Sons `recompense.ogg` et `niveau_up.ogg`.
- **Musiques** : les 12 dossiers vides de `musiques/` contiennent maintenant une boucle, jouée selon l'écran (`audio_ctx_ui.py`) : casse-tête, activités, atelier, assistant IA, graphes/3D, défis (journalier / autres), classe en ligne, même téléphone, questions collège / lycée / université.
- Tout est régénérable : `python outils/generer_audio.py`.

## 3. Saisie / clavier
`saisie_page.py` : page fixe à la hauteur visible, le document ne défile jamais, `focus()` sans défilement, le champ est amené à l'écran dans son propre conteneur. Valable pour tous les champs (input, textarea, select, contenteditable, claviers maison). Côté Kivy, le décalage de fenêtre est désactivé quand une page HTML est ouverte.

## 4. Bugs automatiques
- Appli (`bugs_ui.py`) : exceptions Python, threads, boucle Kivy, erreurs JavaScript, questions générées invalides. Infos jointes : modèle, marque, Android/API, ABI, RAM totale/libre, stockage libre, écran, densité, orientation, langue, fuseau, réseau, batterie, économie d'énergie, version WebView/Python/Kivy/appli, écran affiché, classe/chapitre. Aucune donnée personnelle. File persistante hors ligne.
- Serveur (`bugs_serveur.py`, route publique `/api/bugs/signaler`) : regroupement par empreinte, compteur d'appareils, réouverture automatique si le bug revient dans une version plus récente que la correction.
- Admin (`admin_studio.html`, à placer à côté de `flask_app.py`) : onglet **🐞 Bugs** (liste, trace, répartition par modèle/Android/version, statut, note) + champ **🎁 Récompense** dans la messagerie.

## 5. Graphes — domaine de définition
Saisie : `y = x^2 , x ∈ [-2 ; 3]`, `y = 1/x , x ≠ 0`, `y = ln(x) , x ∈ ]0 ; 5]`, `-1 < x <= 4`, `x ∈ ]-∞ ; 0[ ∪ ]2 ; +∞[`, `(cos(t) ; sin(t)) , t ∈ [0 ; π]`. La courbe s'arrête exactement à ses bornes (rond plein = incluse, creux = exclue) et ne se prolonge plus quand on zoome ou déplace. Table, trace, points remarquables respectent le domaine.

## À faire côté serveur
Copier `bugs_serveur.py`, `boite_serveur.py`, `defis_serveur.py`, `flask_app.py`, `admin_studio.html` ; recharger l'application web. Les nouvelles colonnes/tables se créent seules.

## Tests
`tests/test_serveur_bugs_recompenses.py`, `tests/test_client_bugs_recompenses.py` (client ↔ vrai serveur) et les tests existants passent.


## 6. Scanner-correcteur d'énoncés (point d'entrée unique)
- Plus de menu « BEPC » ni « Étude de fonctions » séparés : tout passe par **Outils > Scanner un énoncé** (photo ML Kit ou saisie libre).
- `bepc_exercice.py` découpe l'exercice en questions (1., 2), a., b.), garde les données de l'énoncé (points, longueurs, tableau statistique, f(x)=…) et corrige chaque question avec le moteur exact (`bepc_alg/num/geo/corrige.py`). Étude de fonction détectée → confiée à l'Étude.
- Réparations OCR : O/0, l/1, × lu x, fractions « (a)/(b) » du lecteur, exposants.
- Tests : `tests/test_bepc.py` (473 vérifications dont 300 aléatoires contre sympy), `tests/test_exercices.py` (87 questions d'exercices entiers des sujets), `tests/test_pages_scanner.py` (pages réelles + navigateur).
- Bug corrigé : le bouton « Corriger » du premier correcteur ne répondait pas (bouton avec une fonction non sérialisable en JSON).

## 7. Salle des Rangs & Statistiques, Profil, Paramètres
- Dock du bas : Accueil · Rangs · Profil · Avis · Quitter. Trophées et Réalisations sont dans la Salle des Rangs & Statistiques (avec Mes statistiques et le classement).
- `salle_ui.py` : Profil du joueur (grade, niveau, titres, trophées par niveau Bronze→Diamant, réalisations, récompenses à réclamer, statistiques clés, compte) et Mes statistiques (précision, régularité, compétition, exploration, points forts / à travailler).
- Paramètres : carte Scanner-correcteur, nouveaux réglages Audio (musique selon l'écran, fanfares, animations de rang) et Confidentialité (signalement automatique des bugs).
