# -*- coding: utf-8 -*-
"""
bepc_ui.py — correction d'un énoncé lu par le SCANNER (ou tapé) : un seul point d'entrée, plus de menu « BEPC » ni « Étude » à part.
Le texte (corrigé par l'élève si besoin) est découpé en questions ; chaque question est résolue par le moteur exact (bepc_corrige) avec les données
de l'énoncé ; le résultat s'affiche en blocs repliables, question par question. Si l'énoncé est une étude de fonction (f(x) = … ; domaine, limites,
variations…), il est confié à l'Étude de fonctions.
"""
import re

from bepc_corrige import TYPES_PRIS_EN_CHARGE, cle
from bepc_exercice import corriger_exercice

ETUDE_FONCTION = re.compile(r"etud\w+ (?:la |les )?(?:fonction|variation)|tableau de variation|limite|derivee|asymptote|f\s*\(\s*x\s*\)\s*=[^\n]*\n[^\n]*(?:etud|variation)", re.I)


def blocs_solution(sol, prefixe=""):
    """Sol -> blocs repliables {t, h}. Les lignes de calcul gardent leur indentation visible par un retrait."""
    sections, titre, lignes = [], prefixe + "Rédaction", []
    etiq = {"astuce": "💡 ", "piege": "⚠️ ", "verif": "✅ Vérification : "}
    for k, t in sol.blocs:
        if k == "h":
            if lignes:
                sections.append({"t": titre, "h": "\n".join(lignes)})
            titre, lignes = prefixe + t, []
        elif k == "m":
            lignes.append("▫ " + t.strip())
        elif k == "rep":
            continue
        else:
            lignes.append(etiq.get(k, "") + t)
    if lignes:
        sections.append({"t": titre, "h": "\n".join(lignes)})
    return sections


def blocs_exercice(exo):
    blocs = []
    if exo.intro:
        blocs.append({"t": "📋 Énoncé", "h": exo.intro})
    # récapitulatif en tête : toutes les réponses d'un coup d'œil
    recap = []
    for q in exo.questions:
        recap.append("%s) %s" % (q.num, q.sol.reponse if q.sol else "— non corrigée automatiquement —"))
    blocs.append({"t": "✅ Réponses (%s)" % exo.resume(), "h": "\n".join(recap)})
    for q in exo.questions:
        if q.sol:
            sec = blocs_solution(q.sol, "Q%s · " % q.num)
            tete = {"t": "Question %s — %s" % (q.num, q.texte[:60] + ("…" if len(q.texte) > 60 else "")), "h": q.sol.reponse}
            blocs.append(tete)
            blocs += sec
        else:
            blocs.append({"t": "Question %s — %s" % (q.num, q.texte[:60]), "h": q.erreur + "\nRecopie-la plus simplement (fractions a/b, puissances x²) ou corrige le texte lu."})
    return blocs


class FonctionsBepc:

    def scanner_corriger(self, texte):
        """Appelé par le scanner (bouton CORRIGER) avec le texte lu / corrigé."""
        texte = (texte or "").strip()
        if not texte:
            return False
        if ETUDE_FONCTION.search(cle(texte)) and re.search(r"f\s*\(\s*x\s*\)", texte):
            self.page_etude(texte)                       # étude de fonction : moteur dédié (domaine, limites, variations, courbe)
            return True
        try:
            exo = corriger_exercice(texte)
        except Exception as e:
            try:
                self.bug_signaler("logique", "Correction d'énoncé : %s" % type(e).__name__, "%s\n%s" % (e, texte[:400]), "avertissement", {"longueur": len(texte)})
            except Exception:
                pass
            self._scn_corr_erreur(texte, "Je n'ai pas réussi à lire cet énoncé (%s)." % type(e).__name__)
            return False
        self.page_menu("Correction de l'énoncé", exo.resume(), blocs=blocs_exercice(exo),
                       sections=[("", [{"t": "Corriger un autre énoncé", "d": "Scanner ou écrire", "i": "📷", "col": "#00f0ff", "cb": lambda: self.page_scanner()}])],
                       retour=lambda: self.page_scanner())
        try:
            self.succes_incr("corrections_enonces")
        except Exception:
            pass
        return True

    def _scn_corr_erreur(self, texte, msg):
        self.page_menu("Énoncé illisible", msg, blocs=[{"t": "Texte reçu", "h": texte[:600]}, {"t": "Ce que je sais corriger", "h": "\n".join("• " + t for t in TYPES_PRIS_EN_CHARGE)}],
                       retour=lambda: self.page_scanner())
