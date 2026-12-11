"""Collecte quotidienne : relevés CSV déposés + API officielle eBay, puis notation et rapport des nouveautés.

Sources autorisées seulement : l'API eBay, l'API publique de Classic Driver et les fichiers CSV déposés dans data/releves/.
Aucune lecture automatique de leboncoin, Car & Classic ou d'un autre site qui l'interdit.
"""
import glob
import hashlib
import json
import os
from datetime import datetime, timedelta

from . import classicdriver, ebay, score
from .db import lignes, maintenant
from .importers import importer_csv

VERDICTS = {"a-creuser": "À creuser", "neutre": "Neutre", "trop-cher": "Trop cher", "prudence": "Prudence",
            "ecarter": "Écarter", "a-estimer": "À estimer"}
ORDRE = ["a-creuser", "neutre", "a-estimer", "prudence", "trop-cher", "ecarter"]


PASSES = """CREATE TABLE IF NOT EXISTS passes (
  id INTEGER PRIMARY KEY, debut TEXT, fin TEXT,
  etat TEXT,                 -- en-cours (passe interrompue si elle le reste), ok, partiel, echec
  ebay_etat TEXT, ebay_vues INTEGER, ebay_gardees INTEGER,
  nouvelles INTEGER, baisses INTEGER, desactivees INTEGER, actives INTEGER,
  releves_importes INTEGER, releves_en_echec INTEGER, taux_gbp REAL,
  a_creuser INTEGER,         -- parmi les nouvelles
  a_creuser_actives INTEGER, doublons_probables INTEGER,
  nouvelles_ids TEXT,        -- JSON : identifiants des annonces nouvelles de cette passe
  actives_par_pays TEXT,     -- JSON : {"GB": 22, "FR": 7, ...}
  repere_annonce INTEGER, repere_prix INTEGER  -- où reprendre : dernière annonce et dernier relevé de prix déjà rapportés
)"""
TERMINEE = ("ok", "partiel", "echec")


def importer_releves(con, fiches, conf, log=print):
    """Importe chaque CSV de data/releves/ une fois par contenu (nom + empreinte) ; un fichier illisible n'arrête pas la passe."""
    faits = {r[0] for r in con.execute("SELECT nom FROM releves_importes")}
    bilan = []
    for chemin in sorted(glob.glob(os.path.join(conf["releves"], "*.csv"))):
        nom = os.path.basename(chemin)
        with open(chemin, "rb") as f:
            cle = f"{nom}#{hashlib.sha1(f.read()).hexdigest()[:12]}"
        if cle in faits:
            continue
        corrige = any(x.startswith(nom + "#") for x in faits)
        if nom in faits and not corrige:  # importé avant le suivi par empreinte : on note l'empreinte, sans réimporter
            con.execute("INSERT INTO releves_importes VALUES (?,?,?)", (cle, maintenant(), 0))
            con.commit()
            continue
        try:
            with open(chemin, encoding="utf-8-sig", newline="") as f:
                entete = f.readline()
            if "url" not in [c.strip().strip('"').lower() for c in entete.split(",")]:
                raise ValueError("colonne « url » absente (séparateur attendu : la virgule ; colonnes : url, titre, prix, devise, pays…)")
            n, ignores = importer_csv(con, chemin, fiches, conf)
        except Exception as e:  # on le signale et on continue ; le fichier sera repris en entier une fois corrigé
            con.rollback()
            bilan.append({"nom": nom, "erreur": f"{type(e).__name__} : {e}"[:200]})
            log(f"  ! relevé {nom} illisible : {e}")
            continue
        con.execute("INSERT INTO releves_importes VALUES (?,?,?)", (cle, maintenant(), n))
        con.commit()
        bilan.append({"nom": nom, "importees": n, "ignorees": len(ignores), "corrige": corrige,
                      "raisons": [f"{(t or '?')[:40]} : {r}" for t, r in ignores[:3]]})
        log(f"  relevé {nom} : {n} importées, {len(ignores)} ignorées")
    return bilan


