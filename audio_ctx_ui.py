# -*- coding: utf-8 -*-
"""
audio_ctx_ui.py — sons des animations (promotion de rang, récompense, niveau) et musique selon l'écran.

 * son_rang(palier) : fanfare du palier (sons/rang/rang_<palier>.ogg) ; la musique de fond baisse pendant la fanfare puis revient
 * son_recompense() / son_niveau() : sons courts
 * musique_pour_signal(evt) / musique_pour_mode(mode) : change la boucle de fond selon l'écran (dossiers musiques/<contexte>/)
   Un dossier vide ou absent ne change rien : on garde la musique en cours. Rien ne joue si la musique est coupée dans les réglages.
"""
import json
import os
import unicodedata

from kivy.clock import Clock
from kivy.core.audio import SoundLoader

DOSSIER = os.path.dirname(os.path.abspath(__file__))

# signal de Locky -> sous-dossier de musiques/
PAR_SIGNAL = {
    "casse_tete": "approfondissement/casse_tete", "activites": "approfondissement/activite", "ia": "approfondissement/Assistant_ia",
    "defi": "defies/autres", "defi_calcul_mental": "defies/journalier",
    "multi": "multijoueur/même_telephone",
    "hub_multi": "multijoueur/classe", "salle_attente": "multijoueur/classe", "salle_question": "multijoueur/classe", "salle_fin": "multijoueur/classe",
}
# page HTML ouverte (mode de la surcouche) -> sous-dossier
PAR_MODE = {"atl": "approfondissement/atelier", "gra": "approfondissement/3d_et_graphe", "m3d": "approfondissement/3d_et_graphe",
            "etu": "approfondissement/3d_et_graphe"}
SIGNAUX_MENU = {"menu", "choix_mode", "choix_classe", "cours", "stats", "evolution", "parametres"}
NIVEAU_DE_CLASSE = {"6ème": "college", "5ème": "college", "4ème": "college", "3ème": "college", "2nde": "lycee", "1ére": "lycee",
                    "Terminale": "lycee", "1ére année": "Universite", "2éme année": "Universite"}


def slug_palier(tier):
    s = unicodedata.normalize("NFD", str(tier or "")).lower()
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return "_".join(s.replace("-", " ").split()) or "bronze"


def pistes_du_dossier(sous):
    d = os.path.join(DOSSIER, "musiques", *sous.split("/"))
    try:
        return sorted(os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith(".ogg"))
    except Exception:
        return []


