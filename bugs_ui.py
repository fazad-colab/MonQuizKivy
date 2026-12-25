# -*- coding: utf-8 -*-
"""
bugs_ui.py — signalement AUTOMATIQUE des bugs vers le serveur (table `bugs` de mathquiz.db, voir serveur/bugs_serveur.py).

Ce qui est intercepté, sans que l'élève ait rien à faire :
  * exceptions Python non gérées (sys.excepthook) et dans les threads (threading.excepthook)
  * exceptions de la boucle Kivy (ExceptionManager : callbacks d'écran, Clock, évènements tactiles)
  * erreurs JavaScript de l'interface HTML (window.onerror / promesses rejetées) -> évènement « bug » de la page
  * bugs détectés par le code : question invalide (bonne réponse absente, choix en double…) -> bug_verifier_question(q)
  * appel manuel : self.bug_signaler("logique", "titre", trace, contexte={...})

Ce qui est joint (liste blanche, aucun contenu personnel : ni mot de passe, ni texte saisi, ni e-mail) :
  modèle / marque / fabricant, version d'Android + niveau d'API, architecture, mémoire totale et libre, stockage libre, taille et densité d'écran,
  orientation, langue, fuseau, type de réseau, batterie et économie d'énergie, version de la WebView, versions de Python / Kivy / de l'appli,
  écran affiché, mode de jeu, classe et chapitre en cours.

Fiabilité : les rapports attendent dans bugs_file.json (jamais perdus hors ligne), partent par lots de 10, au plus un envoi toutes les 2 minutes ;
le même bug n'est signalé qu'une fois toutes les 5 minutes par session (max 40 rapports par session) ; AUCUN code de ce module ne peut faire planter l'appli.
"""
import hashlib
import json
import os
import platform
import re
import sys
import threading
import time
import traceback

from kivy.clock import Clock

DOSSIER = os.path.dirname(os.path.abspath(__file__))
FICHIER = "bugs_file.json"
MAX_FILE, MAX_SESSION, DELAI_MEME_BUG, LOT = 40, 40, 300, 10


def empreinte_locale(source, titre, trace):
    lignes = [l.strip() for l in str(trace or "").splitlines() if l.strip()]
    repere = [re.sub(r'^File ".*[/\\]', 'File "', l) for l in lignes if l.startswith("File ") or re.search(r":\d+(:\d+)?$", l)][-3:]
    base = "|".join([source, re.sub(r"\d+", "N", str(titre))[:120]] + repere)
    return hashlib.sha1(base.encode("utf-8", "ignore")).hexdigest()[:20]


def question_invalide(q):
    """Liste des défauts d'une question générée (vide si tout va bien) : c'est le « bug logique » le plus fréquent d'un quiz."""
    if not isinstance(q, dict):
        return ["question absente"]
    d = []
    opts = q.get("options")
    if not str(q.get("enonce", "")).strip():
        d.append("énoncé vide")
    if not isinstance(opts, (list, tuple)) or len(opts) < 2:
        return d + ["moins de 2 propositions"]
    textes = [str(o).strip() for o in opts]
    if any(not o for o in textes):
        d.append("proposition vide")
    if len(set(textes)) < len(textes):
        d.append("propositions en double")
    i = q.get("index_correct")
    if not isinstance(i, int) or not (0 <= i < len(textes)):
        d.append("index de la bonne réponse invalide")
    elif "bonne_reponse" in q and str(q["bonne_reponse"]).strip() != textes[i]:
        d.append("la bonne réponse n'est pas à l'index indiqué")
    if re.search(r"\b(nan|inf|None|Traceback)\b", str(q.get("enonce", "")) + " | " + " | ".join(textes)):
        d.append("valeur aberrante (nan / inf / None)")
    return d