def desactiver_disparues(con, conf, satures=(), maintenant_dt=None):
    """Annonces eBay non revues : inactives après `jours_avant_inactive` jours, supprimées après `jours_avant_purge`.

    La licence de l'API eBay (§ 8.1(b)(1), lue le 10/12/2026) demande d'effacer un contenu qui n'est plus public :
    `ebay.purger_disparues` (vrai par défaut, décision du 10/12/2026) supprime l'annonce et son historique de prix.
    Le délai de 7 jours est un choix du projet, la licence n'en fixe pas. Une annonce n'est jamais déclarée disparue
    si la recherche de son (modèle, pays) a rempli sa limite : elle peut être en ligne, hors des résultats lus.
    Renvoie (désactivées, supprimées).
    """
    t = maintenant_dt or datetime.now()
    satures = {tuple(x) for x in satures}

    def anciennes(jours, condition):
        limite = (t - timedelta(days=jours)).isoformat(timespec="seconds")
        return [r[0] for r in con.execute(f"SELECT id, modele_id, pays FROM annonces WHERE source='ebay' AND {condition} "
                                          "AND derniere_vue < ?", (limite,)) if (r[1], r[2]) not in satures]
    supprimees = anciennes(conf["ebay"].get("jours_avant_purge", 7), "1=1") if conf["ebay"].get("purger_disparues") else []
    for aid in supprimees:
        for table, col in (("historique_prix", "annonce_id"), ("verifications", "annonce_id"), ("annonces", "id")):
            con.execute(f"DELETE FROM {table} WHERE {col}=?", (aid,))
    desactivees = anciennes(conf["ebay"]["jours_avant_inactive"], "actif=1")
    for aid in desactivees:
        con.execute("UPDATE annonces SET actif=0 WHERE id=?", (aid,))
    con.commit()
    return len(desactivees), len(supprimees)


def desactiver_perimees(con, conf, maintenant_dt=None):
    """Annonces hors eBay non revues depuis `releves_jours_avant_inactive` jours : inactives (rien n'est supprimé)."""
    jours = conf.get("releves_jours_avant_inactive", 45)
    limite = ((maintenant_dt or datetime.now()) - timedelta(days=jours)).isoformat(timespec="seconds")
    cur = con.execute("UPDATE annonces SET actif=0 WHERE COALESCE(source,'') != 'ebay' AND actif=1 AND derniere_vue < ? "
                      "AND COALESCE(statut,'nouvelle') = 'nouvelle'", (limite,))
    con.commit()
    return cur.rowcount


def baisses_depuis(con, dernier_releve_prix):
    """Annonces dont le prix a baissé depuis le relevé de prix n° `dernier_releve_prix` : [(annonce, ancien_prix)]."""
    out = []
    for a in lignes(con, "id IN (SELECT annonce_id FROM historique_prix WHERE rowid > ?)", (dernier_releve_prix,)):
        avant = con.execute("SELECT prix, devise FROM historique_prix WHERE annonce_id=? AND rowid <= ? ORDER BY rowid DESC LIMIT 1",
                            (a["id"], dernier_releve_prix)).fetchone()
        # même devise seulement : 8 000 EUR puis 7 500 GBP n'est pas une baisse
        if avant and avant[0] and a["prix"] and a["prix"] < avant[0] and (avant[1] or a["devise"]) == a["devise"]:
            out.append((a, avant[0]))
    return out


def doublons_probables(con):
    """Même voiture annoncée plusieurs fois : même modèle, année, kilométrage, pays et ville (si connue), adresses différentes.

    Renvoie des groupes d'annonces actives, la moins chère en tête. Rien n'est supprimé : c'est un signalement.
    """
    groupes = {}
    for a in lignes(con, "actif=1 AND modele_id IS NOT NULL AND annee IS NOT NULL AND km IS NOT NULL"):
        ville = (a.get("localisation") or "").split(",")[0].strip().lower()
        groupes.setdefault((a["modele_id"], a["annee"], a["km"], a["pays"]), {}).setdefault(ville, []).append(a)
    out = []
    for villes in groupes.values():
        sans_ville = villes.pop("", [])
        lots = list(villes.values()) or [[]]
        if len(lots) == 1:  # une annonce sans ville rejoint l'unique ville connue ; avec plusieurs villes, on ne tranche pas
            lots[0] += sans_ville
        out += [sorted(lot, key=lambda a: a["prix_eur"] or 0) for lot in lots if len(lot) > 1]
    return out


