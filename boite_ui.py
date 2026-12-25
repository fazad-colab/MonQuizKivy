# -*- coding: utf-8 -*-
"""
boite_ui.py — écran « Avis » : 3 onglets comme dans Free Fire
    AVIS (annonces et réponses du développeur) · SYSTÈME (mises à jour, nouveautés à venir) · RAPPORT DU RETOUR D'INFORMATION
Tout passe par UNE seule route groupée (/api/boite/sync) appelée à l'ouverture de l'écran et au plus toutes les 10 minutes :
les retours écrits hors ligne attendent dans `boite["file"]` puis partent en un seul envoi. Tout est stocké dans la base du serveur (mathquiz.db).
"""
import time
import uuid

GROUPES = {"avis": ("📣 Avis", ("annonce", "reponse", "retour")), "systeme": ("🖥️ Système", ("maj", "a_venir", "systeme"))}
TYPES = {"🐞 Bug (ça plante, ça bloque)": "bug", "⚠️ Erreur dans une question ou une réponse": "erreur", "💡 Il manque quelque chose": "manque",
         "✅ Proposer une solution / correction": "solution", "✉️ Message libre": "message"}
ICONES = {"annonce": "📣", "reponse": "💬", "retour": "📨", "maj": "⬆️", "a_venir": "🔮", "systeme": "🖥️"}
CYAN, MAG, VERT, AMBRE, VIOLET, ROUGE, BLEU = "#00f0ff", "#ff2bd6", "#39ff88", "#ffb000", "#9d6bff", "#ff3b5c", "#3d8bff"
STATUTS = {"nouveau": ("En attente", AMBRE), "lu": ("Lu", CYAN), "valide": ("✅ Validé", VERT), "refuse": ("❌ Refusé", ROUGE), "traite": ("☑ Traité", VERT)}


