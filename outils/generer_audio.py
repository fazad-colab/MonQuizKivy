# -*- coding: utf-8 -*-
"""
generer_audio.py — fabrique TOUS les sons ajoutés à l'application (synthèse numpy + encodage .ogg par ffmpeg). Aucun droit d'auteur : tout est généré.

    python outils/generer_audio.py            # régénère sons/rang/*.ogg, sons/*.ogg et les musiques des dossiers musiques/*/*

Sorties :
    sons/rang/rang_<palier>.ogg   11 fanfares de promotion, de plus en plus longues et riches (Bronze -> Leadership)
    sons/rang/rangs_audio.json    durée + instant de « l'impact » de chaque fanfare (l'animation se cale dessus)
    sons/recompense.ogg           récompense de l'équipe (solution retenue, proposition validée)
    sons/niveau_up.ogg            montée de niveau de Locky / du profil
    musiques/<contexte>/*.ogg     une boucle sans couture par dossier (casse-tête, activités, atelier, IA, défis, multijoueur, questions…)
"""
import json
import os
import subprocess
import sys

import numpy as np
from scipy.signal import fftconvolve, lfilter

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR_FX, SR_MUS = 44100, 32000
rng = np.random.default_rng(7)


# ====================================================================================== briques de synthèse
def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def temps(n, sr):
    return np.arange(n) / sr


def adsr(n, sr, a=0.01, d=0.1, s=0.7, r=0.2):
    a, d, r = int(a * sr), int(d * sr), int(r * sr)
    e = np.ones(n) * s
    a = min(a, n)
    e[:a] = np.linspace(0, 1, a, endpoint=False) if a else e[:a]
    d = min(d, max(0, n - a))
    if d:
        e[a:a + d] = np.linspace(1, s, d)
    r = min(r, n)
    if r:
        e[n - r:] *= np.linspace(1, 0, r)
    return e


def lp(x, fc, sr, ordre=2):
    """Passe-bas Butterworth simple (filtre récursif)."""
    from scipy.signal import butter
    b, a = butter(ordre, min(0.99, fc / (sr / 2)))
    return lfilter(b, a, x)


def hp(x, fc, sr, ordre=2):
    from scipy.signal import butter
    b, a = butter(ordre, min(0.99, fc / (sr / 2)), btype="high")
    return lfilter(b, a, x)


def saw(f, n, sr, harm=12, detune=0.0):
    t = temps(n, sr)
    f = f * (1 + detune)
    y = np.zeros(n)
    for k in range(1, harm + 1):
        if f * k > sr * 0.45:
            break
        y += np.sin(2 * np.pi * f * k * t) / k
    return y * (2 / np.pi)


def bruit(n):
    return rng.standard_normal(n)


def note_cuivre(m, dur, sr, vib=0.0, force=1.0):
    """Cuivre : dents de scie désaccordées, filtre qui s'ouvre à l'attaque."""
    n = int(dur * sr)
    y = saw(mtof(m), n, sr, 14) + 0.7 * saw(mtof(m), n, sr, 14, 0.004) + 0.7 * saw(mtof(m), n, sr, 14, -0.004)
    if vib:
        y *= 1 + vib * np.sin(2 * np.pi * 5.2 * temps(n, sr))
    ouv = lp(y, 1800 + 2600 * force, sr, 2)
    return ouv * adsr(n, sr, 0.03, 0.08, 0.8, min(0.25, dur * 0.4)) * 0.28


def note_cloche(m, dur, sr, brillance=1.0):
    """Cloche / cristal : synthèse FM, partiels inharmoniques qui s'éteignent."""
    n = int(dur * sr)
    t = temps(n, sr)
    f = mtof(m)
    idx = 4.0 * brillance * np.exp(-t * 3.0)
    y = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * 3.5 * t))
    y += 0.35 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 4)
    return y * np.exp(-t * (2.2 / max(0.4, dur) * 2.5)) * 0.3


def note_pluck(m, dur, sr, clair=1.0):
    n = int(dur * sr)
    t = temps(n, sr)
    f = mtof(m)
    y = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (6 + 4 * k)) / k ** 1.2 for k in range(1, 7 if clair else 4))
    return y * 0.35


def note_marimba(m, dur, sr):
    n = int(dur * sr)
    t = temps(n, sr)
    f = mtof(m)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.4 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 18)
    return y * 0.45


