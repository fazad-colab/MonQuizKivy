# -*- coding: utf-8 -*-
"""Assemble la page de l'Espace Défis (atelier_page.py + defis_generateur.py) en fichiers que Node peut exécuter (dossier _build/)."""
import os, sys
ici = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ici, ".."))
import atelier_page as a
import defis_generateur as g
os.makedirs(os.path.join(ici, "_build"), exist_ok=True)
js = a.JS
i = js.index("\nvar ATL=(function(){")
open(os.path.join(ici, "_build", "base.js"), "w", encoding="utf-8").write(js[:i] + "\nmodule.exports={MOTEUR:MOTEUR,CONTENU:CONTENU,GEN:GEN};")
html = ("<html><head><style>:root{--or:#fa0;--cy:#0ff;--mg:#f0f;--ok:#3f8;--ro:#f35;--mut:#999;--tx:#fff}" + a.CSS + "</style></head><body class='m-atl'>" + a.HTML +
        "<script>var LOG=[];var LK={ev:function(e){LOG.push(e)},fermer:function(){}};" + a.JS + "</script></body></html>")
open(os.path.join(ici, "_build", "page.html"), "w", encoding="utf-8").write(html)
print("page construite :", len(html), "octets")
