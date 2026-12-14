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
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout

from en_ligne import PANEL2, ROUGE, VERT, bouton, etiquette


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

    def _duel_ouvrir(self, titre, contenu, taille=(0.92, 0.5)):
        p = self._popup(titre, contenu, taille, fermable=False)
        self._duel_popup = p
        p.bind(on_dismiss=lambda *a: setattr(self, "_duel_popup", None))
        return p

    def _duel_fenetre_invitation(self, i):
        c = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        c.add_widget(etiquette(f"⚔️ {i['joueur_nom']} te défie !\n{i['nb_questions']} questions · niveau {i['classe']}"
                               f"\nL'invitation expire dans {max(1, i['expire_dans'] // 60)} min.", taille="16sp"))
        p = self._duel_ouvrir("Défi reçu", c)

        def accepter():
            p.dismiss()
            self.api("/api/duel/repondre", {"id": i["id"], "accepter": True}, timeout=10,
                     ok=lambda r: self._salon_demarrer(r["code_pin"], "joueur", "duel", r.get("config", {}), r.get("hote", i["joueur_nom"])),
                     err=lambda m: self.toast("Impossible d'accepter : " + str(m), 4))

        def refuser():
            p.dismiss()
            self.api("/api/duel/repondre", {"id": i["id"], "accepter": False}, ok=lambda r: self.toast("Invitation refusée."), err=lambda m: None)
        c.add_widget(bouton("Accepter le défi", VERT, accepter, h=52, neon=VERT))
        c.add_widget(bouton("Refuser", ROUGE, refuser, h=44, neon=ROUGE))
        c.add_widget(bouton("Plus tard", PANEL2, p.dismiss, h=40, font="14sp"))
        p.open()

    def _duel_fenetre_rejoindre(self, i):
        c = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        hote = i["sens"] == "envoyee"
        c.add_widget(etiquette(("✅ %s a accepté ton défi !" % i["joueur_nom"]) if hote else ("Défi accepté contre %s." % i["joueur_nom"]), taille="16sp"))
        c.add_widget(etiquette("Salle : %s\n%s" % (i["code_pin"], "Tu lances la partie dès que vous êtes prêts." if hote else "Le défieur lance la partie."), taille="14sp"))
        p = self._duel_ouvrir("Rejoindre la salle", c, (0.92, 0.45))

        def rejoindre():
            p.dismiss()
            cfg = {"hote_joue": True, "calculatrice": False, "classe": i["classe"], "nb_questions": i["nb_questions"]}
            self._salon_demarrer(i["code_pin"], "hote" if hote else "joueur", "duel", cfg, self.nom_utilisateur if hote else i["joueur_nom"])
        c.add_widget(bouton("Rejoindre la salle", VERT, rejoindre, h=52, neon=VERT))
        c.add_widget(bouton("Plus tard", PANEL2, p.dismiss, h=40, font="14sp"))
        p.open()
