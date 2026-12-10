"""Collecte quotidienne : relevés CSV déposés + API officielle eBay, puis notation et rapport des nouveautés.

Sources autorisées seulement : l'API eBay et les fichiers CSV déposés dans data/releves/.
Aucune lecture automatique de leboncoin, Car & Classic ou d'un autre site qui l'interdit.
"""
import glob
import os
from datetime import datetime, timedelta

from . import ebay, score
from .db import lignes, maintenant
from .importers import importer_csv

VERDICTS = {"a-creuser": "À creuser", "neutre": "Neutre", "trop-cher": "Trop cher", "prudence": "Prudence",
            "ecarter": "Écarter", "a-estimer": "À estimer"}
ORDRE = ["a-creuser", "neutre", "a-estimer", "prudence", "trop-cher", "ecarter"]


def importer_releves(con, fiches, conf, log=print):
    """Importe une fois chaque CSV de data/releves/ (suivi par nom de fichier)."""
    faits = {r[0] for r in con.execute("SELECT nom FROM releves_importes")}
    bilan = []
    for chemin in sorted(glob.glob(os.path.join(conf["releves"], "*.csv"))):
        nom = os.path.basename(chemin)
        if nom in faits:
            continue
        n, ignores = importer_csv(con, chemin, fiches, conf)
        con.execute("INSERT INTO releves_importes VALUES (?,?,?)", (nom, maintenant(), n))
        con.commit()
        bilan.append({"nom": nom, "importees": n, "ignorees": len(ignores)})
        log(f"  relevé {nom} : {n} importées, {len(ignores)} ignorées")
    return bilan


def desactiver_disparues(con, conf, maintenant_dt=None):
    """Annonces eBay non revues depuis N jours : inactives (ou supprimées si ebay.purger_disparues).

    La licence de l'API eBay (§ 8.1(b)(1), lue le 10/12/2026) demande d'effacer un contenu qui n'est plus public.
    """
    limite = ((maintenant_dt or datetime.now()) - timedelta(days=conf["ebay"]["jours_avant_inactive"])).isoformat(timespec="seconds")
    ids = [r[0] for r in con.execute("SELECT id FROM annonces WHERE source='ebay' AND actif=1 AND derniere_vue < ?", (limite,))]
    for aid in ids:
        if conf["ebay"].get("purger_disparues"):
            for table, col in (("historique_prix", "annonce_id"), ("verifications", "annonce_id"), ("annonces", "id")):
                con.execute(f"DELETE FROM {table} WHERE {col}=?", (aid,))
        else:
            con.execute("UPDATE annonces SET actif=0 WHERE id=?", (aid,))
    con.commit()
    return len(ids)


def baisses_depuis(con, dernier_releve_prix):
    """Annonces dont le prix a baissé depuis le relevé de prix n° `dernier_releve_prix` : [(annonce, ancien_prix)]."""
    out = []
    for a in lignes(con, "id IN (SELECT annonce_id FROM historique_prix WHERE rowid > ?)", (dernier_releve_prix,)):
        avant = con.execute("SELECT prix FROM historique_prix WHERE annonce_id=? AND rowid <= ? ORDER BY rowid DESC LIMIT 1",
                            (a["id"], dernier_releve_prix)).fetchone()
        if avant and avant[0] and a["prix"] and a["prix"] < avant[0]:
            out.append((a, avant[0]))
    return out


