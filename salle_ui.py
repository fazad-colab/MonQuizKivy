# -*- coding: utf-8 -*-
"""
salle_ui.py — « Salle des Rangs & Statistiques » (rang, évolution, classement, TROPHÉES, RÉALISATIONS, récompenses, statistiques détaillées)
et « Profil du joueur » : une carte de joueur complète, classée comme dans un jeu compétitif.

Plus de « Trophées » ni « Réalisations » ailleurs : le dock du bas devient Accueil · Rangs · Profil · Avis · Quitter.
"""
import succes_core as core

OR, ARG, CYAN, VERT, MAG, VIOLET, ROUGE = "#ffb000", "#cdd6e6", "#00f0ff", "#39ff88", "#ff2bd6", "#9d6bff", "#ff3b5c"
ROMAINS = ["", "I", "II", "III", "IV", "V"]
NIV_COUL = ["#cd7f32", "#cdd6e6", "#ffc93c", "#6fe6ff", "#5aa2ff"]       # Bronze, Argent, Or, Platine, Diamant


def pc(a, b):
    return int(round(100 * a / b)) if b else 0


class FonctionsSalle:

    # ------------------------------------------------------------------ données communes
    def _joueur_resume(self):
        _, rp_in, seuil, idx = self.determiner_rang_et_details()
        liste = self._rangs_liste()
        r = liste[idx]
        d = core._sain(self.succes_data)
        self.succes_verifier()
        cat = self.succes_catalogue()
        nb, tot = self._succes_nb()
        tro = sum(1 for t in core.TROPHEES if t["id"] in d["dates"])
        rep = sum(s[1] for s in self.stats_chapitres.values())
        bon = sum(s[0] for s in self.stats_chapitres.values())
        return dict(d=d, cat=cat, rang=r, idx=idx, nrangs=len(liste), rp_in=rp_in, seuil=seuil, nb=nb, tot=tot, tro=tro, pts=core.points(d, cat), rep=rep, bon=bon,
                    titres=list(d.get("titres") or []), suiv=(liste[idx + 1]["n"] if idx + 1 < len(liste) else None))

    def _nb_a_reclamer(self, d, cat):
        return sum(1 for s, rec, att, _ in core.paliers(d, cat, "glob") if att and not rec)

    # ------------------------------------------------------------------ SALLE DES RANGS & STATISTIQUES
    def page_salle_rangs(self):
        j = self._joueur_resume()
        d, cat = j["d"], j["cat"]
        a_rec = self._nb_a_reclamer(d, cat)
        taux = pc(j["bon"], j["rep"])
        sections = [
            ("Progression", [
                {"t": "Mon rang & évolution", "d": "Grade %s, rangs à débloquer, courbe de progression, classement et rival." % j["rang"]["n"], "i": "🏆", "col": OR,
                 "bar": pc(j["rp_in"], j["seuil"]), "tag": "%d/%d" % (j["idx"] + 1, j["nrangs"]), "cb": lambda: self.afficher_sous_menu_evolution(None)},
            ]),
            ("Collection", [
                {"t": "Trophées", "d": "20 familles × 5 niveaux, de Bronze à Diamant.", "i": "🥇", "col": VERT, "bar": pc(j["tro"], 100), "tag": "%d/100" % j["tro"],
                 "cb": lambda: self.page_trophees()},
                {"t": "Réalisations", "d": "%d points d'activité · récompenses à réclamer à chaque palier." % j["pts"], "i": "🎖️", "col": MAG, "bar": pc(j["nb"], j["tot"]),
                 "tag": ("🎁 %d" % a_rec) if a_rec else "%d/%d" % (j["nb"], j["tot"]), "cb": lambda: self.page_realisations()},
            ]),
            ("Statistiques", [
                {"t": "Mes statistiques", "d": "Réussite par matière, séries, examens, assiduité, points forts et à travailler.", "i": "📊", "col": CYAN, "bar": taux,
                 "tag": "%d %%" % taux, "cb": lambda: self.page_stats_perso()},
                {"t": "Joueurs & classement en ligne", "d": "Recherche de joueurs, joueurs en ligne, classement général.", "i": "🌍", "col": "#4d7cff", "tag": "EN LIGNE",
                 "cb": lambda: self.afficher_module_joueurs()},
            ]),
        ]
        return self.page_menu("Salle des Rangs & Statistiques", "Ton grade, ta collection et tes chiffres, au même endroit.", sections, hero=self._hero_joueur(), dock=True,
                              infos=[("Niveau de profil", str(self.niveau_profil)), ("Points de rang", str(int(self.points_de_rang))), ("XP", str(self.xp)),
                                     ("Trophées", "%d / 100" % j["tro"]), ("Réalisations", "%d / %d" % (j["nb"], j["tot"]))], infos_haut=True)

    # ------------------------------------------------------------------ statistiques détaillées
    def page_stats_perso(self):
        j = self._joueur_resume()
        d = j["d"]
        c = d["c"]
        chap = sorted(((k, v) for k, v in self.stats_chapitres.items() if v[1] >= 5), key=lambda kv: kv[1][0] / float(kv[1][1]), reverse=True)
        fort = [("%s" % k.split("|")[-1], pc(v[0], v[1]), v[1]) for k, v in chap[:3]]
        faible = [("%s" % k.split("|")[-1], pc(v[0], v[1]), v[1]) for k, v in chap[::-1][:3] if pc(v[0], v[1]) < 80]
        taux = pc(j["bon"], j["rep"])
        v = lambda k: int(core.valeur(d, k, self.succes_ctx()))
        blocs = []
        if fort:
            blocs.append({"t": "💪 Points forts", "h": "\n".join("• %s — %d %% de réussite (%d questions)" % x for x in fort)})
        if faible:
            blocs.append({"t": "🎯 À travailler", "h": "\n".join("• %s — %d %% de réussite (%d questions)" % x for x in faible) + "\nAstuce : relance un entraînement sur ces chapitres."})
        sections = [("Précision", [
            {"t": "Taux de réussite global", "d": "%d bonnes réponses sur %d" % (j["bon"], j["rep"]), "i": "🎯", "col": VERT, "bar": taux, "tag": "%d %%" % taux, "cb": lambda: None},
            {"t": "Réponses éclair", "d": "Bonnes réponses en moins de 7 secondes", "i": "⚡", "col": OR, "tag": str(v("rapides")), "cb": lambda: None},
            {"t": "Meilleure série de bonnes réponses", "d": "Combo record", "i": "🔥", "col": ROUGE, "tag": str(v("combo_max")), "cb": lambda: None}]),
            ("Régularité", [
                {"t": "Jours de jeu", "d": "Jours différents joués · connexions", "i": "📅", "col": CYAN, "tag": "%d · %d" % (v("jours"), self.jours_connectes), "cb": lambda: None},
                {"t": "Plus longue série de jours", "d": "Jours de suite", "i": "🗓️", "col": VIOLET, "tag": str(v("serie_max")), "cb": lambda: None},
                {"t": "Sessions d'entraînement", "d": "Séances lancées", "i": "🏋️", "col": CYAN, "tag": str(v("sessions")), "cb": lambda: None}]),
            ("Compétition", [
                {"t": "Examens blancs", "d": "Terminés · 16/20 et plus · parfaits (20/20)", "i": "📝", "col": MAG, "tag": "%d · %d · %d" % (v("examens"), v("examens_16"), v("parfaits")), "cb": lambda: None},
                {"t": "Parties multijoueur gagnées", "d": "Victoires contre d'autres joueurs", "i": "⚔️", "col": ROUGE, "tag": str(v("multi_vict")), "cb": lambda: None},
                {"t": "Défis & activités terminés", "d": "Challenges relevés", "i": "🎯", "col": OR, "tag": str(v("defis")), "cb": lambda: None}]),
            ("Exploration", [
                {"t": "Chapitres essayés", "d": "Chapitres différents abordés", "i": "🧭", "col": VERT, "tag": str(v("chapitres_vus")), "cb": lambda: None},
                {"t": "Cours lus", "d": "Fiches ouvertes dans Mes cours", "i": "📖", "col": CYAN, "tag": str(v("cours_lus")), "cb": lambda: None}])]
        return self.page_menu("Mes statistiques", "Tes chiffres, classés comme dans un tableau de bord de jeu.", sections, blocs=blocs or None, dock=True,
                              retour=lambda: self.page_salle_rangs())

    # ------------------------------------------------------------------ PROFIL DU JOUEUR
    def page_profil(self):
        """Carte de joueur : identité, rang, progression, trophées par niveau, titres, statistiques clés, récompenses — tout ce que le joueur a gagné."""
        j = self._joueur_resume()
        d, cat = j["d"], j["cat"]
        taux = pc(j["bon"], j["rep"])
        par_niv = [sum(1 for t in core.TROPHEES if t["id"] in d["dates"] and t["niveau"] == niv) for niv in ("Bronze", "Argent", "Or", "Platine", "Diamant")]
        recents = sorted((r for r in cat if r["id"] in d["dates"]), key=lambda r: d["dates"][r["id"]], reverse=True)[:4]
        a_rec = self._nb_a_reclamer(d, cat)
        titres = j["titres"] or []
        rang_ti = j["rang"].get("ti", "")
        ident = [("Joueur", self.nom_utilisateur or "—"), ("Identifiant", self.identifiant_joueur or "—"), ("Classe", self.niveau_utilisateur or "—"),
                 ("Compte", "relié au serveur" if self.jeton_compte else "hors ligne")]
        sections = [
            ("Grade & progression", [
                {"t": "%s %s" % (j["rang"]["n"], ""), "d": ("Titre : %s · " % rang_ti if rang_ti else "") + (("prochain : %s dans %d RP" % (j["suiv"], max(0, j["seuil"] - j["rp_in"]))) if j["suiv"] else "grade maximal"),
                 "i": "🏆", "col": j["rang"]["col"], "bar": pc(j["rp_in"], j["seuil"]), "tag": "%d/%d" % (j["idx"] + 1, j["nrangs"]), "cb": lambda: self.afficher_sous_menu_evolution(None)},
                {"t": "Niveau de profil %d" % self.niveau_profil, "d": "%d XP · %d points de rang" % (self.xp, int(self.points_de_rang)), "i": "⛰️", "col": VIOLET,
                 "bar": pc(self.xp % max(1, self.niveau_profil * 50), max(1, self.niveau_profil * 50)), "cb": lambda: None},
            ]),
            ("Titres obtenus", ([{"t": t, "d": "Titre gagné grâce aux récompenses", "i": "👑", "col": OR, "cb": lambda: None} for t in titres]
                                if titres else [{"t": "Aucun titre pour l'instant", "d": "Réclame des récompenses de réalisations pour en gagner.", "i": "🔒", "col": "#5b5f86", "cb": lambda: self.page_realisations()}])),
            ("Collection de trophées", [
                {"t": "Trophées %s" % niv, "d": "%d obtenus sur 20" % n, "i": em, "col": col, "bar": pc(n, 20), "tag": "%d/20" % n, "cb": lambda: self.page_trophees()}
                for (niv, em), n, col in zip((("Bronze", "🥉"), ("Argent", "🥈"), ("Or", "🥇"), ("Platine", "💠"), ("Diamant", "💎")), par_niv, NIV_COUL)]),
            ("Réalisations & récompenses", [
                {"t": "Réalisations", "d": "%d points d'activité" % j["pts"], "i": "🎖️", "col": MAG, "bar": pc(j["nb"], j["tot"]), "tag": "%d/%d" % (j["nb"], j["tot"]), "cb": lambda: self.page_realisations()},
                {"t": "Récompenses à réclamer", "d": "Cadeaux de palier disponibles", "i": "🎁", "col": VERT if a_rec else "#5b5f86", "tag": str(a_rec), "cb": lambda: self.page_recompenses("glob")}]
             + [{"t": r["titre"], "d": "%s · %s" % (r["desc"], d["dates"][r["id"]]), "i": "✅", "col": VERT, "tag": "+%d" % r["points"], "cb": lambda: None} for r in recents]),
            ("Statistiques clés", [
                {"t": "Taux de réussite", "d": "%d bonnes réponses sur %d" % (j["bon"], j["rep"]), "i": "🎯", "col": VERT, "bar": taux, "tag": "%d %%" % taux, "cb": lambda: self.page_stats_perso()},
                {"t": "Assiduité", "d": "%d jours connectés" % self.jours_connectes, "i": "📅", "col": CYAN, "cb": lambda: self.page_stats_perso()}]),
            ("Mon compte", [
                {"t": "Informations personnelles & données", "d": "Nom, île, e-mail, mot de passe, mes données, suppression.", "i": "🪪", "col": ARG, "cb": lambda: self.afficher_mon_compte()}]),
        ]
        return self.page_menu("Profil du joueur", "Ta carte de joueur : tout ce que tu as gagné.", sections, hero=self._hero_joueur(), infos=ident, infos_haut=True, dock=True)