def note_rhodes(m, dur, sr):
    n = int(dur * sr)
    t = temps(n, sr)
    f = mtof(m)
    y = np.sin(2 * np.pi * f * t + 1.6 * np.exp(-t * 6) * np.sin(2 * np.pi * f * t)) * np.exp(-t * 1.6)
    y += 0.2 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 5)
    return y * adsr(n, sr, 0.004, 0.05, 1.0, 0.08) * 0.34


def note_pad(m, dur, sr, clair=0.5):
    n = int(dur * sr)
    y = sum(saw(mtof(m), n, sr, 8, d) for d in (-0.006, 0.0, 0.006))
    y = lp(y, 500 + 1800 * clair, sr)
    return y * adsr(n, sr, min(0.5, dur * 0.3), 0.2, 0.8, min(0.7, dur * 0.4)) * 0.16


def note_basse(m, dur, sr, dur_vive=True):
    n = int(dur * sr)
    t = temps(n, sr)
    f = mtof(m)
    y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 6)
    y = np.tanh(y * 1.6) * 0.6
    return y * adsr(n, sr, 0.005, 0.1, 0.7, min(0.12, dur * 0.5)) * 0.5


def choeur(m, dur, sr):
    """Chœur « aah » : dents de scie filtrées + formants, attaque lente."""
    n = int(dur * sr)
    y = sum(saw(mtof(m), n, sr, 20, d) for d in (-0.009, -0.003, 0.003, 0.009))
    f1 = lp(hp(y, 600, sr), 1000, sr) + 0.6 * lp(hp(y, 1500, sr), 2600, sr) + 0.5 * lp(y, 400, sr)
    trem = 1 + 0.04 * np.sin(2 * np.pi * 5.5 * temps(n, sr))
    return f1 * trem * adsr(n, sr, min(1.0, dur * .3), 0.3, 0.85, min(1.5, dur * .45)) * 0.13


def kick(sr, dur=0.28, force=1.0):
    n = int(dur * sr)
    t = temps(n, sr)
    f = 45 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / sr
    y = np.sin(ph) * np.exp(-t * 11) * force
    return np.tanh(y * 1.8) * 0.8


def timbale(sr, m=48, dur=1.2):
    n = int(dur * sr)
    t = temps(n, sr)
    f = mtof(m) * (1 + 0.5 * np.exp(-t * 18))
    y = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 4.2) + lp(bruit(n), 900, sr) * np.exp(-t * 30) * 0.5
    return y * 0.7


def caisse_claire(sr, dur=0.22):
    n = int(dur * sr)
    t = temps(n, sr)
    return (hp(bruit(n), 1200, sr) * np.exp(-t * 22) * 0.55 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 28) * 0.4) * 0.6


def charley(sr, ouvert=False):
    dur = 0.28 if ouvert else 0.06
    n = int(dur * sr)
    t = temps(n, sr)
    return hp(bruit(n), 7000, sr) * np.exp(-t * (14 if ouvert else 80)) * 0.22


def cymbale(sr, dur=3.0, force=1.0):
    n = int(dur * sr)
    t = temps(n, sr)
    return hp(bruit(n), 4500, sr) * np.exp(-t * 1.6) * 0.32 * force


def montee(sr, dur, f0=300, f1=6000, force=1.0):
    """Riser : bruit filtré dont la fréquence monte + tension tonale."""
    n = int(dur * sr)
    t = temps(n, sr)
    fc = np.geomspace(f0, f1, n)
    y = bruit(n)
    out = np.zeros(n)
    blocs = 40
    for i in range(blocs):
        a, b = i * n // blocs, (i + 1) * n // blocs
        out[a:b] = lp(hp(y[a:b], fc[a] * 0.5, sr, 1), fc[a], sr, 1)
    ton = np.sin(2 * np.pi * np.cumsum(np.geomspace(f0 / 3, f1 / 6, n)) / sr) * 0.5
    return (out * 0.9 + ton * 0.4) * (t / dur) ** 2 * 0.5 * force


def impact(sr, dur=2.4, force=1.0):
    """Gros « boum » : sub qui descend + souffle."""
    n = int(dur * sr)
    t = temps(n, sr)
    f = 38 + 70 * np.exp(-t * 6)
    sub = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 1.5)
    souffle = lp(bruit(n), 2500, sr) * np.exp(-t * 4.5) * 0.7
    return np.tanh((sub * 1.2 + souffle) * 1.4) * 0.8 * force


