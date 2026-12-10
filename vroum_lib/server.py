"""Petit serveur local (127.0.0.1) : tableau de bord, réception du marque-page, vérifications."""
import csv
import io
import json
import os
import re
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import db, mot, score
from .config import RACINE
from .importers import depuis_capture, garder, normaliser_annonce

CHAMPS_JSON = ("alertes", "points_forts", "detail_cout")

LIENS = [
    ("FR", "leboncoin", "https://www.leboncoin.fr/recherche?category=2&text={q}"),
    ("FR", "eBay.fr", "https://www.ebay.fr/sch/i.html?_nkw={q}"),
    ("GB", "eBay.co.uk", "https://www.ebay.co.uk/sch/i.html?_nkw={q}"),
    ("GB", "Car & Classic", "https://www.carandclassic.com/search?q={q}"),
    ("ES", "eBay.es", "https://www.ebay.es/sch/i.html?_nkw={q}"),
    ("ES", "Wallapop", "https://es.wallapop.com/app/search?keywords={q}"),
    ("ES", "Milanuncios", "https://www.milanuncios.com/anuncios/?s={q}"),
]


def _ligne_json(r):
    for c in CHAMPS_JSON:
        try:
            r[c] = json.loads(r.get(c) or ("{}" if c == "detail_cout" else "[]"))
        except ValueError:
            pass
    r.pop("description", None)
    return r


