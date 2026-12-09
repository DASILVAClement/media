"""Ebooks libres et gratuits : catalogue OPDS, le meilleur pour le français (textes relus, mis en page)."""
import re
import xml.etree.ElementTree as ET

import httpx

from core.registre import normaliser

ATOM = "{http://www.w3.org/2005/Atom}"
OPDS = "https://www.ebooksgratuits.com/opds/feed.php"


def _auteur(nom: str) -> str:
    # « Zola, Emile » devient « Emile Zola ».
    nom, _, prenom = nom.partition(",")
    return f"{prenom.strip()} {nom.strip()}".strip()


def chercher(texte: str, client: httpx.Client) -> list[dict]:
    # Leur base est en latin1 : un accent dans la recherche fait planter leur requête (erreur PHP au milieu du XML,
    # 2026-12-09). Sans accents, la recherche les retrouve quand même.
    r = client.get(OPDS, params={"mode": "search", "query": normaliser(texte)})
    r.raise_for_status()
    resultats = []
    for entree in ET.fromstring(r.content).iter(f"{ATOM}entry"):
        epub = next((l.get("href", "") for l in entree.iter(f"{ATOM}link") if l.get("type") == "application/epub+zip"), "")
        ident = re.search(r"id=(\d+)", epub)
        if not ident:
            continue
        resultats.append({
            "source": "ebooksgratuits",
            "source_id": ident.group(1),
            "titre": (entree.findtext(f"{ATOM}title") or "").strip(),
            "auteur": _auteur(entree.findtext(f"{ATOM}author/{ATOM}name") or ""),
        })
    return resultats


def telecharger(source_id: str, client: httpx.Client) -> bytes:
    r = client.get("https://www.ebooksgratuits.com/newsendbook.php", params={"id": source_id, "format": "epub"})
    r.raise_for_status()
    return r.content