def etincelles(sr, dur, nb, m_bas=84, m_haut=108, gamme=(0, 2, 4, 7, 9), t0=0.0, ecart=None):
    """Pluie de notes aiguës (pentatonique) : « ping » de cristal."""
    n = int(dur * sr)
    out = np.zeros(n)
    for i in range(nb):
        deg = int(rng.integers(0, 15))
        m = m_bas + gamme[deg % len(gamme)] + 12 * (deg // len(gamme))
        m = int(min(m_haut, m))
        t = t0 + (i / max(1, nb - 1)) * (dur - t0 - 0.6) if ecart is None else t0 + i * ecart
        poser(out, note_cloche(m, 0.9, sr, 0.8), t, 0.35 + 0.4 * rng.random(), sr)
    return out


def poser(piste, son, t, gain, sr):
    a = int(t * sr)
    if a >= len(piste) or a < 0:
        return
    b = min(len(piste), a + len(son))
    piste[a:b] += son[:b - a] * gain


def reverb(x, sr, duree=1.8, humide=0.3, sombre=0.55):
    n = int(duree * sr)
    t = temps(n, sr)
    ir = bruit(n) * np.exp(-t * (6.5 / duree))
    ir = lp(ir, 3800 * (1 - 0.5 * sombre) + 800, sr, 1)
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    return x * (1 - humide) + fftconvolve(x, ir)[:len(x)] * humide * 3.0


def stereo(l, r=None, largeur=0.0, sr=SR_FX):
    """Mono -> stéréo élargi par un très léger décalage (effet Haas)."""
    if r is not None:
        return np.stack([l, r], 1)
    d = int(0.011 * sr)
    gauche = l.copy()
    droite = np.concatenate([np.zeros(d), l[:-d]]) if largeur else l.copy()
    return np.stack([gauche, droite * (1 if largeur else 1)], 1)


def normaliser(y, crete=0.89):
    y = np.asarray(y)
    m = np.max(np.abs(y)) + 1e-9
    return y / m * crete


def encoder(y, chemin, sr, qualite=3):
    """float [-1,1] (n,) ou (n,2) -> .ogg Vorbis via ffmpeg."""
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    y = np.clip(y, -1, 1)
    pcm = (y * 32767).astype("<i2")
    canaux = 1 if pcm.ndim == 1 else pcm.shape[1]
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(sr), "-ac", str(canaux), "-i", "-",
           "-c:a", "libvorbis", "-q:a", str(qualite), chemin]
    subprocess.run(cmd, input=pcm.tobytes(), check=True)
    return os.path.getsize(chemin)


# ====================================================================================== FANFARES DE PROMOTION
PALIERS = [("bronze", "Bronze"), ("argent", "Argent"), ("or", "Or"), ("platine", "Platine"), ("diamant", "Diamant"),
           ("heroique", "Héroïque"), ("maitre", "Maître"), ("grand_maitre", "Grand Maître"), ("master", "Master"),
           ("grand_master", "Grand Master"), ("leadership", "Leadership")]