def creer_handler(conf, fiches):
    par_id = {f["id"]: f for f in fiches}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _envoyer(self, code, corps, type_="application/json; charset=utf-8", extra=None):
            if not isinstance(corps, (bytes, bytearray)):
                corps = json.dumps(corps, ensure_ascii=False).encode() if "json" in type_ else str(corps).encode()
            self.send_response(code)
            self.send_header("Content-Type", type_)
            self.send_header("Content-Length", str(len(corps)))
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(corps)

        def _fichier(self, nom, type_="text/html; charset=utf-8"):
            with open(os.path.join(RACINE, "web", nom), "rb") as f:
                self._envoyer(200, f.read(), type_)

        def _corps(self):
            n = int(self.headers.get("Content-Length") or 0)
            return json.loads(self.rfile.read(n).decode() or "{}") if n else {}

        def do_GET(self):
            u = urllib.parse.urlparse(self.path)
            con = db.connecter(conf["base"])
            try:
                if u.path in ("/", "/index.html"):
                    return self._fichier("index.html")
                if u.path == "/ajouter":
                    return self._fichier("ajouter.html")
                if u.path == "/marque-page.js":
                    return self._fichier("marque-page.js", "text/javascript; charset=utf-8")
                if u.path == "/api/annonces":
                    return self._envoyer(200, [_ligne_json(r) for r in db.lignes(con)])
                if u.path.startswith("/api/annonce/"):
                    aid = int(u.path.rsplit("/", 1)[1])
                    r = db.lignes(con, "id=?", (aid,))
                    if not r:
                        return self._envoyer(404, {"erreur": "inconnue"})
                    r = r[0]
                    desc = r.get("description")
                    r = _ligne_json(r)
                    r["description"] = desc
                    r["historique_prix"] = [dict(x) for x in con.execute("SELECT date, prix, devise FROM historique_prix WHERE annonce_id=? ORDER BY date", (aid,))]
                    r["verifications"] = [dict(x) for x in con.execute("SELECT type, date, resultat FROM verifications WHERE annonce_id=? ORDER BY id DESC", (aid,))]
                    return self._envoyer(200, r)
                if u.path == "/api/modeles":
                    return self._envoyer(200, fiches)
                if u.path == "/api/liens":
                    out = []
                    for f in fiches:
                        if f["id"] == "autre":
                            continue
                        nom = re.sub(r"\(.*?\)", "", f["nom"]).split("/")[0].strip()
                        q = urllib.parse.quote(nom)
                        out.append({"modele": f["id"], "nom": f["nom"],
                                    "liens": [{"pays": p, "site": s, "url": t.format(q=q)} for p, s, t in LIENS]})
                    return self._envoyer(200, out)
                if u.path == "/export.csv":
                    rows = db.lignes(con)
                    buf = io.StringIO()
                    cols = ["verdict", "score_opportunite", "score_risque", "marge_eur", "prix_eur", "cout_rendu_eur", "valeur_marche_eur",
                            "modele_id", "version", "annee", "km", "pays", "conduite", "titre", "url", "statut"]
                    w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore", delimiter=";")
                    w.writeheader()
                    for r in sorted(rows, key=lambda r: -(r.get("score_opportunite") or 0)):
                        w.writerow(r)
                    return self._envoyer(200, ("﻿" + buf.getvalue()).encode(), "text/csv; charset=utf-8",
                                         {"Content-Disposition": "attachment; filename=annonces.csv"})
                return self._envoyer(404, {"erreur": "introuvable"})
            finally:
                con.close()

        def do_POST(self):
            u = urllib.parse.urlparse(self.path)
            con = db.connecter(conf["base"])
            try:
                corps = self._corps()
                if u.path == "/api/capture" and conf.get("garder_captures"):
                    # garde ce que le marque-page a relevé, pour en faire une page de test (dossier captures/, hors dépôt)
                    brut = json.dumps(corps, ensure_ascii=False, indent=1)
                    if len(brut) <= 200000:
                        dossier = os.path.join(RACINE, "captures")
                        os.makedirs(dossier, exist_ok=True)
                        hote = urllib.parse.urlparse(str(corps.get("adresse") or corps.get("url") or "")).netloc.lower()
                        hote = re.sub(r"[^a-z0-9.]", "", hote)[:60] or "inconnu"
                        with open(os.path.join(dossier, f"{hote}_{time.time_ns()}.json"), "w", encoding="utf-8") as f:
                            f.write(brut)
                if u.path in ("/api/capture", "/api/manuel"):
                    a = depuis_capture(corps, fiches, conf) if u.path == "/api/capture" else normaliser_annonce(corps, fiches, conf)
                    if corps.get("modele_id") and not a.get("modele_id"):
                        a["modele_id"] = corps["modele_id"]
                    ok, raison = garder(a, conf)
                    if not ok:
                        return self._envoyer(422, {"erreur": raison, "annonce": {k: a.get(k) for k in ("titre", "prix", "devise", "annee", "km")},
                                                   "modeles": [{"id": f["id"], "nom": f["nom"]} for f in fiches] if raison == "modèle non reconnu" else None})
                    aid, etat = db.enregistrer(con, a)
                    score.evaluer_tout(con, fiches, conf)
                    r = _ligne_json(db.lignes(con, "id=?", (aid,))[0])
                    return self._envoyer(200, {"etat": etat, "annonce": r})
                if u.path.startswith("/api/annonce/"):
                    aid = int(u.path.rsplit("/", 1)[1])
                    maj = {k: corps[k] for k in ("statut", "notes", "immat", "km", "annee", "photos") if k in corps}
                    if maj:
                        con.execute(f"UPDATE annonces SET {','.join(k + '=?' for k in maj)} WHERE id=?", list(maj.values()) + [aid])
                        con.commit()
                        score.evaluer_tout(con, fiches, conf)
                    return self._envoyer(200, {"ok": True})
                if u.path.startswith("/api/mot/"):
                    aid = int(u.path.rsplit("/", 1)[1])
                    a = db.lignes(con, "id=?", (aid,))[0]
                    immat = corps.get("immat") or a.get("immat")
                    if not immat:
                        return self._envoyer(400, {"erreur": "immatriculation inconnue"})
                    try:
                        data = mot.historique(immat, conf)
                    except Exception as e:
                        return self._envoyer(502, {"erreur": str(e)})
                    res, alertes = mot.analyser_historique(data, a)
                    con.execute("UPDATE annonces SET immat=? WHERE id=?", (immat, aid))
                    db.ajouter_verification(con, aid, "mot_uk", res, alertes)
                    score.evaluer_tout(con, fiches, conf)
                    return self._envoyer(200, {"resultat": res, "alertes": alertes})
                return self._envoyer(404, {"erreur": "introuvable"})
            finally:
                con.close()

    return H


def lancer(conf, fiches):
    port = conf["port"]
    srv = ThreadingHTTPServer(("127.0.0.1", port), creer_handler(conf, fiches))
    print(f"Tableau de bord : http://127.0.0.1:{port}  (Ctrl+C pour arrêter)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
