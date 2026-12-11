"""Petit serveur local (127.0.0.1) : tableau de bord, réception du marque-page, vérifications."""
import csv
import io
import json
import os
import re
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import db, dossier, mot, preferences, score
from .config import RACINE
from .importers import depuis_capture, garder, normaliser_annonce

CHAMPS_JSON = ("alertes", "points_forts", "detail_cout")
STATUTS = ("nouvelle", "suivie", "contactee", "achetee", "ecartee")
ENTIERS = ("km", "annee", "photos")
TEXTES = ("notes", "immat")

LIENS = [
    ("FR", "leboncoin", "https://www.leboncoin.fr/recherche?category=2&text={q}"),
    ("FR", "eBay.fr", "https://www.ebay.fr/sch/i.html?_nkw={q}"),
    ("GB", "eBay.co.uk", "https://www.ebay.co.uk/sch/i.html?_nkw={q}"),
    ("GB", "Car & Classic", "https://www.carandclassic.com/search?q={q}"),
    ("ES", "eBay.es", "https://www.ebay.es/sch/i.html?_nkw={q}"),
    ("ES", "Wallapop", "https://es.wallapop.com/app/search?keywords={q}"),
    ("ES", "Milanuncios", "https://www.milanuncios.com/anuncios/?s={q}"),
    # Pays ajoutés avec les préférences (issue #111) : liens à ouvrir soi-même, puis « + Vroum » sur l'annonce.
    ("DE", "eBay.de", "https://www.ebay.de/sch/i.html?_nkw={q}"),
    ("DE", "Kleinanzeigen", "https://www.kleinanzeigen.de/s-autos/{q}/k0c216"),
    ("BE", "2ememain", "https://www.2ememain.be/q/{q}/"),
    ("NL", "Marktplaats", "https://www.marktplaats.nl/q/{q}/"),
    ("IT", "eBay.it", "https://www.ebay.it/sch/i.html?_nkw={q}"),
    ("IT", "Subito", "https://www.subito.it/annunci-italia/vendita/auto/?q={q}"),
]


def _ligne_json(r):
    for c in CHAMPS_JSON:
        try:
            r[c] = json.loads(r.get(c) or ("{}" if c == "detail_cout" else "[]"))
        except ValueError:
            pass
    r.pop("description", None)
    return r


