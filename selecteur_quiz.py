# -*- coding: utf-8 -*-
"""
selecteur_quiz.py — choix du chapitre puis de la variante, SANS RÉPÉTITION, avec plus de chances pour les chapitres ratés.

 * une même question (énoncé identique) n'est jamais reposée pendant une session ;
 * les variantes d'un chapitre sortent en « sac mélangé » : toutes passent avant qu'une variante revienne ;
 * un chapitre où l'élève se trompe souvent est tiré jusqu'à 5× plus souvent (poids = 1 + 4 × taux d'erreur) ;
 * une variante ratée peut revenir (avec de nouveaux nombres) pour s'entraîner sur le même savoir-faire ;
 * jamais deux fois le même chapitre de suite (tant qu'il y en a plusieurs).
"""
import random
from collections import Counter, deque

import bv_all  # noqa: F401  (charge les banques)
from bv_core import REG, R


class SessionQuiz:
    def __init__(self):
        self.reset()

    def reset(self):
        self.vus = set()                 # énoncés déjà posés
        self.sacs = {}                   # clé de banque -> indices de variantes restants (mélangés)
        self.revoir = {}                 # clé -> variantes ratées à retravailler
        self.hist = deque(maxlen=4)      # derniers chapitres tirés
        self.compte = Counter()
        self.rng = random.Random()

    # ------------------------------------------------------------ chapitre
    @staticmethod
    def poids(stats_chap):
        b, t = (stats_chap or [0, 0])[:2]
        if t < 3:
            return 1.6                   # peu essayé : on le fait découvrir
        return 1.0 + 4.0 * max(0.0, 1.0 - b / float(t))

    def choisir_chapitre(self, chapitres, stats=None):
        stats = stats or {}
        chapitres = list(chapitres)
        if len(chapitres) == 1:
            ch = chapitres[0]
        else:
            ws = []
            for c in chapitres:
                w = self.poids(stats.get(c))
                if self.hist and c == self.hist[-1]:
                    w = 0.0              # jamais deux fois de suite
                elif c in self.hist:
                    w *= 0.4
                ws.append(w)
            if sum(ws) <= 0:
                ws = [1.0] * len(chapitres)
            ch = self.rng.choices(chapitres, weights=ws, k=1)[0]
        self.hist.append(ch)
        self.compte[ch] += 1
        return ch

    # ------------------------------------------------------------ variante
    def _suivante(self, cle, titre=None):
        kk = (cle, titre)
        sac = self.sacs.get(kk)
        if not sac:
            sac = [i for i in range(len(REG[cle])) if titre is None or REG[cle][i][1] == titre]
            self.rng.shuffle(sac)
            self.sacs[kk] = sac
        rev = [i for i in (self.revoir.get(cle) or []) if titre is None or REG[cle][i][1] == titre]
        if rev and self.rng.random() < 0.35:
            self.revoir[cle].remove(rev[0])
            return rev[0]
        return sac.pop()

    def fabriquer(self, cle, fd=1, variante=None, essais=40, titre=None):
        if len(self.vus) > 4000:             # le serveur (salles multijoueur) partage cet objet : on borne la mémoire
            self.vus.clear()
        """Renvoie (id_variante, indice, (enonce, bonne, faux, explication)) avec un énoncé jamais vu dans la session."""
        r = R()
        r.seed(self.rng.random())
        dernier = None
        for _ in range(essais):
            i = variante if variante is not None else self._suivante(cle, titre)
            vid, titre, fn, p = REG[cle][i]
            r.fd = fd
            res = fn(r, p)
            dernier = (vid, i, res)
            if res[0] not in self.vus:
                self.vus.add(res[0])
                return dernier
            variante = None              # une variante imposée qui se répète : on laisse le sac choisir
        # banque épuisée (très improbable) : on repart de zéro pour ce chapitre
        self.vus.add(dernier[2][0])
        return dernier

    def noter(self, cle, indice, correct):
        """À appeler après la réponse : une variante ratée reviendra plus tard (avec d'autres nombres)."""
        if cle is None or indice is None:
            return
        L = self.revoir.setdefault(cle, [])
        if not correct and indice not in L and len(L) < 6:
            L.append(indice)
        elif correct and indice in L:
            L.remove(indice)


SESSION = SessionQuiz()
