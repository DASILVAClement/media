"""Base SQLite : schéma, connexion, réglages de lecture."""
import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CHEMIN_DB = Path(os.environ.get("MEDIA_DB", RACINE / "data" / "media.db"))
COUVERTURES = CHEMIN_DB.parent / "couvertures"
EBOOKS = CHEMIN_DB.parent / "livres"
CACHE_COUVERTURES = CHEMIN_DB.parent / "cache" / "couvertures"
# Infos de la BnF gardées avec le livre ; les listes sont rangées en JSON.
REGISTRE = ("isbn", "editeur", "annee", "couverture", "ark", "sous_titre", "resume", "pages", "collection", "sujets",
            "contributeurs")
LISTES = ("sujets", "contributeurs")

SCHEMA = """
CREATE TABLE IF NOT EXISTS livres (
    id INTEGER PRIMARY KEY,
    titre TEXT NOT NULL,
    auteur TEXT NOT NULL DEFAULT '',
    langue TEXT NOT NULL DEFAULT 'fr',
    source TEXT,
    source_id TEXT,
    fichier TEXT,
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
CREATE TABLE IF NOT EXISTS catalogue_gutenberg (
    id INTEGER PRIMARY KEY,
    titre TEXT NOT NULL,
    auteur TEXT NOT NULL,
    cherche TEXT NOT NULL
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
    _ebook_facultatif(conn)
    _colonnes_registre(conn)


def _ebook_facultatif(conn: sqlite3.Connection) -> None:
    # Le 2026-12-09, « À lire » devient aussi la liste des livres qu'on n'a pas encore (payants, sans ebook) :
    # source et fichier deviennent facultatifs. SQLite ne sait pas retirer un NOT NULL, d'où la table refaite.
    colonnes = {c["name"]: c["notnull"] for c in conn.execute("PRAGMA table_info(livres)")}
    if not colonnes.get("fichier"):
        return
    conn.executescript(
        "ALTER TABLE livres RENAME TO livres_avant;"
        + SCHEMA.split("CREATE TABLE IF NOT EXISTS reglages")[0]
        + "INSERT INTO livres SELECT * FROM livres_avant; DROP TABLE livres_avant;"
    )


def _colonnes_registre(conn: sqlite3.Connection) -> None:
    # 2026-12-09 : l'édition trouvée dans les registres (core/registre.py), puis la fiche complète du livre.
    colonnes = {c["name"] for c in conn.execute("PRAGMA table_info(livres)")}
    for nom in REGISTRE:
        if nom not in colonnes:
            conn.execute(f"ALTER TABLE livres ADD COLUMN {nom} {'INTEGER' if nom == 'pages' else 'TEXT'}")


def lister_livres(conn: sqlite3.Connection, statut: str | None = None) -> list[dict]:
    requete = (
        "SELECT id, titre, auteur, statut, progression, fichier IS NOT NULL AS ebook,"
        " couverture IS NOT NULL AS a_couverture, isbn, editeur, annee, ajoute_le FROM livres"
    )
    args: tuple = ()
    if statut:
        requete += " WHERE statut = ?"
        args = (statut,)
    lignes = conn.execute(requete + " ORDER BY ajoute_le DESC, id DESC", args)
    return [dict(l, ebook=bool(l["ebook"]), a_couverture=bool(l["a_couverture"])) for l in lignes]


def lire_livre(conn: sqlite3.Connection, livre_id: int) -> dict | None:
    ligne = conn.execute("SELECT * FROM livres WHERE id = ?", (livre_id,)).fetchone()
    if not ligne:
        return None
    livre = dict(ligne)
    for nom in LISTES:
        livre[nom] = json.loads(livre[nom]) if livre[nom] else []
    return livre


def trouver_livre(conn: sqlite3.Connection, titre: str, auteur: str) -> dict | None:
    ligne = conn.execute(
        "SELECT id FROM livres WHERE lower(titre) = lower(?) AND lower(auteur) = lower(?)", (titre, auteur)
    ).fetchone()
    return lire_livre(conn, ligne["id"]) if ligne else None


def enregistrer_registre(conn: sqlite3.Connection, livre_id: int, infos: dict) -> None:
    champs = {k: (json.dumps(v, ensure_ascii=False) if k in LISTES else v) for k, v in infos.items() if k in REGISTRE}
    if champs:
        affectations = ", ".join(f"{k} = ?" for k in champs)
        conn.execute(f"UPDATE livres SET {affectations} WHERE id = ?", (*champs.values(), livre_id))


def ajouter_fiche(conn: sqlite3.Connection, titre: str, auteur: str) -> int | None:
    """Un livre sans ebook, rangé dans « À lire ». None s'il y est déjà (même titre et même auteur)."""
    if trouver_livre(conn, titre, auteur):
        return None
    return conn.execute("INSERT INTO livres (titre, auteur) VALUES (?, ?)", (titre, auteur)).lastrowid


def attacher_ebook(conn: sqlite3.Connection, livre_id: int, source: str, source_id: str, fichier: str, taille: int) -> None:
    conn.execute("UPDATE livres SET source = ?, source_id = ?, fichier = ?, taille = ? WHERE id = ?",
                 (source, source_id, fichier, taille, livre_id))


def ebook_deja_la(conn: sqlite3.Connection, source: str, source_id: str) -> int | None:
    ligne = conn.execute("SELECT id FROM livres WHERE source = ? AND source_id = ?", (source, source_id)).fetchone()
    return ligne["id"] if ligne else None


def changer_statut(conn: sqlite3.Connection, livre_id: int, statut: str) -> bool:
    return conn.execute(
        "UPDATE livres SET statut = ?, fini_le = CASE WHEN ? = 'lu' THEN coalesce(fini_le, datetime('now')) END"
        " WHERE id = ?", (statut, statut, livre_id)
    ).rowcount > 0


def retirer_livre(conn: sqlite3.Connection, livre_id: int) -> bool:
    return conn.execute("DELETE FROM livres WHERE id = ?", (livre_id,)).rowcount > 0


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