def _evaluer_jusqu_a_stabilite(con, fiches, conf, tours=4):
    """Les comparables d'une annonce dépendent des notes des autres : on réévalue jusqu'à ce que plus rien ne bouge."""
    avant = None
    for _ in range(tours):
        n = score.evaluer_tout(con, fiches, conf)
        apres = con.execute("SELECT id, verdict, marge_eur FROM annonces ORDER BY id").fetchall()
        apres = [tuple(r) for r in apres]
        if apres == avant:
            break
        avant = apres
    return n


def lancer(con, fiches, conf, log=print, collecteur=None, collecteur_cd=None):
    """Une passe complète. Renvoie un bilan (dict) ; bilan['nouvelles'] et bilan['baisses'] sont déjà notées.

    bilan['etat'] : 'ok', 'partiel' (un relevé ou une recherche eBay en échec) ou 'echec' (eBay injoignable).
    Les nouveautés se comptent depuis la dernière passe terminée : une passe interrompue ne fait rien perdre.
    """
    con.execute(PASSES)
    debut = maintenant()
    # repères par numéro de ligne plutôt que par heure : deux passes dans la même seconde restent distinctes
    prec = con.execute("SELECT repere_annonce, repere_prix FROM passes WHERE etat IN (?,?,?) ORDER BY id DESC LIMIT 1", TERMINEE).fetchone()
    if prec:
        dernier_id, dernier_prix = prec
    elif con.execute("SELECT COUNT(*) FROM passes").fetchone()[0]:
        dernier_id = dernier_prix = 0  # seules des passes interrompues : tout est encore à rapporter
    else:  # toute première passe sur une base peut-être déjà remplie à la main
        dernier_id = con.execute("SELECT COALESCE(MAX(id), 0) FROM annonces").fetchone()[0]
        dernier_prix = con.execute("SELECT COALESCE(MAX(rowid), 0) FROM historique_prix").fetchone()[0]
    interrompues = con.execute("SELECT COUNT(*) FROM passes WHERE etat='en-cours'").fetchone()[0]
    passe_id = con.execute("INSERT INTO passes (debut, etat) VALUES (?, 'en-cours')", (debut,)).lastrowid
    con.commit()
    bilan = {"id": passe_id, "debut": debut, "releves": importer_releves(con, fiches, conf, log), "ebay": None,
             "ebay_etat": "", "desactivees": 0, "supprimees": 0, "etat": "ok", "interrompues": interrompues}
    if any("erreur" in r for r in bilan["releves"]):
        bilan["etat"] = "partiel"
    if conf["ebay"].get("client_id") and conf["ebay"].get("client_secret"):
        try:
            bilan["ebay"] = (collecteur or ebay.collecter)(con, fiches, conf, None, log)
            err = bilan["ebay"].get("erreurs", 0)
            bilan["ebay_etat"] = "ok" if not err else f"{err} recherche(s) en échec"
            if err:
                bilan["etat"] = "partiel"
            else:  # une recherche en échec ne doit pas faire passer des annonces pour disparues
                bilan["desactivees"], bilan["supprimees"] = desactiver_disparues(con, conf, bilan["ebay"].get("satures", ()))
        except Exception as e:  # eBay injoignable ou réponse inattendue : les relevés déjà importés sont quand même rapportés
            con.rollback()
            bilan["ebay_etat"], bilan["etat"] = f"erreur : {type(e).__name__} : {e}"[:300], "echec"
    else:
        bilan["ebay_etat"] = "non branché (clés absentes : EBAY_CLIENT_ID et EBAY_CLIENT_SECRET, ou config.json)"
    bilan["classicdriver"], bilan["classicdriver_etat"] = None, "désactivé (classicdriver.actif)"
    if (conf.get("classicdriver") or {}).get("actif"):
        try:
            bilan["classicdriver"] = (collecteur_cd or classicdriver.collecter)(con, fiches, conf, log)
            err = bilan["classicdriver"]["erreurs"]
            bilan["classicdriver_etat"] = ("ok" if not err else f"{err} recherche(s) en échec") if not bilan["classicdriver"].get("blocage") else \
                "bloqué par Cloudflare (défi anti-robot sur l'adresse du serveur), autres pays non interrogés"
            if err and bilan["etat"] == "ok":
                bilan["etat"] = "partiel"
        except Exception as e:  # réponse inattendue : le reste de la passe continue
            con.rollback()
            bilan["classicdriver_etat"] = f"erreur : {type(e).__name__} : {e}"[:300]
            if bilan["etat"] == "ok":
                bilan["etat"] = "partiel"
    bilan["perimees"] = desactiver_perimees(con, conf)
    bilan["evaluees"] = _evaluer_jusqu_a_stabilite(con, fiches, conf)
    bilan["nouvelles"] = sorted(lignes(con, "id > ?", (dernier_id,)),
                                key=lambda r: (ORDRE.index(r["verdict"]) if r["verdict"] in ORDRE else 9,
                                               -(r["score_opportunite"] or -1), r["score_risque"] or 0))
    bilan["baisses"] = baisses_depuis(con, dernier_prix)
    bilan["actives"] = con.execute("SELECT COUNT(*) FROM annonces WHERE actif=1").fetchone()[0]
    bilan["actives_par_pays"] = dict(con.execute(
        "SELECT COALESCE(pays, '?'), COUNT(*) FROM annonces WHERE actif=1 GROUP BY 1 ORDER BY 2 DESC").fetchall())
    bilan["doublons"] = doublons_probables(con)
    bilan["a_creuser_actives"] = con.execute("SELECT COUNT(*) FROM annonces WHERE actif=1 AND verdict='a-creuser'").fetchone()[0]
    eb = bilan["ebay"] or {}
    con.execute("UPDATE passes SET fin=?, etat=?, ebay_etat=?, ebay_vues=?, ebay_gardees=?, nouvelles=?, baisses=?, desactivees=?, "
                "actives=?, releves_importes=?, releves_en_echec=?, taux_gbp=?, a_creuser=?, a_creuser_actives=?, "
                "doublons_probables=?, nouvelles_ids=?, actives_par_pays=?, repere_annonce=?, repere_prix=? WHERE id=?",
                (maintenant(), bilan["etat"], bilan["ebay_etat"], eb.get("vues"), eb.get("gardees"),
                 len(bilan["nouvelles"]), len(bilan["baisses"]), bilan["desactivees"] + bilan["perimees"], bilan["actives"],
                 sum("erreur" not in r for r in bilan["releves"]), sum("erreur" in r for r in bilan["releves"]),
                 conf["taux_change"]["GBP"], sum(a["verdict"] == "a-creuser" for a in bilan["nouvelles"]),
                 bilan["a_creuser_actives"], len(bilan["doublons"]), json.dumps([a["id"] for a in bilan["nouvelles"]]),
                 json.dumps(bilan["actives_par_pays"]),
                 con.execute("SELECT COALESCE(MAX(id), 0) FROM annonces").fetchone()[0],
                 con.execute("SELECT COALESCE(MAX(rowid), 0) FROM historique_prix").fetchone()[0], passe_id))
    con.commit()
    return bilan


