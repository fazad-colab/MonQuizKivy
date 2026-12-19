# -*- coding: utf-8 -*-
"""
suivi_fusion.py — fusion de deux états « atelier.json » (défis + suivi). Fichier PARTAGÉ : identique dans l'application et
sur le serveur (même principe que moteur_quiz.py), pour que les deux appareils d'un élève et le serveur convergent toujours
vers le même résultat, dans n'importe quel ordre de synchronisation.

Règle d'or : la progression ne recule JAMAIS.
  * compteurs (flashs, étapes, défis terminés…)  -> le plus grand des deux
  * jours d'activité (série)                      -> le plus grand de chaque compteur du jour
  * trophées                                      -> union (on garde la date la plus ancienne)
  * défis                                         -> union par identifiant ; pour un même défi, le plus avancé gagne
  * carnets de l'atelier                          -> union par identifiant ; le plus récemment modifié gagne
  * préférences (niveau affiché, classe, carnet ouvert) -> celles de l'état « a » (l'appareil qui synchronise)
La fonction est idempotente (fusionner(x, x) == x) et ne dépend pas de l'ordre pour les données de progression.
Le même algorithme existe en JavaScript dans atelier_page.py (ATL.synchro) ; test_suivi.py vérifie qu'ils donnent le même résultat.
"""
import copy
import gzip
import base64
import json
import zlib

COMPTEURS = ("nflash", "netapes", "nindices", "nexpl", "nfin", "nparfait", "nsansind", "nlog5", "nlog6",
             "npart", "nlignes", "persev", "marathon", "carnet", "mur")
MAX_FLASH = 80                          # même plafond que la page
MAX_OCTETS = 2 * 1024 * 1024            # taille maximale d'un état décompressé
RANG_SOUM = {"": 0, "brouillon": 1, "attente": 2, "soumis": 3, "refuse": 4, "verifie": 5, "retenu": 6}


def _num(x):
    try:
        v = float(x)
        return v if v == v and abs(v) != float("inf") else 0
    except (TypeError, ValueError):
        return 0


def _entier(x):
    return int(_num(x))


def _dict(x):
    return x if isinstance(x, dict) else {}


def _liste(x):
    return x if isinstance(x, list) else []


def _nb_ok(d):
    return sum(1 for e in _liste(_dict(d).get("etapes")) if isinstance(e, dict) and e.get("ok"))


def _score_defi(d):
    """Plus c'est grand, plus le défi est avancé (terminé > étapes validées > dernière modification)."""
    sans_soum = {k: v for k, v in d.items() if k != "soum"}       # la fusion du « partage » est traitée à part : elle ne doit pas influencer le gagnant
    return (1 if d.get("statut") == "termine" else 0, _nb_ok(d), _num(d.get("maj")), canon(sans_soum))


def _fusion_defi(a, b):
    gagnant, autre = (a, b) if _score_defi(a) >= _score_defi(b) else (b, a)
    r = copy.deepcopy(gagnant)
    # le partage d'une solution : si le gagnant n'a rien, on garde ce que l'autre appareil a déjà envoyé
    if not r.get("soum") and autre.get("soum"):
        r["soum"] = copy.deepcopy(autre["soum"])
    elif r.get("soum") and autre.get("soum"):
        sa, sb = r["soum"], autre["soum"]
        if RANG_SOUM.get(sb.get("statut", ""), 0) > RANG_SOUM.get(sa.get("statut", ""), 0) and sb.get("sid"):
            r["soum"] = copy.deepcopy(sb)          # le serveur a déjà reçu la solution : on ne revient pas en arrière
    # les étapes déjà validées le restent (si deux appareils avancent chacun de leur côté)
    ea, eb = _liste(r.get("etapes")), _liste(autre.get("etapes"))
    if len(ea) == len(eb):
        for i, e in enumerate(ea):
            if isinstance(e, dict) and not e.get("ok") and isinstance(eb[i], dict) and eb[i].get("ok"):
                ea[i] = copy.deepcopy(eb[i])
        if ea and all(isinstance(e, dict) and e.get("ok") for e in ea):
            r["statut"] = "termine"
    return r


def _cle_defi(d):
    return (str(d.get("debut", "")), str(d.get("id", "")))


