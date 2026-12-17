# -*- coding: utf-8 -*-
"""
duel_ui.py — invitations de duel dans l'application (mixin pour FixedDynamicQuizApp)

Le joueur peut être défié depuis le site Omnimath.dev ou depuis l'application. Toutes les 20 secondes (connecté + en ligne),
l'application consulte /api/duel/boite :
  * invitation reçue        -> fenêtre « X te défie ! » avec Accepter / Refuser
  * défi accepté (code 6 chiffres) -> fenêtre « Rejoindre la salle » : le défieur entre comme HÔTE (il lance la partie),
    l'autre comme JOUEUR. La partie se joue dans l'application (jamais sur le site).
"""
from kivy.clock import Clock

from pages_ui import CYAN, ROUGE, VERT


class FonctionsDuels:

    def duel_init(self):
        self._duel_vus = set()
        self._duel_popup = None
        Clock.schedule_interval(self._duel_poll, 20)
        Clock.schedule_once(self._duel_poll, 6)

    def _duel_poll(self, dt):
        if not getattr(self, "jeton_compte", "") or not getattr(self, "en_ligne", False):
            return
        if getattr(self, "salon", None) or self._duel_popup is not None:       # déjà dans une salle ou une fenêtre est ouverte
            return
        self.api("/api/duel/boite", ok=self._duel_boite, err=lambda m: None, timeout=8)

    def _duel_boite(self, res):
        if getattr(self, "salon", None) or self._duel_popup is not None:
            return
        for i in res.get("invitations", []):
            cle = (i["id"], i["statut"], i["sens"])
            if cle in self._duel_vus:
                continue
            if i["statut"] == "attente" and i["sens"] == "recue":
                self._duel_vus.add(cle)
                return self._duel_fenetre_invitation(i)
            if i["statut"] == "accepte" and i.get("code_pin") and i["expire_dans"] > 0:
                self._duel_vus.add(cle)
                return self._duel_fenetre_rejoindre(i)

    def _duel_fenetre_invitation(self, i):
        self._duel_popup = True                       # une fenêtre est affichée : on ne propose pas un 2e défi en même temps

        def fin():
            self._duel_popup = None
            self.page_retour_ou_fermer()

        def accepter():
            self._duel_popup = None
            self.api("/api/duel/repondre", {"id": i["id"], "accepter": True}, timeout=10,
                     ok=lambda r: self._salon_demarrer(r["code_pin"], "joueur", "duel", r.get("config", {}), r.get("hote", i["joueur_nom"])),
                     err=lambda m: self.toast("Impossible d'accepter : " + str(m), 4))
            self.page_garder()

        def refuser():
            self.api("/api/duel/repondre", {"id": i["id"], "accepter": False}, ok=lambda r: self.toast("Invitation refusée."), err=lambda m: None)
            fin()
        self.page_dialogue("Défi reçu", "⚔️ %s te défie !\n%s questions · niveau %s\nL'invitation expire dans %d min." %
                           (i["joueur_nom"], i["nb_questions"], i["classe"], max(1, i["expire_dans"] // 60)),
                           [("Accepter le défi", accepter, VERT, "⚔️"), ("Refuser", refuser, ROUGE, "✖"), ("Plus tard", fin, CYAN, "⏳")])

    def _duel_fenetre_rejoindre(self, i):
        self._duel_popup = True
        hote = i["sens"] == "envoyee"

        def rejoindre():
            self._duel_popup = None
            cfg = {"hote_joue": True, "calculatrice": False, "classe": i["classe"], "nb_questions": i["nb_questions"]}
            self._salon_demarrer(i["code_pin"], "hote" if hote else "joueur", "duel", cfg, self.nom_utilisateur if hote else i["joueur_nom"])
            self.page_garder()

        def plus_tard():
            self._duel_popup = None
            self.page_retour_ou_fermer()
        titre = ("✅ %s a accepté ton défi !" % i["joueur_nom"]) if hote else ("Défi accepté contre %s." % i["joueur_nom"])
        self.page_dialogue("Rejoindre la salle", "%s\nSalle : %s\n%s" % (titre, i["code_pin"], "Tu lances la partie dès que vous êtes prêts." if hote else "Le défieur lance la partie."),
                           [("Rejoindre la salle", rejoindre, VERT, "▶"), ("Plus tard", plus_tard, CYAN, "⏳")])