def derniere_passe(con):
    """Dernière passe terminée (dict) ou None : pour le tableau de bord (« à jour au … », état d'eBay, nouveautés).

    Pour retrouver la dernière passe qui a apporté quelque chose : `SELECT * FROM passes WHERE nouvelles > 0 ORDER BY id DESC`.
    Les annonces d'une passe : `nouvelles_ids` (JSON). Une passe restée « en-cours » a été interrompue.
    """
    con.execute(PASSES)
    cur = con.execute("SELECT * FROM passes WHERE etat IN (?,?,?) ORDER BY id DESC LIMIT 1", TERMINEE)
    ligne = cur.fetchone()
    return dict(zip([c[0] for c in cur.description], ligne)) if ligne else None


DETAIL_MAX = 20


def _eur(v):
    return "?" if v is None else f"{v:,.0f} €".replace(",", " ")


def _note(v):
    return "?" if v is None else f"{v:.0f}"


def _court(message, n=110):
    m = message.replace("À vérifier (point critique du modèle) : ", "")
    return m if len(m) <= n else m[:n - 1].rsplit(" ", 1)[0] + "…"


def _a_detailler(a):
    """À creuser et à estimer toujours ; neutre seulement si la marge estimée est positive."""
    return a["verdict"] in ("a-creuser", "a-estimer") or (a["verdict"] == "neutre" and (a["marge_eur"] or 0) > 0)


def _pays(p):
    return "hors FR/UK/ES" if p in (None, "", "autre", "?") else p


