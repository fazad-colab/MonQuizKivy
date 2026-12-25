# Tests

Tout se lance avec `sh lancer_tests.sh` (voir les prérequis en tête du script).

| Fichier | Ce qu'il vérifie |
|---|---|
| `t_gen.js` | chacune des ~95 générateurs de questions : 53 550 questions, chaque réponse attendue est acceptée par le vrai vérificateur de l'application |
| `t_grand.js` | 4 320 problèmes / grands défis (toutes les classes de la 6ème à la 2ème année) : 20 questions + rapport, aucune question en double |
| `t_flow.js` | la page dans un faux navigateur : flash sur demande, grand défi, historique, trophées, synchronisation, indicateur de nuage, trophée « à portée de main » |
| `fuzz_*.py/js` | 404 paires d'états aléatoires : la fusion JavaScript (page) donne exactement le même résultat que la fusion Python (serveur) ; idempotente et commutative |
| `java/` | le code Android des notifications (`Rappels`, `RappelWorker`, `VeilleWorker`, `Politique`, `Notifier`) compilé contre des bouchons Android ; horloge pilotée, faux serveur HTTP |
| `test_serveur_bugs_recompenses.py` | serveur : récompenses des propositions validées (boîte) et des solutions retenues (défis, réclamation en deux temps), réception des bugs automatiques, regroupement par empreinte, filtrage des données sensibles, réouverture selon la version |
| `test_client_bugs_recompenses.py` | application ↔ vrai serveur (Kivy simulé) : crédit unique des RP, bugs Python / JS / question invalide, file hors ligne, sons et dossiers de musique |

À la racine du projet : `test_app_suivi.py` (application ↔ serveur réel, deux téléphones, hors ligne, changement de compte, réglages de notifications).
Côté serveur : `test_suivi.py` (routes `/api/suivi/*`, `/api/notifs/etat`) et `test_serveur.py` (existant, inchangé).
