#!/usr/bin/env python3
"""Vroum : base d'annonces de youngtimers années 90 (FR / UK / ES), score d'achat-revente et fiabilité.

Commandes :
  python vroum.py ebay [--modele ID ...]   collecte via l'API officielle eBay (FR, UK, ES)
  python vroum.py quotidien [--rapport DOSSIER]  passe du jour : relevés CSV + eBay, notation, rapport des nouveautés
  python vroum.py classicdriver [--csv F]  recherche Classic Driver écrite en relevé CSV (poste non bloqué)
  python vroum.py import FICHIER.csv       importe des annonces saisies ou exportées
  python vroum.py score                    recalcule valeurs, marges, risques et verdicts
  python vroum.py top [N]                  affiche les N meilleures opportunités
  python vroum.py mot IMMAT [--annonce ID] historique MOT britannique (API DVSA)
  python vroum.py serve                    ouvre le tableau de bord local
  python vroum.py modeles                  liste les fiches modèles
"""
import argparse
import json
import os
import sys

from vroum_lib import db, ebay, mot, quotidien, score
from vroum_lib.config import charger_config, charger_fiches, maj_taux_bce
from vroum_lib.importers import importer_csv

VERDICTS = {"a-creuser": "À CREUSER", "neutre": "neutre", "trop-cher": "trop cher", "prudence": "PRUDENCE",
            "ecarter": "ÉCARTER", "a-estimer": "à estimer"}


