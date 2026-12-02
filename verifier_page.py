# -*- coding: utf-8 -*-
"""
verifier_page.py — contrôle AVANT build de l'assemblage de la page HTML de Locky (aucune dépendance à Kivy).

    python verifier_page.py

Vérifie que chaque module (param, rangs, rappels, pages, labo 3D, atelier, primaire) est inclus exactement UNE fois dans la page
et qu'aucun identifiant HTML n'est en double. Il aurait détecté l'erreur d'alias qui avait fait disparaître la Salle des Rangs
(et donc empêché la nouvelle page d'accueil de s'afficher). Code de sortie 0 = tout va bien.
"""
import collections
import importlib
import re
import sys

MODULES = ["param_page", "rangs_page", "rappels_page", "pages_page", "labo3d_page", "atelier_page", "graphes_page", "etude_page", "scanner_page", "primaire_page"]


def main():
    import locky_page
    page = locky_page.page_complete()
    erreurs = []
    for nom in MODULES:
        m = importlib.import_module(nom)
        for partie in ("CSS", "HTML", "JS"):
            texte = getattr(m, partie, "").strip()
            if not texte:
                continue
            n = page.count(texte)
            if n != 1:
                erreurs.append("%s.%s est inclus %d fois (attendu : 1)" % (nom, partie, n))
    ids = []
    for nom in MODULES + ["locky_page"]:
        m = importlib.import_module(nom)
        ids += re.findall(r'\bid="([A-Za-z][\w-]*)"', getattr(m, "HTML", ""))
    for i, n in collections.Counter(ids).items():
        if n > 1:
            erreurs.append("identifiant HTML en double : %s (%d fois)" % (i, n))
    # les alias d'import de locky_page ne doivent pas s'écraser entre eux
    src = open(locky_page.__file__, encoding="utf-8").read()
    alias = re.findall(r"^import \w+ as (_\w+)", src, re.M)
    for a, n in collections.Counter(alias).items():
        if n > 1:
            erreurs.append("alias d'import utilisé %d fois dans locky_page.py : %s" % (n, a))
    if erreurs:
        print("PAGE INVALIDE :")
        for e in erreurs:
            print(" -", e)
        return 1
    print("Page OK : %d modules, chacun inclus une seule fois, %d identifiants HTML uniques, %d octets." % (len(MODULES), len(set(ids)), len(page)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
