# -*- coding: utf-8 -*-
"""succes_ui.py — écrans Trophées / Réalisations / Récompenses (style « Réalisations » de Free Fire) + enregistrement des progrès."""
import time

import succes_core as core
from programme_officiel import PROGRESSION_OFFICIELLE

CYAN, MAG, VERT, AMBRE, VIOLET, ROUGE, BLEU = "#00f0ff", "#ff2bd6", "#39ff88", "#ffb000", "#9d6bff", "#ff3b5c", "#3d8bff"
COUL_NIVEAU = ["#cd7f32", "#c0c8d6", "#ffd24a", "#7fe9ff", "#b58cff"]
CATS = [("bataille", "Bataille", "⚔️", ROUGE, "Questions, combos, examens, classes et chapitres"),
        ("collectionneur", "Collectionneur", "🗂️", VERT, "Explorer les chapitres, lire les cours, obtenir des trophées"),
        ("carriere", "Carrière", "🧭", CYAN, "Régularité, niveau de profil et points de rang"),
        ("evenement", "Événement", "🎉", MAG, "Moments particuliers : nuit, week-end, fêtes…")]
PAR_PAGE = 30


class FonctionsSucces:

    # ------------------------------------------------------------------ données
    def succes_init(self):
        self.succes_data = core._sain({})
        self._succes_cat = None

    def succes_catalogue(self):
        if getattr(self, "_succes_cat", None) is None:
            self._succes_cat = core.definir(PROGRESSION_OFFICIELLE)
        return self._succes_cat

    def succes_ctx(self):
        return {"niveau": getattr(self, "niveau_profil", 1), "points_rang": getattr(self, "points_de_rang", 0)}

    def succes_verifier(self):
        """Débloque ce qui est atteint ; annonce les nouveautés par Locky ; sauvegarde."""
        d = core._sain(self.succes_data)
        nouveaux = core.evaluer(d, self.succes_catalogue(), self.succes_ctx())
        if nouveaux:
            # un trophée débloqué peut en débloquer d'autres (compteur « trophées »)
            nouveaux += core.evaluer(d, self.succes_catalogue(), self.succes_ctx())
            t = [x for k, x in nouveaux if k == "trophee"]
            r = [x for k, x in nouveaux if k == "realisation"]
            if t:
                msg = "🏆 Trophée : %s !" % t[-1]["titre"]
            else:
                msg = "🎖️ Réalisation : %s" % r[-1]["titre"]
            if len(nouveaux) > 1:
                msg += "  (+%d autres)" % (len(nouveaux) - 1)
            try:
                self.mascotte.bulle_label.text = msg
            except Exception:
                pass
        return nouveaux

    def succes_apres_reponse(self, classe, chapitre, correct):
        rapide = False
        try:
            rapide = bool(correct) and (time.time() - float(self.temps_debut_question or 0)) < 7.0
        except Exception:
            pass
        core.noter_reponse(self.succes_data, classe, chapitre, bool(correct), rapide=rapide, combo=getattr(self, "combo", 0))
        self.succes_verifier()

    def succes_session(self, classe=None):
        core.noter_session(self.succes_data)
        core.noter_jour(self.succes_data)
        self.succes_verifier()

    def succes_examen(self, note_sur_20):
        core.noter_examen(self.succes_data, float(note_sur_20))
        self.succes_verifier()

    def succes_incr(self, cle, n=1):
        core.incrementer(self.succes_data, cle, n)
        self.succes_verifier()

    # ------------------------------------------------------------------ pages
    def _succes_nb(self, cat=None):
        cat_l = self.succes_catalogue()
        d = self.succes_data
        tot = [r for r in cat_l if cat is None or r["cat"] == cat]
        return sum(1 for r in tot if r["id"] in d["dates"]), len(tot)

    def page_trophees(self):
        d = core._sain(self.succes_data)
        self.succes_verifier()
        fams = {}
        for t in core.TROPHEES:
            fams.setdefault(t["famille"], []).append(t)
        obtenus = sum(1 for t in core.TROPHEES if t["id"] in d["dates"])
        items = []
        for nom, L in fams.items():
            atteints = [t for t in L if t["id"] in d["dates"]]
            suivant = next((t for t in L if t["id"] not in d["dates"]), None)
            haut = atteints[-1] if atteints else None
            val = core.valeur(d, L[0]["cle"], self.succes_ctx())
            if suivant:
                prec = atteints[-1]["seuil"] if atteints else 0
                pct = max(0, min(100, int(100 * (val - prec) / max(1, suivant["seuil"] - prec))))
                desc = "%s  —  %d / %d" % (suivant["desc"], min(val, suivant["seuil"]), suivant["seuil"])
            else:
                pct, desc = 100, "Tous les niveaux obtenus : bravo !"
            col = COUL_NIVEAU[len(atteints) - 1] if atteints else "#5b5f86"
            items.append({"t": "%s %s" % (L[0]["icone"], nom), "d": desc, "i": haut["emoji"] if haut else "🔒", "col": col, "bar": pct,
                          "tag": "%d/5" % len(atteints), "cb": (lambda n=nom: self.page_trophee_detail(n))})
        return self.page_menu("Mes trophées", "[b]%d[/b] trophées obtenus sur [b]100[/b] · 20 familles × 5 niveaux (Bronze → Diamant)." % obtenus,
                              [("Familles de trophées", items)], dock=True)

    def page_trophee_detail(self, famille):
        d = core._sain(self.succes_data)
        L = [t for t in core.TROPHEES if t["famille"] == famille]
        items = []
        for k, t in enumerate(L):
            ok = t["id"] in d["dates"]
            items.append({"t": "%s %s" % (t["emoji"], t["niveau"]), "d": t["desc"] + (("  ·  obtenu le %s" % d["dates"][t["id"]]) if ok else ""),
                          "i": t["emoji"], "col": COUL_NIVEAU[k], "tag": ("+%d pts" % t["points"]) if ok else "", "etat": None if ok else "lock",
                          "msg": "À débloquer : %s" % t["desc"], "cb": lambda: None})
        return self.page_menu(famille, "Les 5 niveaux de ce trophée.", [("Niveaux", items)])

    def page_realisations(self):
        d = core._sain(self.succes_data)
        self.succes_verifier()
        cat = self.succes_catalogue()
        pts = core.points(d, cat)
        nb, tot = self._succes_nb()
        a_reclamer = sum(1 for s, rec, att, _ in core.paliers(d, cat, "glob") if att and not rec)
        items = [{"t": "Points globaux", "d": "%d points d'activité · récompenses à chaque palier" % pts, "i": "🏆", "col": AMBRE,
                  "tag": ("🎁 %d" % a_reclamer) if a_reclamer else "", "cb": lambda: self.page_recompenses("glob")}]
        for cle, nom, ic, col, desc in CATS:
            p = core.points(d, cat, cle)
            n, t = self._succes_nb(cle)
            nr = sum(1 for s, rec, att, _ in core.paliers(d, cat, cle) if att and not rec)
            items.append({"t": nom, "d": "%d pts · %d/%d réalisations  —  %s" % (p, n, t, desc), "i": ic, "col": col, "bar": int(100 * n / max(1, t)),
                          "tag": ("🎁 %d" % nr) if nr else "", "cb": (lambda c=cle: self.page_liste_realisations(c, 0))})
        recents = sorted((r for r in cat if r["id"] in d["dates"]), key=lambda r: d["dates"][r["id"]], reverse=True)[:6]
        sec = [("Mes réalisations", items)]
        if recents:
            sec.append(("Dernières réalisations", [{"t": r["titre"], "d": "%s · %s" % (r["desc"], d["dates"][r["id"]]), "i": "✅", "col": VERT, "tag": "+%d" % r["points"],
                                                    "cb": lambda: None} for r in recents]))
        titres = d.get("titres") or []
        return self.page_menu("Réalisations", "Gagne des [b]points d'activité[/b] en jouant : ils débloquent des récompenses.", sec,
                              infos=[("Points d'activité", str(pts)), ("Réalisations", "%d / %d" % (nb, tot)),
                                     ("Trophées", "%d / 100" % sum(1 for t in core.TROPHEES if t["id"] in d["dates"])),
                                     ("Titres", ", ".join(titres) if titres else "aucun")])

    def page_liste_realisations(self, cat, page=0):
        d = core._sain(self.succes_data)
        L = [r for r in self.succes_catalogue() if r["cat"] == cat]
        L.sort(key=lambda r: (r["id"] not in d["dates"], -(core.valeur(d, r["cle"], self.succes_ctx()) / float(r["seuil"]))))
        nom = next(c[1] for c in CATS if c[0] == cat)
        col = next(c[3] for c in CATS if c[0] == cat)
        morceau = L[page * PAR_PAGE:(page + 1) * PAR_PAGE]
        items = []
        for r in morceau:
            ok = r["id"] in d["dates"]
            val = core.valeur(d, r["cle"], self.succes_ctx())
            items.append({"t": r["titre"], "d": r["desc"] + (("  ·  %s" % d["dates"][r["id"]]) if ok else "  ·  %d / %d" % (min(val, r["seuil"]), r["seuil"])),
                          "i": "✅" if ok else "🎯", "col": VERT if ok else col, "bar": 100 if ok else int(100 * min(val, r["seuil"]) / max(1, r["seuil"])),
                          "tag": "+%d" % r["points"], "cb": lambda: None})
        nav = []
        if page > 0:
            nav.append({"t": "‹ Page précédente", "i": "⬅️", "col": CYAN, "cb": lambda: self.page_liste_realisations(cat, page - 1)})
        if (page + 1) * PAR_PAGE < len(L):
            nav.append({"t": "Page suivante ›", "i": "➡️", "col": CYAN, "cb": lambda: self.page_liste_realisations(cat, page + 1)})
        n, t = self._succes_nb(cat)
        secs = [("%s — page %d/%d" % (nom, page + 1, max(1, -(-len(L) // PAR_PAGE))), items)]
        if nav:
            secs.append(("Navigation", nav))
        return self.page_menu(nom, "%d / %d réalisations · %d points gagnés." % (n, t, core.points(d, self.succes_catalogue(), cat)), secs)

    def page_recompenses(self, portee="glob"):
        d = core._sain(self.succes_data)
        cat = self.succes_catalogue()
        pts = core.points(d, cat, None if portee == "glob" else portee)
        nom = "Points globaux" if portee == "glob" else next(c[1] for c in CATS if c[0] == portee)
        items = []
        dispo = False
        for seuil, rec, att, r in core.paliers(d, cat, portee):
            txt = "+%d XP" % r["xp"] + ((" · titre « %s »" % r["titre"]) if r["titre"] else "")
            if rec:
                etat, tag, ic = None, "RÉCLAMÉ", "✅"
            elif att:
                etat, tag, ic, dispo = None, "À RÉCLAMER", "🎁"
            else:
                etat, tag, ic = "lock", "INCOMPLET", "🔒"
            items.append({"t": "%d points" % seuil, "d": txt, "i": ic, "col": AMBRE if att else "#5b5f86", "tag": tag, "etat": etat,
                          "msg": "Il te manque %d points." % (seuil - pts), "cb": (lambda s=seuil, p=portee: self._recompense_reclamer(p, s))})
        sections = [("Paliers de récompense", items)]
        if dispo:
            sections.insert(0, ("", [{"t": "Tout réclamer", "d": "Récupère toutes les récompenses disponibles.", "i": "🎁", "col": VERT, "tag": "GO",
                                      "cb": lambda: self._recompense_tout(portee)}]))
        return self.page_menu("Récompenses · %s" % nom, "Points actuels : [b]%d[/b]. Atteins des réalisations pour gagner des points et recevoir plus de récompenses !" % pts, sections)

    def _recompense_appliquer(self, rec):
        self.xp += rec["xp"]
        while self.xp >= self.niveau_profil * 50:
            self.xp -= self.niveau_profil * 50
            self.niveau_profil += 1

    def _recompense_reclamer(self, portee, seuil):
        ok, rec = core.reclamer(self.succes_data, self.succes_catalogue(), portee, seuil)
        if ok:
            self._recompense_appliquer(rec)
            self.sauvegarder_donnees_locales()
            self.succes_verifier()
        self.page_recompenses(portee)

    def _recompense_tout(self, portee):
        for seuil, rec, att, _ in core.paliers(self.succes_data, self.succes_catalogue(), portee):
            if att and not rec:
                ok, r = core.reclamer(self.succes_data, self.succes_catalogue(), portee, seuil)
                if ok:
                    self._recompense_appliquer(r)
        self.sauvegarder_donnees_locales()
        self.page_recompenses(portee)
