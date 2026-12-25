# -*- coding: utf-8 -*-
"""
scanner_ui.py — Scanner d'énoncés : photo ou galerie, lecture du texte sur l'appareil, puis ouverture de l'Étude de fonctions.

Côté Android (java/org/fazad/scanner/) :
  Scanner.java   prise de photo (MediaStore, sans permission caméra ni FileProvider), galerie, relecture + EXIF + réduction ;
  OcrMlKit.java  lecture du texte avec ML Kit (modèle inclus dans l'APK : aucune connexion). FACULTATIF : sans ce fichier (et sans la
                 dépendance Gradle), la photo, la galerie et le recadrage marchent encore et l'élève recopie l'énoncé.
Tout est protégé : sur ordinateur, ou avec une APK sans ces classes, la page l'explique et rien ne plante.
Les images circulent par morceaux de 90 000 caractères (page -> Python) et de 100 000 (Python -> page).
"""
import json
import threading

try:
    from kivy.clock import Clock
    from kivy.utils import platform
except Exception:                       # tests hors Kivy
    Clock = None
    platform = "linux"

REQ_CAMERA = 7301
REQ_GALERIE = 7302
RESULT_OK = -1
MORCEAU = 100000
MAX_IMAGE = 4_000_000         # taille maximale acceptée d'une image reçue de la page (caractères)
DELAI_OCR = 30.0


