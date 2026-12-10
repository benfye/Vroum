"""Base SQLite des annonces."""
import json
import sqlite3
from datetime import datetime

SCHEMA = """
CREATE TABLE IF NOT EXISTS annonces (
  id INTEGER PRIMARY KEY,
  url TEXT UNIQUE NOT NULL,
  source TEXT, source_id TEXT, pays TEXT,
  titre TEXT, description TEXT,
  prix REAL, devise TEXT, prix_eur REAL,
  annee INTEGER, km INTEGER, km_unite TEXT, conduite TEXT,
  vendeur TEXT, vendeur_type TEXT, vendeur_note REAL,
  localisation TEXT, photos INTEGER, image_url TEXT, immat TEXT,
  modele_id TEXT, version TEXT,
  premiere_vue TEXT, derniere_vue TEXT, actif INTEGER DEFAULT 1,
  statut TEXT DEFAULT 'nouvelle',   -- nouvelle, suivie, contactee, achetee, ecartee
  notes TEXT,
  -- calculé par score.py
  valeur_marche_eur REAL, base_valeur TEXT, cout_rendu_eur REAL, detail_cout TEXT,
  marge_eur REAL, score_opportunite REAL, score_risque REAL, verdict TEXT,
  alertes TEXT, points_forts TEXT
);
CREATE TABLE IF NOT EXISTS historique_prix (
  annonce_id INTEGER, date TEXT, prix REAL, devise TEXT
);
CREATE TABLE IF NOT EXISTS verifications (
  id INTEGER PRIMARY KEY, annonce_id INTEGER, type TEXT, date TEXT, resultat TEXT, alertes TEXT
);
CREATE TABLE IF NOT EXISTS releves_importes (
  nom TEXT PRIMARY KEY, date TEXT, annonces INTEGER
);
CREATE INDEX IF NOT EXISTS idx_modele ON annonces(modele_id);
"""

CHAMPS = ["source", "source_id", "pays", "titre", "description", "prix", "devise", "prix_eur", "annee", "km",
          "km_unite", "conduite", "vendeur", "vendeur_type", "vendeur_note", "localisation", "photos",
          "image_url", "immat", "modele_id", "version"]


def connecter(chemin):
    con = sqlite3.connect(chemin)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def maintenant():
    return datetime.now().isoformat(timespec="seconds")


def enregistrer(con, a):
    """Insère ou met à jour une annonce (clé = URL). Renvoie (id, 'nouvelle'|'maj'|'baisse')."""
    ligne = con.execute("SELECT id, prix FROM annonces WHERE url = ?", (a["url"],)).fetchone()
    t = maintenant()
    if ligne is None:
        cols = ["url"] + [c for c in CHAMPS if c in a] + ["premiere_vue", "derniere_vue"]
        vals = [a["url"]] + [a[c] for c in CHAMPS if c in a] + [t, t]
        cur = con.execute(f"INSERT INTO annonces ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})", vals)
        aid, etat = cur.lastrowid, "nouvelle"
        con.execute("INSERT INTO historique_prix VALUES (?,?,?,?)", (aid, t, a.get("prix"), a.get("devise")))
    else:
        aid, etat = ligne["id"], "maj"
        maj = {c: a[c] for c in CHAMPS if c in a and a[c] not in (None, "")}
        maj["derniere_vue"] = t
        maj["actif"] = 1
        con.execute(f"UPDATE annonces SET {','.join(k + '=?' for k in maj)} WHERE id=?", list(maj.values()) + [aid])
        if a.get("prix") and ligne["prix"] and abs(a["prix"] - ligne["prix"]) > 1:
            con.execute("INSERT INTO historique_prix VALUES (?,?,?,?)", (aid, t, a["prix"], a.get("devise")))
            if a["prix"] < ligne["prix"]:
                etat = "baisse"
    con.commit()
    return aid, etat


def lignes(con, where="1=1", params=()):
    return [dict(r) for r in con.execute(f"SELECT * FROM annonces WHERE {where}", params)]


def ajouter_verification(con, annonce_id, type_, resultat, alertes):
    con.execute("INSERT INTO verifications (annonce_id, type, date, resultat, alertes) VALUES (?,?,?,?,?)",
                (annonce_id, type_, maintenant(), json.dumps(resultat, ensure_ascii=False), json.dumps(alertes, ensure_ascii=False)))
    con.commit()