class FonctionsBoite:

    def boite_init(self):
        self.boite = {"dernier_id": 0, "messages": [], "file": [], "lus": [], "envoyes": [], "depuis": 0.0, "derniere_sync": 0.0}
        self._photos_attente = []
        self._boite_horloge = None

    def _bandeau_boite(self):
        """« Hors ligne » : les messages déjà reçus restent lisibles ; la date de la dernière mise à jour est indiquée."""
        t = self.boite.get("derniere_maj_ok", 0.0)
        txt = self.bandeau_hors_ligne(t=t)
        return ("[color=ffb000]" + txt + "[/color]\n\n") if txt else ""

    def boite_non_lus(self):
        lus = set(self.boite.get("lus", []))
        return sum(1 for m in self.boite.get("messages", []) if m["id"] not in lus)

    # ------------------------------------------------------------------ réseau (UNE route)
    def boite_sync(self, force=False, apres=None):
        b = self.boite
        if not getattr(self, "jeton_compte", ""):
            return False                                                       # hors ligne / pas de compte : rien à envoyer
        if not force and time.time() - b.get("derniere_sync", 0) < 540:
            return False
        b["derniere_sync"] = time.time()
        envoyes = list(b["file"][:10])
        corps = {"dernier_id": b["dernier_id"], "depuis": b.get("depuis", 0.0), "envoyes": envoyes}

        def ok(res):
            ids = {m["id"] for m in b["messages"]}
            for m in res.get("messages", []):
                if m["id"] not in ids:
                    b["messages"].append(m)
            b["messages"].sort(key=lambda m: m["id"])
            del b["messages"][:-300]
            b["dernier_id"] = max(b["dernier_id"], int(res.get("dernier_id", 0)))
            try:
                self.rappels_curseurs(msg=b["dernier_id"])           # les messages déjà affichés dans l'app ne sont pas ré-annoncés par une notification
            except Exception:
                pass
            for cid, st in (res.get("mes_statuts") or {}).items():
                for e in b["envoyes"]:
                    if e["cid"] == cid:
                        e.update({k: v for k, v in st.items() if k in ("statut", "reponse")})
                self._boite_recompense(cid, st)
            sent = {e["cid"] for e in envoyes}
            for e in envoyes:
                b["envoyes"].append({"cid": e["cid"], "texte": e["texte"], "categorie": e["categorie"], "ts": e.get("ts", time.time()), "statut": "nouveau", "reponse": ""})
            b["file"] = [e for e in b["file"] if e["cid"] not in sent]
            del b["envoyes"][:-60]
            b["depuis"] = float(res.get("maintenant", time.time())) - 5
            b["derniere_maj_ok"] = time.time()
            self.sauvegarder_donnees_locales()
            if apres:
                apres(True)

        def ko(msg=""):
            if apres:
                apres(False)

        self.api("/api/boite/sync", corps, ok, ko, timeout=8)
        return True

    # ------------------------------------------------------------------ récompense d'une proposition validée (solution, bug, erreur, manque)
    def _boite_recompense(self, cid, st):
        """Le développeur a VALIDÉ ma proposition et accordé des RP : je les crédite une seule fois, puis je confirme au serveur.
        Tant que le serveur n'a pas reçu la confirmation il renvoie le montant à chaque synchronisation : le registre local évite le doublon."""
        try:
            rp = int(st.get("rp", 0) or 0)
        except (TypeError, ValueError):
            return
        if rp <= 0:
            return
        neuf = False
        try:
            neuf = self.recompense_equipe("boite:" + str(cid), rp)
        except Exception:
            return
        if neuf:
            try:
                self.locky_dire("🎁 Ta proposition a été validée : +%d RP !" % rp)
                self.locky_overlay.js("LK.acro()")
                self.son_recompense()
            except Exception:
                pass
        self.api("/api/boite/recompense", {"cid": str(cid)}, ok=lambda r: None, err=lambda m: None, timeout=8)

    # ------------------------------------------------------------------ pages
    def page_avis(self):
        self.boite_sync(force=False)
        n = {k: sum(1 for m in self.boite["messages"] if m["categorie"] in v[1] and m["id"] not in set(self.boite["lus"])) for k, v in GROUPES.items()}
        items = [
            {"t": "Avis", "d": "Annonces et réponses du développeur.", "i": "📣", "col": AMBRE, "tag": ("%d nouveau" % n["avis"]) if n["avis"] else "",
             "cb": lambda: self.page_boite_liste("avis")},
            {"t": "Système", "d": "Mises à jour disponibles et nouveautés à venir.", "i": "🖥️", "col": CYAN, "tag": ("%d nouveau" % n["systeme"]) if n["systeme"] else "",
             "cb": lambda: self.page_boite_liste("systeme")},
            {"t": "Rapport du retour d'information", "d": "Un bug, une erreur, une idée ? Écris au développeur (et joins une photo).", "i": "⚠️", "col": MAG,
             "tag": ("%d en attente" % len(self.boite["file"])) if self.boite["file"] else "", "cb": lambda: self.page_retour_info()},
        ]
        mes = self.boite.get("envoyes", [])
        sec = [("Boîte de réception", items)]
        if mes:
            sec.append(("Mes derniers retours", [self._carte_envoi(e) for e in reversed(mes[-6:])]))
        return self.page_menu("Avis", self._bandeau_boite() + "Mails : [b]%d[/b] · Synchronisation groupée (économise ta connexion et le serveur)." % len(self.boite["messages"]), sec,
                              btns=[{"k": "accueil", "i": "🏠"}], form=None)

    def _carte_envoi(self, e):
        lib, col = STATUTS.get(e.get("statut", "nouveau"), STATUTS["nouveau"])
        return {"t": (e["texte"][:48] + "…") if len(e["texte"]) > 48 else e["texte"], "d": (("Réponse : " + e["reponse"]) if e.get("reponse") else "Envoyé au développeur"),
                "i": "📨", "col": col, "tag": lib, "cb": lambda: None}

    def page_boite_liste(self, groupe):
        titre, cats = GROUPES[groupe]
        lus = set(self.boite["lus"])
        L = [m for m in reversed(self.boite["messages"]) if m["categorie"] in cats]
        items = []
        for m in L[:60]:
            nouveau = m["id"] not in lus
            date = time.strftime("%d/%m/%Y", time.localtime(m["ts"])) if m.get("ts") else ""
            items.append({"t": m.get("titre") or (m["corps"][:40] + "…"), "d": "%s · %s" % (date, m["corps"][:70].replace("\n", " ")), "i": ICONES.get(m["categorie"], "✉️"),
                          "col": AMBRE if nouveau else "#5b5f86", "tag": "NOUVEAU" if nouveau else "", "etat": "new" if nouveau else None,
                          "cb": (lambda mm=m, g=groupe: self.page_message(mm, g))})
        if not items:
            items = [{"t": "Aucun message pour l'instant", "d": "Reviens plus tard : les nouveautés arrivent ici.", "i": "📭", "col": "#5b5f86", "etat": "lock", "msg": "Boîte vide."}]
        sec = [(titre, items)]
        sec.insert(0, ("", [{"t": "Actualiser", "d": "Vérifier s'il y a de nouveaux messages.", "i": "🔄", "col": CYAN,
                             "cb": lambda: self.boite_sync(force=True, apres=lambda ok: self.page_boite_liste(groupe))}]))
        return self.page_menu(titre.split(" ", 1)[1], self._bandeau_boite() + "Appuie sur un message pour le lire.", sec)

    def page_message(self, m, groupe):
        if m["id"] not in self.boite["lus"]:
            self.boite["lus"].append(m["id"])
            self.sauvegarder_donnees_locales()
        date = time.strftime("%d/%m/%Y %H:%M", time.localtime(m["ts"])) if m.get("ts") else ""
        corps = m["corps"].replace("[", "(").replace("]", ")")
        items = []
        if m["categorie"] in ("reponse", "retour", "annonce"):
            items.append({"t": "Répondre au développeur", "d": "Envoyer un retour d'information.", "i": "✍️", "col": MAG, "cb": lambda: self.page_retour_info()})
        return self.page_menu(m.get("titre") or "Message", self._bandeau_boite() + "[b]%s[/b]  ·  %s\n\n%s" % (ICONES.get(m["categorie"], "") + " " + m["categorie"], date, corps),
                              [("Actions", items)] if items else [])

    def page_retour_info(self, msg=""):
        etat = {"msg": msg}

        def envoyer(d):
            texte = (d.get("texte") or "").strip()
            typ = TYPES.get(d.get("type") or "", "message")
            m = self._msg()
            if len(texte) < 5:
                return self._message(m, "Écris au moins quelques mots.")
            cid = uuid.uuid4().hex[:16]
            ctx = "classe=%s;chap=%s;v=%s" % (getattr(self, "classe_actuelle", ""), getattr(self, "chapitre_en_cours", ""), getattr(self, "version_appli", ""))
            self.boite["file"].append({"cid": cid, "categorie": typ, "texte": texte[:1500], "contexte": ctx, "ts": time.time(), "pieces": list(self._photos_attente)})
            self._photos_attente = []
            self.succes_incr("avis")
            self.sauvegarder_donnees_locales()
            self._message(m, "✅ Retour enregistré. Il part à la prochaine synchronisation (maintenant si tu es en ligne).", False)
            self.boite_sync(force=True)

        def photo(d):
            m = self._msg()
            try:
                from plyer import filechooser
                import base64
                import os

                def choisi(sel):
                    if not sel:
                        return
                    try:
                        raw = open(sel[0], "rb").read()
                        if len(raw) > 300 * 1024:
                            self._message(self._msg(), "Photo trop lourde (max 300 Ko) : réduis-la puis réessaie.")
                            return
                        ext = os.path.splitext(sel[0])[1].lower().strip(".")
                        mime = "image/png" if ext == "png" else "image/jpeg"
                        if len(self._photos_attente) < 3:
                            self._photos_attente.append({"mime": mime, "b64": base64.b64encode(raw).decode()})
                        self._message(self._msg(), "📎 %d photo(s) jointe(s)." % len(self._photos_attente), False)
                    except Exception:
                        self._message(self._msg(), "Impossible de lire cette photo.")
                filechooser.open_file(on_selection=choisi, filters=[["Images", "*.png", "*.jpg", "*.jpeg"]])
            except Exception:
                self._message(m, "Joindre une photo n'est pas disponible sur cet appareil.")

        form = {"champs": [{"id": "type", "l": "Type de retour", "t": "select", "opts": list(TYPES.keys())},
                           {"id": "texte", "l": "Ton message", "t": "area", "ph": "Décris le problème ou ton idée (chapitre, question, ce que tu attendais…)", "max": 1500}],
                "boutons": [{"k": "go", "l": "📨 Envoyer"}, {"k": "photo", "l": "📎 Joindre une photo"}]}
        return self.page_menu("Retour d'information", "Dis-nous ce qui ne va pas ou ce qui manque. Les messages hors ligne partent dès que tu as du réseau.",
                              form=form, form_cb={"go": envoyer, "photo": photo}, dock=True)