def afficher_top(con, n):
    rows = db.lignes(con, "verdict NOT IN ('ecarter') AND COALESCE(statut,'') != 'ecartee'")
    rows.sort(key=lambda r: (-(r["score_opportunite"] or -1), r["score_risque"] or 0))
    print(f"{'verdict':10} {'opp':>4} {'risq':>4} {'marge €':>9} {'prix €':>8} {'pays':4} {'année':5} {'km':>7}  titre")
    for r in rows[:n]:
        print(f"{VERDICTS.get(r['verdict'], r['verdict'] or ''):10} {r['score_opportunite'] or 0:4.0f} {r['score_risque'] or 0:4.0f} "
              f"{(r['marge_eur'] or 0):9,.0f} {(r['prix_eur'] or 0):8,.0f} {r['pays'] or '':4} {r['annee'] or '':5} "
              f"{r['km'] or '':>7}  {(r['titre'] or '')[:60]}".replace(",", " "))
        print(f"{'':48}{r['url']}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", help="chemin de config.json")
    sp = p.add_subparsers(dest="cmd", required=True)
    e = sp.add_parser("ebay"); e.add_argument("--modele", nargs="*")
    q = sp.add_parser("quotidien"); q.add_argument("--rapport", default="rapports", help="dossier des rapports datés")
    q.add_argument("--site", help="écrit aussi les annonces actives pour le site (ex. site/releves/auto.jsonl)")
    i = sp.add_parser("import"); i.add_argument("fichier")
    c = sp.add_parser("classicdriver"); c.add_argument("--csv", help="relevé à écrire (défaut : data/releves/classicdriver_AAAA-MM-JJ.csv)")
    sp.add_parser("score")
    t = sp.add_parser("top"); t.add_argument("n", nargs="?", type=int, default=20)
    m = sp.add_parser("mot"); m.add_argument("immat"); m.add_argument("--annonce", type=int)
    sp.add_parser("serve")
    sp.add_parser("modeles")
    dv = sp.add_parser("dossier", help="vérifier une fiche de dossier papiers (JSON), sans rien enregistrer")
    dv.add_argument("fiche")
    args = p.parse_args(argv)

    conf = maj_taux_bce(charger_config(args.config))
    fiches = charger_fiches(conf)
    con = db.connecter(conf["base"])

    if args.cmd == "ebay":
        try:
            stats = ebay.collecter(con, fiches, conf, args.modele)
        except ebay.ErreurEbay as err:
            sys.exit(f"Erreur eBay : {err}")
        print(f"{stats['vues']} résultats vus, {stats['gardees']} annonces gardées, {stats['nouvelles']} nouvelles, {stats['baisses']} baisses de prix")
        score.evaluer_tout(con, fiches, conf)
        afficher_top(con, 10)
    elif args.cmd == "quotidien":
        bilan = quotidien.lancer(con, fiches, conf)
        texte = quotidien.rapport_md(bilan, conf)
        os.makedirs(args.rapport, exist_ok=True)
        chemin = os.path.join(args.rapport, bilan["debut"][:10] + ".md")
        if os.path.exists(chemin):  # deuxième passe du jour : ne pas écraser le rapport du matin
            chemin = chemin[:-3] + "_" + bilan["debut"][11:16].replace(":", "h") + f"_passe{bilan['id']}.md"
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(texte)
        print(texte)
        print(f"Rapport écrit : {chemin}")
        if args.site:
            print(f"Site : {quotidien.ecrire_export(quotidien.exporter_site(con, conf), args.site)} annonces écrites dans {args.site}")
        sys.exit({"ok": 0, "partiel": 1, "echec": 2}[bilan["etat"]])
    elif args.cmd == "classicdriver":
        from datetime import date
        from vroum_lib import classicdriver
        chemin = args.csv or os.path.join(conf["releves"], f"classicdriver_{date.today().isoformat()}.csv")
        st = classicdriver.exporter_csv(chemin, fiches, conf)
        print(f"Classic Driver : {st['vues']} résultats vus, {st['gardees']} gardés, {st['hors_modeles']} hors de nos modèles, "
              f"{st['hors_preferences']} hors préférences, {st['sans_prix']} sans prix fixe")
        if st["blocage"] or st["erreurs"]:
            sys.exit(f"Erreur : {st['blocage'] or str(st['erreurs']) + ' recherche(s) en échec'}")
        print(f"Relevé écrit : {chemin}" if st["gardees"] else "Aucune annonce retenue : pas de fichier écrit.")
    elif args.cmd == "import":
        n, ignores = importer_csv(con, args.fichier, fiches, conf)
        print(f"{n} annonces importées, {len(ignores)} ignorées")
        for titre, raison in ignores[:20]:
            print(f"  - {titre} : {raison}")
        score.evaluer_tout(con, fiches, conf)
    elif args.cmd == "score":
        print(f"{score.evaluer_tout(con, fiches, conf)} annonces évaluées (1 £ = {conf['taux_change']['GBP']} €)")
    elif args.cmd == "top":
        afficher_top(con, args.n)
    elif args.cmd == "mot":
        try:
            data = mot.historique(args.immat, conf)
        except Exception as err:
            sys.exit(f"Erreur DVSA : {err}")
        annonce = db.lignes(con, "id=?", (args.annonce,))[0] if args.annonce else None
        res, alertes = mot.analyser_historique(data, annonce)
        print(json.dumps(res, ensure_ascii=False, indent=1))
        for a in alertes:
            print(f"[{a['gravite']}] {a['message']}")
        if annonce:
            db.ajouter_verification(con, annonce["id"], "mot_uk", res, alertes)
            score.evaluer_tout(con, fiches, conf)
    elif args.cmd == "serve":
        from vroum_lib.server import lancer
        score.evaluer_tout(con, fiches, conf)
        con.close()
        lancer(conf, fiches)
    elif args.cmd == "dossier":
        from vroum_lib import dossier
        with open(args.fiche, encoding="utf-8") as f:
            a = dossier.verifier(json.load(f))
        print(f"{a['score']} % · {a['verdict']}")
        for c in a["controles"]:
            print(f"  [{c['etat']:9}] {c['titre']} : {c['detail']}")
    elif args.cmd == "modeles":
        for f in fiches:
            print(f"{f['id']:24} {f['nom']:50} {f['annees'][0]}-{f['annees'][1]}  demande {f['demande']}/5")


if __name__ == "__main__":
    main()
