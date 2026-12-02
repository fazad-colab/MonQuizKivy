# -*- coding: utf-8 -*-
"""
reseau_utils.py — petits outils réseau sans dépendance à Kivy (donc testables).

Quand le serveur plante au démarrage, PythonAnywhere répond par une page HTML d'erreur. Sans filtre, cette page
s'affichait telle quelle dans l'application (voir la capture « Something went wrong while trying to load this website »).
"""

MSG_PANNE = "Le serveur est indisponible pour le moment (il redémarre peut-être). Tu peux continuer hors ligne, je réessaie automatiquement."

_MARQUES_HTML = ("<html", "<!doctype", "<p>", "</div>", "<body", "<iframe", "something went wrong", "502 bad gateway", "503 service", "504 gateway")


def ressemble_a_du_html(texte):
    bas = str(texte).lower()
    return any(m in bas for m in _MARQUES_HTML)


def texte_propre(e, defaut="erreur serveur"):
    """Message lisible pour l'élève : jamais de HTML brut, longueur limitée."""
    t = str(e if e is not None else defaut).strip() or defaut
    if ressemble_a_du_html(t):
        return MSG_PANNE
    return t[:200]


def est_panne_serveur(msg):
    return msg == MSG_PANNE