class FonctionsAudioContexte:

    # ------------------------------------------------------------------ effets
    def _reg_son(self, cle):
        try:
            return bool(self.reglage(cle))
        except Exception:
            return True

    def _jouer_son(self, nom, volume=0.8):
        if not self._reg_son("fanfares"):
            return
        try:
            from en_ligne import SoundManager
            SoundManager.play(nom, volume)
        except Exception:
            pass

    def son_recompense(self):
        self._jouer_son("recompense", 0.8)

    def son_niveau(self):
        self._jouer_son("niveau_up", 0.8)

    def audio_rangs_infos(self):
        if getattr(self, "_rangs_audio", None) is None:
            try:
                with open(os.path.join(DOSSIER, "sons", "rang", "rangs_audio.json"), encoding="utf-8") as f:
                    self._rangs_audio = json.load(f)
            except Exception:
                self._rangs_audio = {}
        return self._rangs_audio

    def son_rang(self, tier, mini=False):
        """Fanfare du palier. Retourne {duree, impact} (l'animation se cale sur l'instant d'impact)."""
        slug = slug_palier(tier)
        info = self.audio_rangs_infos().get(slug) or {"duree": 5.0, "impact": 0.0}
        self._jouer_son("rang/rang_" + slug, 0.45 if mini else 0.95)
        self._musique_baisser(info["duree"] * (0.5 if mini else 1.0))
        return info

    def _musique_baisser(self, secondes):
        """La musique de fond passe en sourdine pendant la fanfare, puis revient en douceur."""
        snd = getattr(self, "sound", None)
        if not snd:
            return
        plein = getattr(self, "volume_musique", 0.5)
        try:
            snd.volume = plein * 0.2
        except Exception:
            return
        Clock.unschedule(self._musique_remonter)
        self._musique_pas = 0
        Clock.schedule_once(lambda dt: Clock.schedule_interval(self._musique_remonter, 0.15), max(0.3, secondes - 0.8))

    def _musique_remonter(self, dt):
        snd, plein = getattr(self, "sound", None), getattr(self, "volume_musique", 0.5)
        if not snd:
            return False
        self._musique_pas = getattr(self, "_musique_pas", 0) + 1
        try:
            snd.volume = min(plein, plein * (0.2 + 0.16 * self._musique_pas))
        except Exception:
            return False
        return snd.volume < plein

    # ------------------------------------------------------------------ musique selon l'écran
    def _musique_active(self):
        return getattr(self, "musique_active", True) and not getattr(self, "audio_muet", False)

    def musique_contexte(self, sous, pistes=None):
        """Boucle la musique du dossier `sous` ; ne relance rien si c'est déjà elle. Dossier vide : on ne change rien."""
        pistes = pistes or pistes_du_dossier(sous)
        if not pistes or not self._musique_active() or not self._reg_son("musique_contexte"):
            return False
        if getattr(self, "_musique_ctx", None) == sous and getattr(self, "sound", None) and self.sound.state == "play":
            return True
        try:
            Clock.unschedule(self.augmenter_volume)
            Clock.unschedule(self._musique_remonter)
            if self.sound:
                self.sound.stop()
                self.sound.unload()
            i = getattr(self, "_musique_ctx_i", {}).get(sous, 0) % len(pistes)
            self._musique_ctx_i = {**getattr(self, "_musique_ctx_i", {}), sous: i + 1}
            self.sound = SoundLoader.load(pistes[i])
            if not self.sound:
                return False
            self.sound.loop = True
            self.sound.volume = 0.0
            self.sound.play()
            self._musique_ctx = sous
            self._musique_fondu = 0
            Clock.schedule_interval(self._musique_fondu_entrant, 0.15)
            return True
        except Exception:
            return False

    def _musique_fondu_entrant(self, dt):
        snd, plein = getattr(self, "sound", None), getattr(self, "volume_musique", 0.5)
        if not snd:
            return False
        self._musique_fondu += 1
        snd.volume = min(plein, plein * self._musique_fondu / 8.0)
        return snd.volume < plein

    def musique_menu(self):
        """Retour à la playlist du menu (musique de fond normale)."""
        if getattr(self, "_musique_ctx", None) is None:
            return
        self._musique_ctx = None
        try:
            if self.sound:
                self.sound.loop = False
        except Exception:
            pass
        self.jouer_musique_suivante()

    def musique_pour_signal(self, evt):
        if evt in PAR_SIGNAL:
            self.musique_contexte(PAR_SIGNAL[evt])
        elif evt in SIGNAUX_MENU:
            self.musique_menu()

    def musique_pour_mode(self, mode):
        """Mode de la surcouche HTML : atelier, graphes, 3D… ont leur musique ; en revenant à l'avatar on reprend celle de l'écran."""
        if mode in PAR_MODE:
            self._musique_avant_page = getattr(self, "_musique_ctx", None)
            self.musique_contexte(PAR_MODE[mode])
        elif mode == "avatar" and getattr(self, "_musique_ctx", None) in set(PAR_MODE.values()):
            avant = getattr(self, "_musique_avant_page", None)
            if avant and avant not in set(PAR_MODE.values()):
                self.musique_contexte(avant)
            else:
                self.musique_menu()

    def pistes_question(self):
        """Pistes des questions : d'abord celles du niveau (collège / lycée / université), puis les générales."""
        niv = NIVEAU_DE_CLASSE.get(getattr(self, "classe_actuelle", ""), "")
        d = os.path.join(DOSSIER, "musiques", "question")
        generales = sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".ogg")) if os.path.isdir(d) else []
        return (pistes_du_dossier("question/" + niv) if niv else []) + generales