class Refus(Exception):
    """Requête refusée : code HTTP et message affichable dans le tableau de bord."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code, self.message = code, message


def _id(chemin):
    """Identifiant en fin de chemin (/api/annonce/12) ; 404 s'il n'est pas numérique."""
    fin = chemin.rsplit("/", 1)[1]
    if not (fin.isascii() and fin.isdigit()):
        raise Refus(404, "introuvable")
    return int(fin)


def _entier(champ, v):
    """Entier positif, chaîne de chiffres ou None (vide le champ) ; sinon 400."""
    if v is None:
        return None
    if isinstance(v, str) and v.strip().isascii() and v.strip().isdigit():
        return int(v)
    if isinstance(v, int) and not isinstance(v, bool) and v >= 0:
        return v
    raise Refus(400, f"{champ} : nombre entier attendu")


def _maj(corps):
    """Champs modifiables d'une annonce, contrôlés avant toute écriture."""
    maj = {}
    if "statut" in corps:
        if not (isinstance(corps["statut"], str) and corps["statut"] in STATUTS):
            raise Refus(400, "statut inconnu (attendu : " + ", ".join(STATUTS) + ")")
        maj["statut"] = corps["statut"]
    for k in TEXTES:
        if k in corps:
            if not (corps[k] is None or isinstance(corps[k], str)):
                raise Refus(400, f"{k} : texte attendu")
            maj[k] = corps[k]
    for k in ENTIERS:
        if k in corps:
            maj[k] = _entier(k, corps[k])
    return maj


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
            try:
                n = int(self.headers.get("Content-Length") or 0)
                corps = json.loads(self.rfile.read(n).decode() or "{}") if n > 0 else {}
            except ValueError:
                raise Refus(400, "requête illisible (JSON attendu)") from None
            if n < 0 or not isinstance(corps, dict):
                raise Refus(400, "requête illisible (objet JSON attendu)")
            return corps

        def _traiter(self, action):
            """Refus -> son code ; toute autre erreur -> 500 JSON plutôt qu'une connexion coupée."""
            con = None
            try:
                con = db.connecter(conf["base"])
                action(con, urllib.parse.urlparse(self.path))
            except Refus as e:
                self._envoyer(e.code, {"erreur": e.message})
            except Exception as e:
                self._envoyer(500, {"erreur": f"erreur interne du serveur ({type(e).__name__} : {e})"})
            finally:
                if con is not None:
                    con.close()

        def do_GET(self):
            self._traiter(self._get)

        def do_POST(self):
            self._traiter(self._post)

        def _prive(self):
            """Papiers du véhicule : seulement le navigateur de ce PC, sur cette adresse (ni autre site, ni rebinding DNS)."""
            port = self.server.server_address[1] if hasattr(self, "server") else conf["port"]
            hotes = {f"127.0.0.1:{port}", f"localhost:{port}"}
            origine = self.headers.get("Origin")
            if self.headers.get("Host") not in hotes or (origine and origine.split("//", 1)[-1] not in hotes) \
                    or self.headers.get("Sec-Fetch-Site") in ("cross-site", "same-site"):
                raise Refus(403, "dossiers privés : ouvre http://127.0.0.1:%d/dossier sur ce PC" % port)

        def _dossier_get(self, u):
            self._prive()
            if u.path == "/dossier":
                return self._fichier("dossier.html")
            if u.path == "/api/dossiers":
                return self._envoyer(200, dossier.lister(conf))
            m = re.fullmatch(r"/api/dossier/([\w-]+)(?:/piece/([^/]+))?", u.path)
            if not m:
                raise Refus(404, "introuvable")
            try:
                if m.group(2):
                    with open(dossier.chemin_piece(conf, m.group(1), urllib.parse.unquote(m.group(2))), "rb") as f:
                        octets = f.read()
                    ext = os.path.splitext(m.group(2))[1].lower()
                    type_ = {".pdf": "application/pdf", ".png": "image/png", ".webp": "image/webp"}.get(ext, "image/jpeg")
                    return self._envoyer(200, octets, type_, {"X-Content-Type-Options": "nosniff", "Cache-Control": "no-store",
                                                             "Content-Security-Policy": "sandbox"})
                fiche = dossier.lire(conf, m.group(1))
            except (KeyError, FileNotFoundError, ValueError):
                raise Refus(404, "dossier introuvable") from None
            return self._envoyer(200, {"id": m.group(1), "fiche": fiche, "pieces": dossier.pieces(conf, m.group(1)),
                                       "analyse": dossier.verifier(fiche)}, extra={"Cache-Control": "no-store"})

        def _dossier_post(self, u):
            self._prive()
            corps = self._corps()
            m = re.fullmatch(r"/api/dossier(?:/([\w-]+)(/piece)?)?", u.path)
            if not m:
                raise Refus(404, "introuvable")
            try:
                if m.group(2):
                    n = dossier.ajouter_piece(conf, m.group(1), corps.get("nom"), corps.get("contenu"))
                    return self._envoyer(200, {"ok": True, "nom": n})
                fiche = corps.get("fiche")
                if not isinstance(fiche, dict):
                    raise Refus(400, "fiche attendue")
                did = dossier.enregistrer(conf, fiche, m.group(1))
            except KeyError:
                raise Refus(404, "dossier introuvable") from None
            except ValueError as e:
                raise Refus(400, str(e)) from None
            return self._envoyer(200, {"id": did, "analyse": dossier.verifier(fiche)})

        def _get(self, con, u):
            if u.path == "/dossier" or u.path.startswith("/api/dossier"):
                return self._dossier_get(u)
            if u.path in ("/", "/index.html"):
                return self._fichier("index.html")
            if u.path == "/ajouter":
                return self._fichier("ajouter.html")
            if u.path == "/marque-page.js":
                return self._fichier("marque-page.js", "text/javascript; charset=utf-8")
            if u.path == "/api/annonces":
                return self._envoyer(200, [_ligne_json(r) for r in db.lignes(con)])
            if u.path.startswith("/api/annonce/"):
                aid = _id(u.path)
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
                pays = preferences.de_conf(conf)["pays"]  # seulement les pays retenus dans les préférences
                for f in fiches:
                    if f["id"] == "autre":
                        continue
                    nom = re.sub(r"\(.*?\)", "", f["nom"]).split("/")[0].strip()
                    q = urllib.parse.quote(nom)
                    out.append({"modele": f["id"], "nom": f["nom"],
                                "liens": [{"pays": p, "site": s, "url": t.format(q=q)} for p, s, t in LIENS if p in pays]})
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

        def _post(self, con, u):
            if u.path.startswith("/api/dossier"):
                return self._dossier_post(u)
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
                if not (isinstance(corps.get("url"), str) and corps["url"].strip()):
                    raise Refus(400, "adresse (url) de l'annonce manquante")
                try:
                    a = depuis_capture(corps, fiches, conf) if u.path == "/api/capture" else normaliser_annonce(corps, fiches, conf)
                except (ValueError, KeyError, TypeError, AttributeError):
                    raise Refus(422, "annonce illisible : vérifie le prix, l'année, le kilométrage et le nombre de photos (chiffres attendus)") from None
                modele = corps.get("modele_id")
                if isinstance(modele, str) and modele in par_id and not a.get("modele_id"):
                    a["modele_id"] = modele
                ok, raison = garder(a, conf)
                if not ok:
                    return self._envoyer(422, {"erreur": raison, "annonce": {k: a.get(k) for k in ("titre", "prix", "devise", "annee", "km")},
                                               "modeles": [{"id": f["id"], "nom": f["nom"]} for f in fiches] if a.get("page") != "liste" else None})
                aid, etat = db.enregistrer(con, a)
                score.evaluer_tout(con, fiches, conf)
                r = _ligne_json(db.lignes(con, "id=?", (aid,))[0])
                return self._envoyer(200, {"etat": etat, "annonce": r})
            if u.path.startswith("/api/annonce/"):
                aid = _id(u.path)
                if not db.lignes(con, "id=?", (aid,)):
                    raise Refus(404, "inconnue")
                maj = _maj(corps)
                if maj:
                    con.execute(f"UPDATE annonces SET {','.join(k + '=?' for k in maj)} WHERE id=?", list(maj.values()) + [aid])
                    con.commit()
                    score.evaluer_tout(con, fiches, conf)
                return self._envoyer(200, {"ok": True})
            if u.path.startswith("/api/mot/"):
                aid = _id(u.path)
                r = db.lignes(con, "id=?", (aid,))
                if not r:
                    raise Refus(404, "inconnue")
                a = r[0]
                immat = corps.get("immat") or a.get("immat")
                if not isinstance(immat, str) or not immat.strip():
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

    return H


def lancer(conf, fiches):
    port = conf["port"]
    srv = ThreadingHTTPServer(("127.0.0.1", port), creer_handler(conf, fiches))
    print(f"Tableau de bord : http://127.0.0.1:{port}  (Ctrl+C pour arrêter)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