def fusionner(a, b):
    """Fusionne deux états. `a` est prioritaire pour les préférences ; aucune des deux entrées n'est modifiée."""
    a, b = copy.deepcopy(_dict(a)), copy.deepcopy(_dict(b))
    out = {"v": 2}
    sa, sb = _dict(a.get("suivi")), _dict(b.get("suivi"))
    s = {}
    for k in set(sa) | set(sb):                                   # clés inconnues (versions futures) : conservées
        if k not in COMPTEURS and k not in ("hist", "badges", "chap", "niv", "hh"):
            x, y = sa.get(k), sb.get(k)
            num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
            s[k] = max(x, y) if (k in sa and k in sb and num(x) and num(y)) else (x if k in sa else y)
    for k in COMPTEURS:
        s[k] = max(_entier(sa.get(k)), _entier(sb.get(k)))
    hist = {}
    for src in (_dict(sa.get("hist")), _dict(sb.get("hist"))):
        for j, h in src.items():
            h = _dict(h)
            cur = hist.setdefault(j, {"f": 0, "e": 0, "l": 0})
            for k in ("f", "e", "l"):
                cur[k] = max(cur[k], _entier(h.get(k)))
    s["hist"] = hist
    badges = {}
    for src in (_dict(sa.get("badges")), _dict(sb.get("badges"))):
        for k, dt in src.items():
            badges[k] = min(str(dt), badges[k]) if k in badges else str(dt)
    s["badges"] = badges
    for nom in ("chap", "hh"):                                    # chap : bonnes réponses par chapitre ; hh : activité par heure du jour
        cumul = {}
        for src in (_dict(sa.get(nom)), _dict(sb.get(nom))):
            for k, n in src.items():
                cumul[k] = max(cumul.get(k, 0), _entier(n))
        s[nom] = cumul
    s["niv"] = {k: 1 for src in (_dict(sa.get("niv")), _dict(sb.get("niv"))) for k in src}
    out["suivi"] = s
    # défis : union par identifiant
    par_id = {}
    for d in _liste(a.get("defis")) + _liste(b.get("defis")):
        if not isinstance(d, dict) or not d.get("id"):
            continue
        i = str(d["id"])
        par_id[i] = _fusion_defi(par_id[i], d) if i in par_id else d
    defis = sorted(par_id.values(), key=_cle_defi)
    flashs = [d for d in defis if d.get("type") == "flash"]
    if len(flashs) > MAX_FLASH:
        vieux = {id(d) for d in flashs[:len(flashs) - MAX_FLASH]}
        defis = [d for d in defis if id(d) not in vieux]
    out["defis"] = defis
    # carnets de l'atelier libre
    car = {}
    for c in _liste(a.get("carnets")) + _liste(b.get("carnets")):
        if not isinstance(c, dict) or not c.get("id"):
            continue
        i = str(c["id"])
        if i not in car or (_num(c.get("maj")), canon(c)) > (_num(car[i].get("maj")), canon(car[i])):
            car[i] = c                                                # le plus récent gagne ; à égalité, départage stable
    out["carnets"] = sorted(car.values(), key=lambda c: (-_num(c.get("maj")), str(c.get("id"))))
    # préférences (celles de a ; à défaut celles de b)
    ids = {str(c.get("id")) for c in out["carnets"]}
    cur = a.get("cur") if a.get("cur") in ids else (b.get("cur") if b.get("cur") in ids else None)
    out["cur"] = cur
    out["niveau"] = a.get("niveau") or b.get("niveau") or "college"
    out["classeMem"] = a["classeMem"] if "classeMem" in a else b.get("classeMem", "")
    out["sid"] = a.get("sid") or b.get("sid") or ""
    cpt = {}
    for src in (_dict(a.get("cpt")), _dict(b.get("cpt"))):
        for k, n in src.items():
            cpt[k] = max(cpt.get(k, 0), _entier(n))
    out["cpt"] = cpt
    xa, xb = _dict(a.get("xpj")), _dict(b.get("xpj"))
    out["xpj"] = xa if (str(xa.get("d", "")), _entier(xa.get("n"))) >= (str(xb.get("d", "")), _entier(xb.get("n"))) else xb
    return out


# ---------------------------------------------------------------------------------------------- compression
def compresser(etat):
    brut = json.dumps(etat, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return base64.b64encode(gzip.compress(brut, 6)).decode("ascii")


def decompresser(texte, maxi=MAX_OCTETS):
    """Texte base64 (gzip) -> dict. Protégé contre les « bombes » de compression. Lève ValueError si invalide."""
    try:
        brut = base64.b64decode(texte, validate=True)
        d = zlib.decompressobj(31)                          # 31 = gzip
        data = d.decompress(brut, maxi + 1)
        if len(data) > maxi or d.unconsumed_tail:
            raise ValueError("état trop volumineux")
        etat = json.loads(data.decode("utf-8"))
    except ValueError:
        raise
    except Exception:
        raise ValueError("état illisible")
    if not isinstance(etat, dict):
        raise ValueError("état invalide")
    return etat


def assainir(x, profondeur=0):
    """Copie bornée d'une donnée JSON reçue d'un client : profondeur, tailles et nombres limités (le serveur ne fait jamais confiance au client)."""
    if profondeur > 9:
        return None
    if isinstance(x, dict):
        return {str(k)[:60]: assainir(v, profondeur + 1) for k, v in list(x.items())[:150]}
    if isinstance(x, list):
        return [assainir(v, profondeur + 1) for v in x[:600]]
    if isinstance(x, str):
        return x[:8000]
    if isinstance(x, bool) or x is None:
        return x
    if isinstance(x, (int, float)):
        return x if x == x and abs(x) < 1e15 else 0
    return None


def forme_valide(etat):
    """Vérifie la forme minimale d'un atelier.json (v2). Renvoie un message d'erreur ou ''."""
    if not isinstance(etat, dict):
        return "état invalide"
    if not isinstance(etat.get("defis", []), list) or not isinstance(etat.get("carnets", []), list) or not isinstance(etat.get("suivi", {}), dict):
        return "état invalide"
    if len(etat.get("defis", [])) > 400:
        return "trop de défis"
    for d in etat.get("defis", []):
        if not isinstance(d, dict) or len(_liste(d.get("etapes"))) > 60:
            return "défi invalide"
    return ""


def resume(etat):
    """Chiffres clés pour l'administration (colonnes de la table)."""
    s = _dict(_dict(etat).get("suivi"))
    hist = _dict(s.get("hist"))
    actifs = sorted(j for j, h in hist.items() if _entier(_dict(h).get("f")) > 0 or _entier(_dict(h).get("e")) > 0 or _entier(_dict(h).get("l")) >= 3)
    return {"nflash": _entier(s.get("nflash")), "netapes": _entier(s.get("netapes")), "nfin": _entier(s.get("nfin")),
            "nbadges": len(_dict(s.get("badges"))), "dernier_jour": actifs[-1] if actifs else ""}


def canon(etat):
    return json.dumps(etat, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
