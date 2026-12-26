[app]
title = Math Quiz Comores — Arène des Maths
package.name = quizapp_comores
package.domain = org.fazad
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,ogg,mp3,wav,json,html,js,css,woff,woff2,ttf
source.include_patterns = Katex/*,Katex/contrib/*,Katex/fonts/*,sons/*,musiques/*,badges/*,icone_appli/*

# (list) Fichiers qui ne doivent JAMAIS entrer dans l'APK : code du serveur (flask_app.py, *_serveur.py, wsgi), tests, console d'administration,
# site web, documentation et surtout email_config.json (mot de passe SMTP) et les clés de signature.
source.exclude_patterns = flask_app.py,*_serveur.py,wsgi_pythonanywhere.py,test_*.py,smoke.py,admin_studio.html,email_config.json,*.keystore,*.md,LISEZ_MOI*,site/*,serveur/*,tests/*,outils/*,.github/*

version = 1.9.0
requirements = python3,kivy,plyer@https://github.com/kivy/plyer/archive/master.zip,pillow,android,pyjnius,requests,urllib3,certifi,idna,chardet


orientation = portrait
fullscreen = 0
android.archs = arm64-v8a
android.api = 34
android.minapi = 21
android.ndk = 28c

icon.filename = badges/logo.png
presplash.filename = %(source.dir)s/badges/presplash.png
android.presplash_color = #000000

# Autorisations :
#  INTERNET, ACCESS_NETWORK_STATE : comptes, classement, boîte de messages, défis, salles de classe, détection « en ligne / hors ligne ».
#  POST_NOTIFICATIONS             : rappels et notifications (demandée à l'exécution sur Android 13+ par l'écran « Rappels »).
#  VIBRATE                        : vibration des notifications.
#  WAKE_LOCK, RECEIVE_BOOT_COMPLETED : les rappels programmés (WorkManager) fonctionnent app fermée et reprennent après un redémarrage.
#  READ/WRITE_EXTERNAL_STORAGE, READ_MEDIA_* : photos du scanner d'énoncés et fichiers (Android 9 et moins pour le stockage ; Android 13+ pour les médias).
# Volontairement ABSENT : CAMERA. Le scanner utilise l'appareil photo du téléphone par une intention système ; déclarer CAMERA obligerait
# à l'autoriser avant chaque photo, sinon Android bloquerait la prise de vue.
android.permissions = INTERNET,ACCESS_NETWORK_STATE,POST_NOTIFICATIONS,VIBRATE,WAKE_LOCK,RECEIVE_BOOT_COMPLETED,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES,READ_MEDIA_VIDEO,READ_MEDIA_AUDIO

# Lien du bouton « Se connecter » de l'e-mail de récupération : omnimath://connexion?t=... ouvre l'application.
# singleTask : si l'application est déjà ouverte, le lien arrive dans la même fenêtre (au lieu d'en ouvrir une seconde).
android.manifest.launch_mode = singleTask
android.manifest.intent_filters = intent_filters.xml

android.release_artifact = apk
# CORRIGÉ : la signature est faite manuellement dans le workflow avec apksigner,
# donc on désactive la signature interne de Buildozer pour être sûr d'obtenir
# un fichier *-release-unsigned.apk (sinon le `cp bin/*-release-unsigned.apk` échoue).
android.sign = False
android.debug = False
android.filename = MathQuizComores-arm64-v8a.apk

android.use_androidx = True
android.enable_androidx = True
android.gradle_dependencies = androidx.core:core:1.12.0,androidx.work:work-runtime:2.9.0,com.google.mlkit:text-recognition:16.0.1,com.google.android.gms:play-services-tasks:18.2.0
# (str) Code Java ajouté à l'application : notifications en arrière-plan (WorkManager), voir java/org/fazad/rappels/
android.add_src = java

# CORRIGÉ: accolade fermée
#android.add_gradle_configuration = configurations.all { resolutionStrategy { force 'androidx.core:core:1.12.0' } }

android.p4a_branch = master

[buildozer]
log_level = 2
warn_on_root = 1