def _bloc(a):
    """Une annonce en 3 lignes courtes, lisible sur téléphone (pas de tableau large)."""
    alertes = [x.get("message", "") for x in json.loads(a.get("alertes") or "[]")][:2]
    titre = (a["titre"] or "").replace("[", "(").replace("]", ")")[:70]
    km = f"{a['km']:,} km".replace(",", " ") if a.get("km") else "km ?"
    faible = " (confiance faible)" if "confiance faible" in (a.get("base_valeur") or "") else ""
    L = [f"- **{VERDICTS.get(a['verdict'], a['verdict'] or '?')}, marge {_eur(a['marge_eur'])}**{faible} : [{titre}]({a['url']})",
         f"  - {_pays(a['pays'])}, {a['annee'] or 'année ?'}, {km} · coût rendu {_eur(a['cout_rendu_eur'])}, revente {_eur(a['valeur_marche_eur'])} · "
         f"opportunité {_note(a['score_opportunite'])}/100, risque {_note(a['score_risque'])}/100"]
    if alertes:
        L.append("  - À vérifier : " + " ; ".join(_court(x) for x in alertes))
    return L


def rapport_md(bilan, conf):
    """Rapport court en Markdown : l'essentiel en tête, puis les nouveautés qui méritent un regard et les baisses."""
    jour = bilan["debut"][:10]
    nouv = bilan["nouvelles"]
    par_verdict = {v: sum(a["verdict"] == v for a in nouv) for v in ORDRE}
    etat = {"ok": "passe complète", "partiel": "passe incomplète, voir les lignes « ! »", "echec": "eBay injoignable"}[bilan.get("etat", "ok")]
    L = [f"# Vroum, relevé du {jour}", "",
         f"**{par_verdict['a-creuser']} à creuser** sur {len(nouv)} nouvelles annonces, {len(bilan['baisses'])} baisses de prix ({etat}).", "",
         f"- eBay : {bilan['ebay_etat']}" + (f" ({bilan['ebay']['vues']} résultats vus, {bilan['ebay']['gardees']} gardés, "
                                            f"{bilan['ebay'].get('doublons', 0)} doublons entre marchés)" if bilan["ebay"] else "")]
    cd = bilan.get("classicdriver")
    if bilan.get("classicdriver_etat"):
        L.append(("- " if not cd or not cd["erreurs"] else "- ! ") + f"Classic Driver : {bilan['classicdriver_etat']}"
                 + (f" ({cd['vues']} résultats vus, {cd['gardees']} gardés, {cd['hors_modeles']} hors de nos modèles, "
                    f"{cd['sans_prix']} sans prix fixe)" if cd else ""))
    if bilan.get("interrompues"):
        L.append(f"- ! {bilan['interrompues']} passe(s) précédente(s) interrompue(s) : leurs nouveautés sont reprises ici")
    for r in bilan["releves"]:
        if "erreur" in r:
            L.append(f"- ! Relevé {r['nom']} à corriger ({r['erreur']}). Les lignes d'avant l'erreur sont en base, le fichier sera repris en entier une fois corrigé.")
        else:
            L.append(f"- Relevé {r['nom']} : {r['importees']} importées, {r['ignorees']} ignorées" + (" (fichier corrigé, réimporté)" if r.get("corrige") else "")
                     + ("".join(f"\n  - ignorée : {x}" for x in r.get("raisons", []))))
            if not r["importees"]:
                L.append(f"- ! Relevé {r['nom']} : aucune annonce importée, vérifie son contenu")
    pays = ", ".join(f"{_pays(p)} {n}" for p, n in bilan.get("actives_par_pays", {}).items()) or "aucune"
    part = f"{bilan.get('a_creuser_actives', 0) / bilan['actives']:.0%}" if bilan["actives"] else "0 %"
    L += [f"- En base : {bilan['actives']} annonces actives ({pays}), {bilan['desactivees']} annonces eBay disparues "
          f"({bilan.get('supprimees', 0)} supprimées après 7 jours, comme le demande la licence eBay), "
          f"{bilan.get('perimees', 0)} annonces hors eBay périmées",
          f"- Taux de bonnes affaires : {bilan.get('a_creuser_actives', 0)} « À creuser » sur {bilan['actives']} annonces actives ({part})",
          f"- 1 £ = {conf['taux_change']['GBP']} €. Marge = revente estimée moins coût rendu en France, avant travaux imprévus.", ""]
    detail = [a for a in nouv if _a_detailler(a)]
    if detail:
        L += ["## Nouvelles annonces à regarder", ""]
        for a in detail[:DETAIL_MAX]:
            L += _bloc(a)
        if len(detail) > DETAIL_MAX:
            L.append(f"- et {len(detail) - DETAIL_MAX} autres dans le tableau de bord")
        L.append("")
    prudence = [a for a in nouv if a["verdict"] == "prudence" and (a["marge_eur"] or 0) > 0]
    if prudence:
        L += ["## Marge affichée mais risque élevé (à ne pas prendre pour une affaire)", ""]
        for a in prudence[:5]:
            alerte = [x.get("message", "") for x in json.loads(a.get("alertes") or "[]")][:1]
            L.append(f"- [{(a['titre'] or '').replace('[', '(').replace(']', ')')[:60]}]({a['url']}) : risque {_note(a['score_risque'])}/100"
                     + (f", {_court(alerte[0], 90)}" if alerte else ""))
        L.append("")
    reste = {}
    for a in nouv:
        if not _a_detailler(a) and a not in prudence:
            reste[VERDICTS.get(a["verdict"], "?")] = reste.get(VERDICTS.get(a["verdict"], "?"), 0) + 1
    if reste:
        L += ["Non détaillées (marge négative ou à écarter) : " + ", ".join(f"{n} « {nom} »" for nom, n in reste.items())
              + ". Elles restent visibles dans le tableau de bord.", ""]
    if bilan.get("doublons"):
        L += ["## Doublons probables (même voiture, plusieurs annonces)", ""]
        for lot in bilan["doublons"][:10]:
            a = lot[0]
            km = f"{a['km']:,}".replace(",", " ")
            L.append(f"- {(a['titre'] or '')[:60]} ({a['annee']}, {km} km, {a['pays']}) : "
                     + " · ".join(f"[{_eur(x['prix_eur'])}]({x['url']})" for x in lot[:4])
                     + (f" et {len(lot) - 4} autres" if len(lot) > 4 else ""))
        if len(bilan["doublons"]) > 10:
            L.append(f"- et {len(bilan['doublons']) - 10} autres groupes")
        L.append("")
    if bilan["baisses"]:
        L += ["## Baisses de prix", ""]
        for a, avant in bilan["baisses"]:
            prix = f"{avant:,.0f} → {a['prix']:,.0f}".replace(",", " ")
            L.append(f"- [{(a['titre'] or '')[:70]}]({a['url']}) : {prix} {a['devise']} "
                     f"({(a['prix'] - avant) / avant:+.0%}), marge {_eur(a['marge_eur'])}, "
                     f"{VERDICTS.get(a['verdict'], a['verdict'] or '')}")
        L.append("")
    return "\n".join(L)