class FonctionsBugs:

    # ------------------------------------------------------------------ installation
    def bugs_init(self):
        if not getattr(self, "version_appli", ""):
            try:
                from version_appli import VERSION_APPLI
                self.version_appli = VERSION_APPLI
            except Exception:
                self.version_appli = ""
        self._bugs_deja = {}                   # empreinte -> dernier envoi (limite le bruit)
        self._bugs_n_session = 0
        self._bugs_dans_hook = False
        self._bugs_appareil = None
        self._bugs_t0 = time.time()
        self._bugs_envoi_en_cours = False
        self._bugs_dernier_envoi = 0.0
        self._bugs_installer_hooks()
        Clock.schedule_once(lambda dt: self.bugs_envoyer(), 25)          # laisse l'appli démarrer, puis envoie les rapports en attente
        Clock.schedule_interval(lambda dt: self.bugs_envoyer(), 120)

    def _bugs_installer_hooks(self):
        app = self
        ancien = sys.excepthook

        def hook(tp, val, tb):
            app._bug_depuis_exception("python", tp, val, tb, "critique")
            try:
                ancien(tp, val, tb)
            except Exception:
                pass
        sys.excepthook = hook
        try:
            ancien_t = threading.excepthook

            def hook_t(args):
                app._bug_depuis_exception("thread", args.exc_type, args.exc_value, args.exc_traceback, "erreur")
                try:
                    ancien_t(args)
                except Exception:
                    pass
            threading.excepthook = hook_t
        except Exception:
            pass
        try:
            from kivy.base import ExceptionHandler, ExceptionManager

            class _Capteur(ExceptionHandler):
                def handle_exception(self, inst):
                    try:
                        app._bug_depuis_exception("kivy", type(inst), inst, inst.__traceback__, "erreur")
                    except Exception:
                        pass
                    return ExceptionManager.PASS                    # on ne change PAS le comportement de Kivy : on observe seulement
            ExceptionManager.add_handler(_Capteur())
        except Exception:
            pass

    # ------------------------------------------------------------------ informations de l'appareil
    def bugs_appareil(self, frais=False):
        """Dictionnaire d'infos de l'appareil (mis en cache 10 min : mémoire / batterie / réseau varient)."""
        c = self._bugs_appareil
        if c and not frais and time.time() - c[0] < 600:
            return c[1]
        info = {"plateforme": sys.platform, "python": platform.python_version(), "version_appli": str(getattr(self, "version_appli", "") or "?"),
                "uptime_s": int(time.time() - self._bugs_t0), "appareil_id": self._bugs_id_appareil()}
        try:
            import kivy
            info["kivy"] = kivy.__version__
        except Exception:
            pass
        try:
            from kivy.core.window import Window
            info["taille_fenetre"] = "%dx%d" % (Window.width, Window.height)
            info["orientation"] = "paysage" if Window.width > Window.height else "portrait"
        except Exception:
            pass
        try:
            info["fuseau"] = time.strftime("%z")
        except Exception:
            pass
        if sys.platform == "android" or "ANDROID_ARGUMENT" in os.environ:
            info.update(self._bugs_appareil_android())
        self._bugs_appareil = (time.time(), info)
        return info

    def _bugs_id_appareil(self):
        """Identifiant ANONYME de l'installation (pas l'identifiant Android) : sert à compter combien d'appareils sont touchés."""
        try:
            chemin = os.path.join(getattr(self, "user_data_dir", DOSSIER), "appareil_id.txt")
            if os.path.exists(chemin):
                return open(chemin, encoding="utf-8").read().strip()[:20]
            import uuid
            v = uuid.uuid4().hex[:12]
            with open(chemin, "w", encoding="utf-8") as f:
                f.write(v)
            return v
        except Exception:
            return ""

    def _bugs_appareil_android(self):
        out = {}
        try:
            from jnius import autoclass
            Build = autoclass("android.os.Build")
            VERSION = autoclass("android.os.Build$VERSION")
            out.update(marque=str(Build.BRAND), modele=str(Build.MODEL), fabricant=str(Build.MANUFACTURER), produit=str(Build.PRODUCT),
                       android=str(VERSION.RELEASE), sdk=int(VERSION.SDK_INT))
            try:
                out["abi"] = str(Build.SUPPORTED_ABIS[0])
            except Exception:
                pass
            Locale = autoclass("java.util.Locale")
            out["langue"] = str(Locale.getDefault().toString())
        except Exception:
            return out
        try:
            from jnius import autoclass
            PA = autoclass("org.kivy.android.PythonActivity")
            act = PA.mActivity
            Context = autoclass("android.content.Context")
            try:
                am = act.getSystemService(Context.ACTIVITY_SERVICE)
                MI = autoclass("android.app.ActivityManager$MemoryInfo")
                mi = MI()
                am.getMemoryInfo(mi)
                out["ram_mo"] = int(mi.totalMem // (1024 * 1024))
                out["ram_libre_mo"] = int(mi.availMem // (1024 * 1024))
            except Exception:
                pass
            try:
                StatFs = autoclass("android.os.StatFs")
                st = StatFs(act.getFilesDir().getAbsolutePath())
                out["stockage_libre_mo"] = int(st.getAvailableBytes() // (1024 * 1024))
            except Exception:
                pass
            try:
                dm = act.getResources().getDisplayMetrics()
                out["ecran"] = "%dx%d" % (dm.widthPixels, dm.heightPixels)
                out["densite"] = round(float(dm.density), 2)
            except Exception:
                pass
            try:
                IF = autoclass("android.content.IntentFilter")
                it = act.registerReceiver(None, IF("android.intent.action.BATTERY_CHANGED"))
                if it is not None:
                    niv, ech = it.getIntExtra("level", -1), it.getIntExtra("scale", 100)
                    if niv >= 0 and ech > 0:
                        out["batterie"] = int(100 * niv / ech)
                pm = act.getSystemService(Context.POWER_SERVICE)
                out["economie_batterie"] = bool(pm.isPowerSaveMode())
            except Exception:
                pass
            try:
                cm = act.getSystemService(Context.CONNECTIVITY_SERVICE)
                net = cm.getActiveNetwork()
                if net is None:
                    out["reseau"] = "aucun"
                else:
                    caps = cm.getNetworkCapabilities(net)
                    out["reseau"] = "wifi" if caps.hasTransport(1) else ("mobile" if caps.hasTransport(0) else "autre")
            except Exception:
                pass
            try:
                WV = autoclass("android.webkit.WebView")
                pk = WV.getCurrentWebViewPackage()
                if pk is not None:
                    out["webview"] = "%s" % pk.versionName
            except Exception:
                pass
        except Exception:
            pass
        return out

    def _bugs_contexte(self):
        ctx = {}
        for cle, attr in (("ecran_locky", "_locky_ctx"), ("mode_jeu", "mode_jeu"), ("classe", "classe_actuelle"), ("chapitre", "chapitre_en_cours")):
            v = getattr(self, attr, "")
            if isinstance(v, (str, int, float)) and v != "":
                ctx[cle] = v
        try:
            ctx["page_html"] = self.locky_overlay.mode
        except Exception:
            pass
        ctx["en_ligne"] = bool(getattr(self, "en_ligne", False))
        ctx["compte"] = bool(getattr(self, "jeton_compte", ""))
        return ctx

    # ------------------------------------------------------------------ file d'attente persistante
    def _bugs_chemin(self):
        return os.path.join(getattr(self, "user_data_dir", DOSSIER), FICHIER)

    def _bugs_lire(self):
        try:
            with open(self._bugs_chemin(), encoding="utf-8") as f:
                d = json.load(f)
            return d if isinstance(d, list) else []
        except Exception:
            return []

    def _bugs_ecrire(self, liste):
        try:
            tmp = self._bugs_chemin() + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(liste[-MAX_FILE:], f, ensure_ascii=False)
            os.replace(tmp, self._bugs_chemin())
        except Exception:
            pass

    # ------------------------------------------------------------------ signalement
    def _bug_depuis_exception(self, source, tp, val, tb, niveau="erreur"):
        if getattr(self, "_bugs_dans_hook", False):
            return
        self._bugs_dans_hook = True
        try:
            trace = "".join(traceback.format_exception(tp, val, tb))
            titre = "%s: %s" % (getattr(tp, "__name__", str(tp)), str(val)[:140])
            self.bug_signaler(source, titre, trace, niveau)
        except Exception:
            pass
        finally:
            self._bugs_dans_hook = False

    def bug_signaler(self, source, titre, trace="", niveau="erreur", contexte=None, ecran=None):
        """Met un rapport en file (et tente l'envoi). Ne lève JAMAIS d'exception."""
        try:
            if not hasattr(self, "_bugs_deja"):
                return False
            try:
                if not self.reglage("bugs_auto"):                 # réglage « Signaler automatiquement les bugs » désactivé par le joueur
                    return False
            except Exception:
                pass
            trace = str(trace or "")[:8000]
            emp = empreinte_locale(source, titre, trace)
            now = time.time()
            if now - self._bugs_deja.get(emp, 0) < DELAI_MEME_BUG or self._bugs_n_session >= MAX_SESSION:
                return False
            self._bugs_deja[emp] = now
            self._bugs_n_session += 1
            ctx = self._bugs_contexte()
            if isinstance(contexte, dict):
                ctx.update(contexte)
            if ecran is None:
                ecran = str(getattr(self, "_locky_ctx", "") or "")
            rap = {"empreinte": emp, "source": source, "niveau": niveau, "titre": str(titre)[:200], "trace": trace, "ecran": ecran,
                   "version": str(getattr(self, "version_appli", "") or ""), "ts": now, "appareil": self.bugs_appareil(), "contexte": ctx}
            f = self._bugs_lire()
            f.append(rap)
            self._bugs_ecrire(f)
            Clock.schedule_once(lambda dt: self.bugs_envoyer(), 3)      # petit délai : si un plantage en cascade survient, tout part en un seul lot
            return True
        except Exception:
            return False

    def bug_verifier_question(self, q, contexte=None):
        """À appeler sur chaque question générée : signale automatiquement une question défectueuse (sans bloquer le jeu)."""
        try:
            defauts = question_invalide(q)
            if defauts:
                ch = str((q or {}).get("chapitre", "?")) if isinstance(q, dict) else "?"
                cl = str((q or {}).get("classe", "?")) if isinstance(q, dict) else "?"
                ctx = {"chapitre_q": ch, "classe_q": cl, "defauts": "; ".join(defauts)}
                if isinstance(q, dict):
                    ctx["enonce"] = str(q.get("enonce", ""))[:100]
                if contexte:
                    ctx.update(contexte)
                self.bug_signaler("logique", "Question invalide [%s / %s] : %s" % (cl, ch, "; ".join(defauts)), "", "avertissement", ctx)
            return not defauts
        except Exception:
            return True

    def bug_evenement_js(self, e):
        """Erreur JavaScript de l'interface HTML (évènement {a:'bug', msg, src, ligne, col, pile})."""
        try:
            msg = str(e.get("msg", ""))[:200] or "Erreur JavaScript"
            trace = "%s\n  at %s:%s:%s\n%s" % (msg, str(e.get("src", ""))[-80:], e.get("ligne", "?"), e.get("col", "?"), str(e.get("pile", ""))[:3000])
            self.bug_signaler("js", msg, trace, "erreur", {"page_js": str(e.get("page", ""))[:30]})
        except Exception:
            pass

    # ------------------------------------------------------------------ envoi
    def bugs_envoyer(self, force=False):
        """Envoie jusqu'à 10 rapports en attente ; hors ligne : ils restent dans bugs_file.json pour plus tard."""
        try:
            if self._bugs_envoi_en_cours or getattr(self, "en_ligne", None) is False:
                return
            if not force and time.time() - self._bugs_dernier_envoi < 20:
                return
            f = self._bugs_lire()
            if not f:
                return
            lot = f[:LOT]
            ids = {r.get("empreinte", "") + str(r.get("ts", "")) for r in lot}
            self._bugs_envoi_en_cours = True
            self._bugs_dernier_envoi = time.time()

            def fin():
                self._bugs_envoi_en_cours = False

            def ok(res):
                reste = [r for r in self._bugs_lire() if r.get("empreinte", "") + str(r.get("ts", "")) not in ids]
                self._bugs_ecrire(reste)
                fin()
                if reste:
                    Clock.schedule_once(lambda dt: self.bugs_envoyer(True), 3)

            def refus(msg=""):
                fin()
                if "trop de rapports" not in str(msg).lower():           # refus définitif d'un lot invalide : on le jette pour ne pas bloquer la file
                    self._bugs_ecrire([r for r in self._bugs_lire() if r.get("empreinte", "") + str(r.get("ts", "")) not in ids])

            self.api("/api/bugs/signaler", {"rapports": lot}, ok=ok, err=lambda m: fin(), err_serveur=refus, timeout=10)
        except Exception:
            self._bugs_envoi_en_cours = False
