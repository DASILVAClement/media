"""Project Gutenberg : son catalogue CSV, filtré sur le français, est gardé dans la base et cherché sur place.

gutenberg.org répondait 503 et Gutendex bloque le serveur (2026-11-26) : on passe par le miroir pglaf, lent
(le catalogue de 21 Mo met plusieurs minutes), d'où l'import en tâche de fond une fois par mois.
"""
import csv
import io
import sqlite3
import threading

import httpx

from core.registre import normaliser

MIROIR = "https://gutenberg.pglaf.org/cache/epub"
_import_en_cours = threading.Lock()


def _auteur(auteurs: str) -> str:
    # « Zola, Émile, 1840-1902; Autre, Nom » : le premier auteur, prénom d'abord, sans les dates.
    premier = auteurs.split(";")[0]
    morceaux = [m.strip() for m in premier.split(",") if m.strip() and not m.strip()[:1].isdigit()]
    return " ".join(reversed(morceaux[:2])) if len(morceaux) > 1 else (morceaux[0] if morceaux else "")


def importer(conn: sqlite3.Connection, client: httpx.Client) -> int:
    r = client.get(f"{MIROIR}/feeds/pg_catalog.csv", timeout=900)
    r.raise_for_status()
    lignes = []
    for l in csv.DictReader(io.StringIO(r.text)):
        if l["Language"] != "fr" or l["Type"] != "Text":
            continue
        titre = " ".join(l["Title"].split())
        auteur = _auteur(l["Authors"])
        lignes.append((int(l["Text#"]), titre, auteur, normaliser(f"{titre} {l['Authors']}")))
    conn.execute("DELETE FROM catalogue_gutenberg")
    conn.executemany("INSERT INTO catalogue_gutenberg (id, titre, auteur, cherche) VALUES (?, ?, ?, ?)", lignes)
    conn.execute("INSERT INTO reglages (cle, valeur) VALUES ('gutenberg_importe', datetime('now'))"
                 " ON CONFLICT (cle) DO UPDATE SET valeur = excluded.valeur")
    return len(lignes)


def a_rafraichir(conn: sqlite3.Connection) -> bool:
    ligne = conn.execute("SELECT valeur FROM reglages WHERE cle = 'gutenberg_importe'").fetchone()
    return ligne is None or conn.execute("SELECT ? < datetime('now', '-30 days')", (ligne[0],)).fetchone()[0]


def rafraichir_en_fond(connecter) -> None:
    """Importe le catalogue dans un fil à part si son dernier import a plus de 30 jours."""
    def tache():
        if not _import_en_cours.acquire(blocking=False):
            return
        try:
            conn = connecter()
            try:
                if a_rafraichir(conn):
                    with httpx.Client(headers={"User-Agent": "Media (application personnelle de lecture)"}) as client:
                        importer(conn, client)
                    conn.commit()
            finally:
                conn.close()
        except (httpx.HTTPError, csv.Error):
            pass
        finally:
            _import_en_cours.release()
    threading.Thread(target=tache, daemon=True).start()


def chercher(texte: str, conn: sqlite3.Connection) -> list[dict]:
    mots = normaliser(texte).split()
    if not mots:
        return []
    condition = " AND ".join("(' ' || cherche || ' ') LIKE ?" for _ in mots)
    lignes = conn.execute(f"SELECT id, titre, auteur FROM catalogue_gutenberg WHERE {condition} LIMIT 20",
                          [f"% {m} %" for m in mots])
    return [{"source": "gutenberg", "source_id": str(l["id"]), "titre": l["titre"], "auteur": l["auteur"]} for l in lignes]


def telecharger(source_id: str, client: httpx.Client) -> bytes:
    r = client.get(f"{MIROIR}/{int(source_id)}/pg{int(source_id)}-images-3.epub", timeout=120)
    r.raise_for_status()
    return r.content
