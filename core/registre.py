"""Registres de livres : tous les livres, payants compris, mais sans leur texte.

- La BnF (catalogue général, API SRU, sans clé) donne l'édition française : ISBN, éditeur, année.
- Les couvertures viennent d'Open Library puis de Google Books, cherchées par ISBN.
Google Books bloque son API au serveur (403, testé le 2026-12-09) ; seule son adresse d'image répond.
"""
import hashlib
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import httpx

ENTETES = {"User-Agent": "Media (application personnelle de lecture)"}
SRU = "https://catalogue.bnf.fr/api/SRU"
NS = {"srw": "http://www.loc.gov/zing/srw/", "dc": "http://purl.org/dc/elements/1.1/"}
# Google répond 200 avec cette image « pas de couverture » quand il n'a rien : on la reconnaît à son empreinte.
GOOGLE_SANS_IMAGE = "a9af512c1e52ed9cafd06b8f212bf13940976703ee3a38573df558e28ce31a21"
TAILLE_MIN = 2000


def _mots(texte: str) -> str:
    return " ".join(re.findall(r"[^\W_]+", texte))


def lire_notices(xml: str) -> list[dict]:
    """Les notices d'une réponse SRU de la BnF (schéma Dublin Core), dans l'ordre du catalogue."""
    notices = []
    for dc in ET.fromstring(xml).iter("{http://www.openarchives.org/OAI/2.0/oai_dc/}dc"):
        champ = lambda nom: [e.text or "" for e in dc.findall(f"dc:{nom}", NS)]  # noqa: E731
        isbns = [m.replace("-", "") for i in champ("identifier") for m in re.findall(r"ISBN ([\d-]{10,17}X?)", i)]
        titre = (champ("title") or [""])[0].split(" / ")[0].strip()
        editeur = re.sub(r"\s*\(.*\)$", "", (champ("publisher") or [""])[0]).strip()
        notices.append({"titre": titre, "isbns": isbns, "editeur": editeur, "annee": (champ("date") or [""])[0][:4]})
    return notices


def chercher_bnf(titre: str, auteur: str, client: httpx.Client) -> list[dict]:
    requete = f'bib.title all "{_mots(titre)}"'
    nom = _mots(auteur).split(" ")[-1] if auteur.strip() else ""
    if nom:
        requete += f' and bib.author all "{nom}"'
    r = client.get(SRU, params={"version": "1.2", "operation": "searchRetrieve", "recordSchema": "dublincore",
                                "maximumRecords": "8", "query": requete})
    r.raise_for_status()
    return [n for n in lire_notices(r.text) if n["isbns"]]


def _image(client: httpx.Client, url: str) -> bytes | None:
    # Open Library répond parfois 502 ou expire, puis sert l'image au second essai.
    for essai in range(2):
        try:
            r = client.get(url, follow_redirects=True)
        except httpx.HTTPError:
            continue
        if r.status_code < 500:
            break
    else:
        return None
    if r.status_code != 200 or not r.headers.get("content-type", "").startswith("image/") or len(r.content) < TAILLE_MIN:
        return None
    if hashlib.sha256(r.content).hexdigest() == GOOGLE_SANS_IMAGE:
        return None
    return r.content


def chercher_couverture(isbns: list[str], client: httpx.Client) -> tuple[str, bytes] | None:
    """La première couverture trouvée, avec l'ISBN de l'édition qu'elle montre."""
    for isbn in isbns:
        image = _image(client, f"https://covers.openlibrary.org/b/isbn/{isbn}-L.jpg?default=false")
        if image:
            return isbn, image
    for isbn in isbns:
        image = _image(client, f"https://books.google.com/books/content?vid=ISBN{isbn}&printsec=frontcover&img=1&zoom=1")
        if image:
            return isbn, image
    return None


def completer(titre: str, auteur: str, dossier: Path, nom_fichier: str) -> dict:
    """Infos de la BnF et couverture enregistrée dans `dossier`. Vide si les registres ne répondent pas."""
    try:
        with httpx.Client(headers=ENTETES, timeout=12) as client:
            notices = chercher_bnf(titre, auteur, client)
            if not notices:
                return {}
            isbns = list(dict.fromkeys(i for n in notices for i in n["isbns"]))
            trouve = chercher_couverture(isbns, client)
    except httpx.HTTPError:
        return {}
    isbn = trouve[0] if trouve else isbns[0]
    notice = next(n for n in notices if isbn in n["isbns"])
    infos = {"isbn": isbn, "editeur": notice["editeur"], "annee": notice["annee"]}
    if trouve:
        dossier.mkdir(parents=True, exist_ok=True)
        (dossier / nom_fichier).write_bytes(trouve[1])
        infos["couverture"] = nom_fichier
    return infos