def lancer(con, fiches, conf, log=print, collecteur=None):
    """Une passe complète. Renvoie un bilan (dict) ; bilan['nouvelles'] et bilan['baisses'] sont déjà notées."""
    debut = maintenant()
    # repères par numéro de ligne plutôt que par heure : deux passes dans la même seconde restent distinctes
    dernier_id = con.execute("SELECT COALESCE(MAX(id), 0) FROM annonces").fetchone()[0]
    dernier_prix = con.execute("SELECT COALESCE(MAX(rowid), 0) FROM historique_prix").fetchone()[0]
    bilan = {"debut": debut, "releves": importer_releves(con, fiches, conf, log), "ebay": None, "ebay_etat": "",
             "desactivees": 0}
    if conf["ebay"].get("client_id") and conf["ebay"].get("client_secret"):
        try:
            bilan["ebay"] = (collecteur or ebay.collecter)(con, fiches, conf, None, log)
            err = bilan["ebay"].get("erreurs", 0)
            bilan["ebay_etat"] = "ok" if not err else f"{err} recherche(s) en échec"
            if not err:  # une recherche en échec ne doit pas faire passer des annonces pour disparues
                bilan["desactivees"] = desactiver_disparues(con, conf)
        except ebay.ErreurEbay as e:
            bilan["ebay_etat"] = f"erreur : {e}"
    else:
        bilan["ebay_etat"] = "non branché (clés absentes : EBAY_CLIENT_ID et EBAY_CLIENT_SECRET, ou config.json)"
    bilan["evaluees"] = score.evaluer_tout(con, fiches, conf)
    bilan["nouvelles"] = sorted(lignes(con, "id > ?", (dernier_id,)),
                                key=lambda r: (ORDRE.index(r["verdict"]) if r["verdict"] in ORDRE else 9,
                                               -(r["score_opportunite"] or -1), r["score_risque"] or 0))
    bilan["baisses"] = baisses_depuis(con, dernier_prix)
    bilan["actives"] = con.execute("SELECT COUNT(*) FROM annonces WHERE actif=1").fetchone()[0]
    return bilan


def _eur(v):
    return "?" if v is None else f"{v:,.0f} €".replace(",", " ")


def _note(v):
    return "?" if v is None else f"{v:.0f}"


def _ligne(a):
    import json
    alertes = [x.get("message", "") for x in json.loads(a.get("alertes") or "[]")][:2]
    titre = (a["titre"] or "").replace("|", "/")[:70]
    km = f"{a['km']:,} km".replace(",", " ") if a.get("km") else "km ?"
    return (f"| {VERDICTS.get(a['verdict'], a['verdict'] or '')} | {_eur(a['marge_eur'])} | {_eur(a['cout_rendu_eur'])} | "
            f"{_eur(a['valeur_marche_eur'])} | {_note(a['score_opportunite'])} / {_note(a['score_risque'])} | {a['pays'] or ''} | {a['annee'] or '?'}, {km} | "
            f"[{titre}]({a['url']}) | {' ; '.join(alertes)} |")


def rapport_md(bilan, conf):
    """Rapport court en Markdown : nouveautés notées et baisses de prix."""
    jour = bilan["debut"][:10]
    L = [f"# Vroum, relevé du {jour}", "",
         f"- eBay : {bilan['ebay_etat']}" + (f" ({bilan['ebay']['vues']} résultats vus, {bilan['ebay']['gardees']} gardés)" if bilan["ebay"] else ""),
         f"- Relevés CSV importés : {', '.join(r['nom'] + ' (' + str(r['importees']) + ')' for r in bilan['releves']) or 'aucun nouveau'}",
         f"- {len(bilan['nouvelles'])} nouvelles annonces, {len(bilan['baisses'])} baisses de prix, "
         f"{bilan['desactivees']} annonces eBay disparues, {bilan['actives']} annonces actives en base",
         f"- 1 £ = {conf['taux_change']['GBP']} €. Marge = revente estimée moins coût rendu en France, avant travaux imprévus ; "
         "une revente issue d'un repère (peu de comparables) est de confiance faible.", ""]
    if bilan["nouvelles"]:
        L += ["## Nouvelles annonces", "",
              "| Verdict | Marge | Coût rendu | Revente | Opp. / risque | Pays | Année, km | Annonce | Alertes |",
              "|---|---|---|---|---|---|---|---|---|"]
        L += [_ligne(a) for a in bilan["nouvelles"]]
        L.append("")
    if bilan["baisses"]:
        L += ["## Baisses de prix", ""]
        for a, avant in bilan["baisses"]:
            L.append(f"- [{(a['titre'] or '')[:70]}]({a['url']}) : {avant:,.0f} → {a['prix']:,.0f} {a['devise']} "
                     f"({(a['prix'] - avant) / avant:+.0%}), marge {_eur(a['marge_eur'])}, "
                     f"{VERDICTS.get(a['verdict'], a['verdict'] or '')}".replace(",", " "))
        L.append("")
    return "\n".join(L)