def fanfare(k):
    """k = 0 (Bronze) … 10 (Leadership). Plus k est grand, plus la fanfare est LONGUE, PLEINE et GRANDIOSE :
       k>=0 cuivres · k>=2 timbales + cymbale · k>=3 cloches · k>=4 montée + impact · k>=5 chœur · k>=6 sub-boom
       k>=7 cascade d'étincelles · k>=8 double impact + cuivres en octaves · k>=9 finale de cuivres · k=10 couronnement."""
    sr = SR_FX
    duree = 2.8 + 0.78 * k
    n = int((duree + 2.5) * sr)
    piste = np.zeros(n)
    racine = 55 + (0, 0, 2, 3, 5, 5, 7, 8, 10, 12, 12)[k]            # la tonalité monte avec le rang
    # temps de l'impact (fin de la montée) : 0 pour les petits rangs, plus tard pour les grands
    t_imp = 0.0 if k < 4 else 0.9 + 0.12 * (k - 4)
    if k >= 4:
        poser(piste, montee(sr, t_imp + 0.05, 250, 7000, 0.7 + 0.04 * k), 0.0, 1.0, sr)
    # ---- motif de cuivres (do-mi-sol-do' …) : plus de notes et plus d'octaves selon le rang
    motif = [0, 4, 7, 12, 16, 19, 24][:3 + (k + 1) // 2]
    pas = 0.17 if k < 5 else 0.15
    for i, d in enumerate(motif):
        m = racine + 12 + d
        poser(piste, note_cuivre(m, 0.34 + 0.05 * (k > 6), sr, 0.02, 0.6 + 0.04 * k), t_imp + i * pas, 0.9, sr)
        if k >= 8:
            poser(piste, note_cuivre(m - 12, 0.36, sr, 0.02, 0.9), t_imp + i * pas, 0.7, sr)
    t_fin = t_imp + len(motif) * pas
    # ---- accord final tenu (cuivres), de plus en plus riche
    accord = [0, 4, 7] + ([12] if k >= 2 else []) + ([16] if k >= 5 else []) + ([19, 24] if k >= 8 else [])
    tenue = 0.8 + 0.2 * k
    for d in accord:
        poser(piste, note_cuivre(racine + 12 + d, tenue, sr, 0.03, 0.9 + 0.01 * k), t_fin, 0.8, sr)
        if k >= 7:
            poser(piste, note_cuivre(racine + d, tenue, sr, 0.03, 1.0), t_fin, 0.6, sr)
    # ---- percussions
    if k >= 2:
        for i in range(2 + k // 2):
            poser(piste, timbale(sr, 43 + (i % 2) * 5), t_imp + i * pas * 0.5, 0.35 + 0.05 * k, sr)
        poser(piste, cymbale(sr, 1.6 + 0.25 * k, 0.5 + 0.05 * k), t_fin, 0.8, sr)
    if k >= 4:
        poser(piste, impact(sr, 2.0 + 0.1 * k, 0.7 + 0.03 * k), t_imp, 0.95, sr)
        poser(piste, kick(sr, 0.3, 1.0), t_imp, 0.9, sr)
    if k >= 6:
        poser(piste, impact(sr, 3.0, 1.0), t_imp + 0.02, 0.5, sr)
    if k >= 8:                                                        # deuxième coup, plus bas, juste avant l'accord final
        poser(piste, impact(sr, 2.6, 0.9), t_fin - 0.03, 0.8, sr)
        poser(piste, kick(sr, 0.34, 1.0), t_fin - 0.03, 0.8, sr)
    # ---- cloches / cristaux
    if k >= 3:
        arp = [0, 7, 12, 16, 19, 24, 28, 31, 36]
        nb = 3 + k
        for i in range(nb):
            poser(piste, note_cloche(racine + 24 + arp[i % len(arp)], 1.2, sr, 1.0), t_imp + 0.08 + i * 0.09, 0.55, sr)
    if k >= 7:                                                        # cascade d'étincelles aiguës sur la tenue
        piste += etincelles(sr, len(piste) / sr, 10 + 3 * k, racine + 36, racine + 60, t0=t_fin, ecart=(duree - t_fin) / (10 + 3 * k))[:len(piste)]
    # ---- chœur
    if k >= 5:
        for d in [0, 7, 12, 16][:2 + (k >= 7) + (k >= 9)]:
            poser(piste, choeur(racine + d, duree - t_imp + 1.2, sr), t_imp * 0.8, 0.9, sr)
    # ---- couronnement : fanfare de trompettes aiguës + « shimmer » éternel (Leadership)
    if k == 10:
        for i, d in enumerate([12, 16, 19, 24, 28, 31, 36]):
            poser(piste, note_cuivre(racine + 12 + d, 0.28, sr, 0.0, 1.0), t_fin + 0.9 + i * 0.12, 0.55, sr)
        poser(piste, cymbale(sr, 4.0, 1.0), t_fin + 1.8, 0.7, sr)
        poser(piste, impact(sr, 3.0, 1.0), t_fin + 1.8, 0.7, sr)
    # ---- mastering
    piste = reverb(piste, sr, 1.2 + 0.12 * k, 0.16 + 0.017 * k)
    piste = np.tanh(normaliser(piste, 1.0) * (0.9 + 0.01 * k)) * 0.95
    # fondu de sortie
    fo = int(1.1 * sr)
    piste[-fo:] *= np.linspace(1, 0, fo)
    piste = piste[:int((duree + 1.8) * sr)]
    return stereo(normaliser(piste, 0.8), largeur=True, sr=sr), duree + 1.8, t_imp


def effet_recompense():
    """Petit « cling » de pièces + arpège ascendant : gain de RP."""
    sr = SR_FX
    p = np.zeros(int(2.0 * sr))
    for i, m in enumerate([76, 79, 83, 88]):
        poser(p, note_cloche(m, 0.9, sr, 0.9), 0.0 + i * 0.075, 0.6, sr)
    for i in range(7):
        poser(p, note_cloche(95 + int(rng.integers(0, 5)), 0.5, sr, 1.2), 0.32 + i * 0.05, 0.25, sr)
    poser(p, note_cuivre(72, 0.5, sr, 0, 0.5), 0.28, 0.4, sr)
    poser(p, note_cuivre(79, 0.5, sr, 0, 0.5), 0.28, 0.35, sr)
    p = reverb(p, sr, 1.0, 0.2)
    return stereo(normaliser(p, 0.85), largeur=True, sr=sr)


def effet_niveau():
    sr = SR_FX
    p = np.zeros(int(2.6 * sr))
    for i, m in enumerate([67, 71, 74, 79, 83]):
        poser(p, note_cuivre(m, 0.3, sr, 0, 0.7), i * 0.11, 0.7, sr)
    for d in (0, 4, 7, 12):
        poser(p, note_cuivre(79 + d, 1.0, sr, 0.02, 0.9), 0.6, 0.6, sr)
    poser(p, cymbale(sr, 1.5, 0.6), 0.6, 0.6, sr)
    poser(p, timbale(sr, 48), 0.6, 0.6, sr)
    for i in range(6):
        poser(p, note_cloche(91 + [0, 4, 7][i % 3], 0.8, sr), 0.65 + i * 0.1, 0.3, sr)
    p = reverb(p, sr, 1.3, 0.22)
    return stereo(normaliser(p, 0.88), largeur=True, sr=sr)


# ====================================================================================== MUSIQUES DE CONTEXTE (boucles sans couture)
GAMMES = {"maj": [0, 2, 4, 5, 7, 9, 11], "min": [0, 2, 3, 5, 7, 8, 10], "dor": [0, 2, 3, 5, 7, 9, 10], "pent": [0, 2, 4, 7, 9], "lyd": [0, 2, 4, 6, 7, 9, 11]}


def accord(racine, gamme, degre, taille=3):
    g = GAMMES[gamme]
    out = []
    for i in range(taille):
        j = degre + 2 * i
        out.append(racine + g[j % len(g)] + 12 * (j // len(g)))
    return out


# thème : bpm, racine MIDI, gamme, progression (degrés), instrument mélodique, batterie, densité du motif, caractère de la basse
THEMES = {
    "approfondissement/3d_et_graphe":   dict(bpm=88,  racine=57, g="dor",  prog=[0, 5, 3, 4],  lead="cloche",   drums="doux",   dens=.55, basse="long",  arp=True,  nom="espace_3d_graphe"),
    "approfondissement/Assistant_ia":   dict(bpm=100, racine=60, g="lyd",  prog=[0, 4, 5, 3],  lead="pluck",    drums="minimal", dens=.5, basse="pulse", arp=True,  nom="assistant_ia"),
    "approfondissement/activite":       dict(bpm=112, racine=60, g="maj",  prog=[0, 3, 4, 0],  lead="marimba",  drums="joyeux", dens=.8,  basse="saute", arp=False, nom="activite"),
    "approfondissement/atelier":        dict(bpm=78,  racine=55, g="maj",  prog=[1, 4, 0, 5],  lead="rhodes",   drums="lofi",   dens=.45, basse="long",  arp=False, nom="atelier"),
    "approfondissement/casse_tete":     dict(bpm=94,  racine=57, g="min",  prog=[0, 5, 2, 6],  lead="pluck",    drums="minimal", dens=.6, basse="pulse", arp=True,  nom="casse_tete"),
    "defies/journalier":                dict(bpm=122, racine=62, g="maj",  prog=[0, 4, 5, 3],  lead="marimba",  drums="energie", dens=.85, basse="saute", arp=True, nom="defi_journalier"),
    "defies/autres":                    dict(bpm=128, racine=57, g="min",  prog=[0, 5, 3, 6],  lead="saw",      drums="energie", dens=.8, basse="pulse", arp=True,  nom="defi_intense"),
    "multijoueur/classe":               dict(bpm=124, racine=60, g="maj",  prog=[0, 5, 3, 4],  lead="saw",      drums="energie", dens=.8, basse="saute", arp=True,  nom="classe_en_ligne"),
    "multijoueur/même_telephone":       dict(bpm=116, racine=64, g="pent", prog=[0, 3, 4, 3],  lead="marimba",  drums="joyeux", dens=.9,  basse="saute", arp=False, nom="meme_telephone"),
    "question/Universite":              dict(bpm=72,  racine=52, g="min",  prog=[0, 5, 3, 4],  lead="rhodes",   drums="aucune", dens=.35, basse="long",  arp=True,  nom="universite"),
    "question/college":                 dict(bpm=100, racine=62, g="maj",  prog=[0, 4, 5, 3],  lead="marimba",  drums="doux",   dens=.65, basse="saute", arp=False, nom="college"),
    "question/lycee":                   dict(bpm=90,  racine=55, g="dor",  prog=[0, 3, 4, 5],  lead="pluck",    drums="lofi",   dens=.55, basse="pulse", arp=True,  nom="lycee"),
}


def composer(cle, th, barres=16):
    """Une boucle de `barres` mesures (4 temps), sans couture : la queue de réverbération est repliée sur le début."""
    sr = SR_MUS
    bpm, r = th["bpm"], th["racine"]
    temps_s = 60.0 / bpm
    mesure = 4 * temps_s
    total = int(barres * mesure * sr)
    queue = int(3.0 * sr)
    L = np.zeros(total + queue)
    local = np.random.default_rng(abs(hash(cle)) % (2 ** 32) if False else sum(ord(c) for c in cle))
    g = GAMMES[th["g"]]
    prog = th["prog"]
    # ---- nappe + basse + arpèges
    for b in range(barres):
        deg = prog[b % len(prog)]
        ac = accord(r, th["g"], deg, 4)
        t0 = b * mesure
        for m in ac[:3]:
            poser(L, note_pad(m, mesure * 1.05, sr, 0.4), t0, 0.8, sr)
        bm = r - 12 + g[deg % len(g)]
        if th["basse"] == "long":
            poser(L, note_basse(bm, mesure * 0.95, sr), t0, 0.8, sr)
        elif th["basse"] == "pulse":
            for i in range(8):
                poser(L, note_basse(bm if i % 4 else bm + 12 * (i == 4), temps_s * 0.4, sr), t0 + i * temps_s / 2, 0.55 + 0.2 * (i % 2 == 0), sr)
        else:                                                                 # « saute » : tonique-quinte-octave
            for i, dm in enumerate([0, 7, 12, 7, 0, 7, 12, 10]):
                poser(L, note_basse(bm + dm, temps_s * 0.45, sr), t0 + i * temps_s / 2, 0.6, sr)
        if th["arp"]:
            for i in range(16):
                m = ac[(i * 2 + (i // 4)) % 4] + 12 * (1 + (i % 8 == 7))
                if local.random() < 0.35 + 0.55 * th["dens"]:
                    poser(L, note_pluck(m, 0.25, sr), t0 + i * temps_s / 4, 0.22 + 0.1 * (i % 4 == 0), sr)
    # ---- mélodie : un motif de 4 mesures (rythme + degrés) répété, varié à la 3e/4e répétition
    motifs = []
    for _ in range(2):
        notes = []
        pos = 0.0
        deg = int(local.integers(0, 5))
        while pos < 4 * 4 - 0.01:
            long = float(local.choice([0.5, 0.5, 1.0, 1.0, 1.5, 2.0]))
            if local.random() < th["dens"] or pos % 4 == 0:
                deg = int(np.clip(deg + local.choice([-2, -1, -1, 0, 1, 1, 2, 3]), -2, 9))
                notes.append((pos, long, deg))
            pos += long
        motifs.append(notes)
    for b in range(0, barres, 4):
        motif = motifs[(b // 4) % 2 if b >= 8 else 0]
        deg_acc = prog[b % len(prog)]
        for (pos, long, deg) in motif:
            m = r + 12 + g[deg % len(g)] + 12 * (deg // len(g))
            t = b * mesure + pos * temps_s
            if t >= total / sr:
                continue
            nm = th["lead"]
            d = min(long * temps_s * 0.95, 1.6)
            if nm == "cloche":
                s = note_cloche(m, max(d, 0.8), sr, .6)
            elif nm == "pluck":
                s = note_pluck(m, max(d, .4), sr)
            elif nm == "marimba":
                s = note_marimba(m, max(d, .35), sr)
            elif nm == "rhodes":
                s = note_rhodes(m, max(d, .6), sr)
            else:
                s = note_cuivre(m, max(d, .25), sr, 0.0, 0.2) * 0.8
            poser(L, s, t, 0.5, sr)
    # ---- batterie
    dr = th["drums"]
    for b in range(barres):
        t0 = b * mesure
        if dr in ("energie", "joyeux", "doux", "lofi"):
            for i in range(4):
                if dr == "energie" or (dr == "joyeux" and i in (0, 2)) or (dr == "doux" and i in (0, 2)) or (dr == "lofi" and i in (0, 2) and (b % 2 == 0 or i == 0)):
                    poser(L, kick(sr, 0.22, 0.9 if dr != "doux" else .55), t0 + i * temps_s, 0.55 if dr != "lofi" else 0.4, sr)
            for i in (1, 3):
                if dr != "minimal":
                    poser(L, caisse_claire(sr), t0 + i * temps_s, 0.35 if dr in ("energie", "joyeux") else 0.22, sr)
            for i in range(8):
                swing = (temps_s / 6.0) if (dr == "lofi" and i % 2) else 0
                poser(L, charley(sr, i % 4 == 3 and dr == "energie"), t0 + i * temps_s / 2 + swing, 0.5 if i % 2 else 0.7, sr)
        elif dr == "minimal":
            poser(L, kick(sr, 0.2, 0.55), t0, 0.35, sr)
            poser(L, charley(sr), t0 + temps_s * 2.5, 0.5, sr)
            poser(L, charley(sr), t0 + temps_s * 3.5, 0.4, sr)
        if b % 4 == 3 and dr in ("energie", "joyeux"):                       # petit roulement de fin de phrase
            for i in range(4):
                poser(L, caisse_claire(sr), t0 + 3.5 * temps_s + i * temps_s / 8, 0.2 + 0.05 * i, sr)
    # ---- espace + boucle sans couture
    R = reverb(L, sr, 2.2, 0.28)
    R[:queue] += R[total:total + queue]
    out = R[:total]
    # deuxième voix décalée pour une vraie image stéréo
    d = int(0.017 * sr)
    droite = np.concatenate([np.zeros(d), out[:-d]])
    st = np.stack([out, 0.6 * out + 0.4 * droite], 1)
    return np.tanh(normaliser(st, 1.0) * 1.15) * 0.8


def generer_tout(seulement=None):
    infos = {}
    # --- fanfares
    if not seulement or "rang" in seulement:
        for k, (slug, nom) in enumerate(PALIERS):
            y, dur, imp = fanfare(k)
            taille = encoder(y, os.path.join(RACINE, "sons", "rang", "rang_%s.ogg" % slug), SR_FX, 4)
            infos[slug] = {"duree": round(dur, 2), "impact": round(imp, 2), "palier": nom, "k": k}
            print("  fanfare %-13s %5.1fs  impact à %.2fs  %4d Ko" % (nom, dur, imp, taille // 1024))
        with open(os.path.join(RACINE, "sons", "rang", "rangs_audio.json"), "w", encoding="utf-8") as f:
            json.dump(infos, f, ensure_ascii=False, indent=1)
    # --- effets
    if not seulement or "effets" in seulement:
        for nom, y in (("recompense", effet_recompense()), ("niveau_up", effet_niveau())):
            print("  effet %-11s %4d Ko" % (nom, encoder(y, os.path.join(RACINE, "sons", nom + ".ogg"), SR_FX, 4) // 1024))
    # --- musiques
    if not seulement or "musiques" in seulement:
        for dossier, th in THEMES.items():
            y = composer(dossier, th)
            chemin = os.path.join(RACINE, "musiques", dossier, "%s.ogg" % th["nom"])
            taille = encoder(y, chemin, SR_MUS, 2)
            print("  musique %-34s %4.0fs  %4d Ko" % (dossier, len(y) / SR_MUS, taille // 1024))


if __name__ == "__main__":
    generer_tout(set(sys.argv[1:]) or None)
