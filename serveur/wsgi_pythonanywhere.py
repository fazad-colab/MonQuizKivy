# -*- coding: utf-8 -*-
# ============================================================================================================
# Fichier WSGI de PythonAnywhere — version REFAITE À PARTIR DE TON FICHIER ACTUEL (capture d'écran).
# Rien n'est retiré : mêmes dossiers, même chemin des packages Python 3.13, même chargement du fichier .env.
# Seule différence : la dernière étape (import de flask_app) est protégée. Si flask_app.py plante au démarrage :
#   * l'erreur exacte est écrite dans  /home/FazadNassur/monsite/erreur_demarrage.log  (onglet Files) ;
#   * l'application reçoit une réponse JSON propre (503) au lieu de la page HTML « Something went wrong ».
# Si ton fichier actuel fonctionne bien, tu peux simplement le garder tel quel : ce changement est optionnel.
#
# ATTENTION : si Chrome propose de « traduire cette page », refuse (ou désactive la traduction pour
# pythonanywhere.com). Sur ta capture, des mots du code apparaissent en français (« importer », « si … n'est pas dans »),
# ce qui n'est pas du Python valide : ne copie jamais le code depuis une page traduite.
# ============================================================================================================
import json
import os
import sys
import time
import traceback

from dotenv import load_dotenv

# 1. Le dossier de ton projet (là où est ton fichier flask_app.py)
project_home = '/home/FazadNassur/monsite'

# 2. Ajouter le dossier du projet au système
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# 3. Ajouter le chemin de tes packages (pour Flask et dotenv)
site_packages = '/home/FazadNassur/.local/lib/python3.13/site-packages'
if site_packages not in sys.path:
    sys.path.insert(0, site_packages)

# 4. Charger les secrets depuis le fichier .env (ADMIN_TOKEN, réglages e-mail, etc.)
load_dotenv(os.path.join(project_home, '.env'))

# 5. LA LIGNE MAGIQUE POUR FLASK_APP (protégée)
try:
    from flask_app import app as application
except Exception:
    _erreur = traceback.format_exc()
    try:
        with open(os.path.join(project_home, 'erreur_demarrage.log'), 'a', encoding='utf-8') as _f:
            _f.write('\n=== %s ===\n%s\n' % (time.strftime('%Y-%m-%d %H:%M:%S'), _erreur))
    except Exception:
        pass

    def application(environ, start_response):
        corps = json.dumps({"status": "error", "message": "Le serveur est en cours de réparation, réessaie dans un instant."}).encode('utf-8')
        start_response('503 Service Unavailable', [('Content-Type', 'application/json; charset=utf-8'),
                                                    ('Content-Length', str(len(corps))), ('Retry-After', '30')])
        return [corps]
