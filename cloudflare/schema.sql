-- Base D1 « vroum-suivi » : suivi de Gestion partagé entre fye et jérém (issue #173, point 4).
-- Une ligne par document (aujourd'hui un seul : « gestion »), plus un historique pour revenir en arrière.
CREATE TABLE IF NOT EXISTS documents (
  nom TEXT PRIMARY KEY,
  contenu TEXT NOT NULL,          -- JSON du suivi (même forme que l'export de Gestion)
  modifie TEXT NOT NULL,          -- horodatage ISO de l'écriture
  par TEXT NOT NULL DEFAULT ''    -- adresse donnée par Cloudflare Access
);
CREATE TABLE IF NOT EXISTS historique (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nom TEXT NOT NULL,
  contenu TEXT NOT NULL,
  modifie TEXT NOT NULL,
  par TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS historique_nom ON historique (nom, id);