def exporter_site(con, conf, jour=None):
    """Annonces actives de la base au format de site/listings.jsonl (audit du 11/12/2026, point 4, issue #171).

    Seules les annonces d'un modèle reconnu, avec un prix, partent vers le site ; le site applique ensuite
    son propre plafond de budget. Identifiant : préfixe de la source + identifiant de la source (ou fin d'URL).
    """
    jour = jour or datetime.now().strftime("%Y-%m-%d")
    out = []
    for r in con.execute("SELECT * FROM annonces WHERE actif=1 AND modele_id IS NOT NULL AND prix IS NOT NULL ORDER BY id"):
        r = dict(r) if not isinstance(r, dict) else r
        sid = str(r.get("source_id") or str(r["url"]).rstrip("/").split("/")[-1])
        src = (r.get("source") or "x")[:2].upper()
        spec = " · ".join(x for x in (f"{r['km']:,} {r.get('km_unite') or 'km'}".replace(",", " ") if r.get("km") else "",
                                      {"droite": "RHD", "gauche": "LHD"}.get(r.get("conduite") or "", "")) if x)
        out.append({"id": f"{src}-{sid}", "url": r["url"], "titre": r["titre"], "spec": spec, "prix": r["prix"],
                    "devise": r["devise"], "lieu": r.get("localisation") or "", "pays": r["pays"],
                    "annee": r.get("annee"), "releve": jour, "source": r.get("source") or ""})
    return out


def ecrire_export(annonces, chemin):
    """Écrit l'export (une annonce JSON par ligne) ; crée le dossier au besoin."""
    os.makedirs(os.path.dirname(chemin) or ".", exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        for a in annonces:
            f.write(json.dumps(a, ensure_ascii=False) + "\n")
    return len(annonces)