class FonctionsScanner:

    # ------------------------------------------------------------------ pont Java (tout est facultatif)
    def _scn_classes(self):
        """{'Scanner': classe ou None, 'Ocr': classe ou None, 'ctx': activité ou None}."""
        out = {"Scanner": None, "Ocr": None, "ctx": None}
        if platform != "android":
            return out
        try:
            from jnius import autoclass
            out["ctx"] = autoclass("org.kivy.android.PythonActivity").mActivity
            try:
                out["Scanner"] = autoclass("org.fazad.scanner.Scanner")
            except Exception:
                pass
            try:
                out["Ocr"] = autoclass("org.fazad.scanner.OcrMlKit")
            except Exception:
                pass
        except Exception:
            pass
        return out

    def scanner_dispo(self):
        c = self._scn_classes()
        ok = c["Scanner"] is not None and c["ctx"] is not None
        return {"android": platform == "android", "camera": ok, "galerie": ok, "ocr": ok and c["Ocr"] is not None}

    def page_scanner(self):
        if not self.pages_pretes():
            return False
        ov = self.locky_overlay
        ov.regler_mode("scn")
        ov.js("SCN.charger(%s)" % json.dumps(self.scanner_dispo()))
        self._page_ouverte = True
        return True

    def _scn_js(self, code):
        ov = getattr(self, "locky_overlay", None)
        if ov is not None and getattr(ov, "mode", "") == "scn":
            try:
                ov.js(code)
            except Exception:
                pass

    # ------------------------------------------------------------------ événements venant de la page
    def scanner_evenement(self, e):
        k = e.get("k")
        if k == "camera":
            self._scn_camera()
        elif k == "galerie":
            self._scn_galerie()
        elif k == "ocr_part":
            self._scn_recevoir(e)
        elif k == "etudier":
            t = str(e.get("texte") or "")[:6000].strip()
            if t:
                self.scanner_corriger(t)
        elif k == "saisie":
            ov = self.locky_overlay
            ov.js("SCN.saisieLibre()")

    # ---- prise de vue
    def _scn_lier(self):
        if getattr(self, "_scn_lie", False):
            return True
        try:
            from android import activity
            activity.bind(on_activity_result=self._scn_activite)
            self._scn_lie = True
            return True
        except Exception:
            return False

    def _scn_camera(self):
        c = self._scn_classes()
        if c["Scanner"] is None or not self._scn_lier():
            self._scn_js('SCN.erreur(%s)' % json.dumps("L'appareil photo n'est pas disponible dans cette version."))
            return

        def lancer():
            try:
                uri = c["Scanner"].creerUriPhoto(c["ctx"])
                if uri is None:
                    raise RuntimeError("emplacement photo impossible")
                self._scn_uri = uri
                c["ctx"].startActivityForResult(c["Scanner"].intentCamera(uri), REQ_CAMERA)
            except Exception:
                self._scn_js('SCN.erreur(%s)' % json.dumps("Impossible d'ouvrir l'appareil photo. Essaie avec la galerie."))

        self._scn_permission_stockage(lancer)

    def _scn_permission_stockage(self, suite):
        """Android 9 et moins : écrire la photo dans MediaStore demande la permission de stockage (inutile ensuite)."""
        try:
            from jnius import autoclass
            if int(autoclass("android.os.Build$VERSION").SDK_INT) >= 29:
                suite()
                return
            from android.permissions import request_permissions, check_permission
            p = "android.permission.WRITE_EXTERNAL_STORAGE"
            if check_permission(p):
                suite()
            else:
                request_permissions([p], lambda perms, grants: suite() if all(grants) else self._scn_js(
                    'SCN.erreur(%s)' % json.dumps("Sans autorisation de stockage, utilise plutôt la galerie.")))
        except Exception:
            suite()

    def _scn_galerie(self):
        c = self._scn_classes()
        if c["Scanner"] is None or not self._scn_lier():
            self._scn_js('SCN.erreur(%s)' % json.dumps("La galerie n'est pas disponible dans cette version."))
            return
        try:
            self._scn_uri = None
            c["ctx"].startActivityForResult(c["Scanner"].intentGalerie(), REQ_GALERIE)
        except Exception:
            self._scn_js('SCN.erreur(%s)' % json.dumps("Impossible d'ouvrir la galerie."))

    def _scn_activite(self, requete, resultat, intent):
        """Appelé par Android (pas dans le fil principal de Kivy) : on lit l'image dans un fil à part."""
        if requete not in (REQ_CAMERA, REQ_GALERIE):
            return
        c = self._scn_classes()
        uri = getattr(self, "_scn_uri", None)
        if requete == REQ_GALERIE and resultat == RESULT_OK and intent is not None:
            uri = intent.getData()
        if resultat != RESULT_OK or uri is None or c["Scanner"] is None:
            if requete == REQ_CAMERA and uri is not None and c["Scanner"] is not None:
                c["Scanner"].supprimer(c["ctx"], uri)
            self._scn_vers_page('SCN.annule()')
            return

        def travail():
            data = None
            try:
                data = c["Scanner"].lire(c["ctx"], uri, 1600)
            finally:
                if requete == REQ_CAMERA:
                    c["Scanner"].supprimer(c["ctx"], uri)      # la photo temporaire ne reste pas dans la galerie
            if not data:
                self._scn_vers_page('SCN.erreur(%s)' % json.dumps("Photo illisible. Réessaie."))
                return
            n = (len(data) + MORCEAU - 1) // MORCEAU
            for i in range(n):
                self._scn_vers_page("SCN.morceau(%d,%d,%s)" % (i, n, json.dumps(data[i * MORCEAU:(i + 1) * MORCEAU])))

        threading.Thread(target=travail, daemon=True).start()

    def _scn_vers_page(self, code):
        if Clock is not None:
            Clock.schedule_once(lambda dt: self._scn_js(code), 0)      # retour dans le fil principal de Kivy
        else:
            self._scn_js(code)

    # ---- lecture du texte
    def _scn_recevoir(self, e):
        try:
            i, n, s = int(e.get("i")), int(e.get("n")), str(e.get("s") or "")
        except (TypeError, ValueError):
            return
        if n < 1 or n > 60 or not 0 <= i < n:
            return
        if i == 0:
            self._scn_tampon = {}
        t = getattr(self, "_scn_tampon", None)
        if t is None:
            return
        t[i] = s
        if sum(len(x) for x in t.values()) > MAX_IMAGE:
            self._scn_tampon = None
            self._scn_js('SCN.ocrRes(%s)' % json.dumps({"erreur": "image trop grosse"}))
            return
        if len(t) == n and all(k in t for k in range(n)):
            data = "".join(t[k] for k in range(n))
            self._scn_tampon = None
            self._scn_lire(data)

    def _scn_lire(self, data):
        c = self._scn_classes()
        if c["Ocr"] is None:
            self._scn_js('SCN.ocrRes(%s)' % json.dumps({"erreur": "lecture automatique indisponible"}))
            return
        try:
            ident = c["Ocr"].lancer(data)
        except Exception as ex:
            self._scn_js('SCN.ocrRes(%s)' % json.dumps({"erreur": str(ex)[:120]}))
            return
        etat = {"t": 0.0}

        def sonder(dt):
            etat["t"] += dt
            try:
                r = c["Ocr"].resultat(ident)
            except Exception as ex:
                self._scn_js('SCN.ocrRes(%s)' % json.dumps({"erreur": str(ex)[:120]}))
                return False
            if r is not None:
                try:
                    obj = json.loads(str(r))
                except Exception:
                    obj = {"erreur": "résultat illisible"}
                self._scn_js('SCN.ocrRes(%s)' % json.dumps(obj))
                return False
            if etat["t"] > DELAI_OCR:
                self._scn_js('SCN.ocrRes(%s)' % json.dumps({"erreur": "la lecture a pris trop de temps"}))
                return False
            return True
        if Clock is not None:
            Clock.schedule_interval(sonder, 0.25)
        else:
            sonder(0)
