"""Wikisource en français : recherche MediaWiki, EPUB fabriqué par ws-export."""
import httpx

API = "https://fr.wikisource.org/w/api.php"


def chercher(texte: str, client: httpx.Client) -> list[dict]:
    r = client.get(API, params={"action": "query", "list": "search", "srsearch": texte, "srnamespace": "0",
                                "srlimit": "20", "format": "json", "formatversion": "2"})
    r.raise_for_status()
    # Les chapitres sont des sous-pages (« Germinal/Partie I/Chapitre 4 ») : on ne garde que les œuvres.
    titres = [s["title"] for s in r.json().get("query", {}).get("search", []) if "/" not in s["title"]][:10]
    if not titres:
        return []
    r = client.get(API, params={"action": "query", "prop": "categories", "cllimit": "max", "redirects": "1",
                                "titles": "|".join(titres), "format": "json", "formatversion": "2"})
    r.raise_for_status()
    resultats = []
    for page in r.json().get("query", {}).get("pages", []):
        if page.get("missing"):
            continue
        # Pas de champ auteur dans l'API : les catégories le portent (« Romans d'Émile Zola »). Le rapprochement
        # avec la BnF vérifie que le nom de l'auteur y figure.
        categories = " ; ".join(c["title"].removeprefix("Catégorie:") for c in page.get("categories", []))
        resultats.append({"source": "wikisource", "source_id": page["title"], "titre": page["title"],
                          "auteur": "", "indices": categories})
    return resultats


def telecharger(source_id: str, client: httpx.Client) -> bytes:
    r = client.get("https://ws-export.wmcloud.org/", params={"format": "epub", "lang": "fr", "page": source_id},
                   timeout=120)
    r.raise_for_status()
    return r.content
