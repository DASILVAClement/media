"""Base SQLite : schéma, connexion, réglages de lecture."""
import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CHEMIN_DB = Path(os.environ.get("MEDIA_DB", RACINE / "data" / "media.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS livres (
    id INTEGER PRIMARY KEY,
    titre TEXT NOT NULL,
    auteur TEXT NOT NULL DEFAULT '',
    langue TEXT NOT NULL DEFAULT 'fr',
    source TEXT NOT NULL,
    source_id TEXT NOT NULL,
    fichier TEXT NOT NULL,
    couverture TEXT,
    taille INTEGER NOT NULL DEFAULT 0,
    statut TEXT NOT NULL DEFAULT 'a_lire' CHECK (statut IN ('a_lire', 'en_cours', 'lu')),
    progression REAL NOT NULL DEFAULT 0,
    position TEXT,
    lu_le TEXT,
    fini_le TEXT,
    ajoute_le TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (source, source_id)
);
CREATE TABLE IF NOT EXISTS reglages (
    cle TEXT PRIMARY KEY,
    valeur TEXT NOT NULL
);
"""

REGLAGES_DEFAUT = {
    "police": "serif",
    "taille": 100,
    "interligne": 1.5,
    "theme_lecture": "clair",
}


def connecter(chemin: Path | None = None) -> sqlite3.Connection:
    chemin = Path(chemin or CHEMIN_DB)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(chemin)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def connexion(chemin: Path | None = None):
    conn = connecter(chemin)
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def initialiser(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)


def lire_reglages(conn: sqlite3.Connection) -> dict:
    valeurs = dict(REGLAGES_DEFAUT)
    for ligne in conn.execute("SELECT cle, valeur FROM reglages"):
        if ligne["cle"] in valeurs:
            valeurs[ligne["cle"]] = json.loads(ligne["valeur"])
    return valeurs


def ecrire_reglages(conn: sqlite3.Connection, valeurs: dict) -> None:
    for cle, valeur in valeurs.items():
        if cle in REGLAGES_DEFAUT:
            conn.execute(
                "INSERT INTO reglages (cle, valeur) VALUES (?, ?) ON CONFLICT (cle) DO UPDATE SET valeur = excluded.valeur",
                (cle, json.dumps(valeur)),
            )
