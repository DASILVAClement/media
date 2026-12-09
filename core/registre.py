"""Registres de livres : tous les livres, payants compris, mais sans leur texte.

- La BnF (catalogue général, API SRU, sans clé) donne les éditions françaises, en UNIMARC : titre, auteurs,
  traducteurs, éditeur, année, pages, collection, résumé de l'éditeur, sujets.
- Les couvertures viennent d'Open Library puis de Google Books, cherchées par ISBN.
Google Books bloque son API au serveur (403, testé le 2026-12-09) ; seule son adresse d'image répond.
"""
import hashlib
import re
import time
import unicodedata
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

ENTETES = {"User-Agent": "Media (application personnelle de lecture)"}
SRU = "https://catalogue.bnf.fr/api/SRU"
MXC = "{info:lc/xmlns/marcxchange-v2}"
# Livres imprimés en français, avec un ISBN : écarte les périodiques, les notices anciennes et les traductions
# étrangères, qui noient les résultats (« germinal » ramène sinon les décrets de l'an VIII).
FILTRE = ' and bib.doctype any "a" and bib.language any "fre" and bib.isbn any "2* 978* 979*"'
# Google répond 200 avec cette image « pas de couverture » quand il n'a rien : on la reconnaît à son empreinte.
GOOGLE_SANS_IMAGE = "a9af512c1e52ed9cafd06b8f212bf13940976703ee3a38573df558e28ce31a21"
TAILLE_MIN = 2000
ROLES = {"730": "Traduction", "080": "Préface", "205": "Collaboration", "440": "Illustrations", "340": "Édition"}
ABSENCE_VALABLE = 30 * 86400


def _mots(texte: str) -> str:
    return " ".join(re.findall(r"[^\W_]+", texte))


def normaliser(texte: str) -> str:
    """Pour comparer des titres et des noms : minuscules, sans accents ni ponctuation."""
    sans_accents = unicodedata.normalize("NFKD", texte.replace("&", " et ")).encode("ascii", "ignore").decode()
    return " ".join(re.findall(r"[a-z0-9]+", sans_accents.lower()))


def _propre(texte: str) -> str:
    # La BnF entoure les articles ignorés au tri de caractères de contrôle (U+0098, U+009C).
    return re.sub(r"[\x98\x9c]", "", texte).strip()


def _champs(record: ET.Element) -> dict[str, list[list[tuple[str, str]]]]:
    champs: dict[str, list[list[tuple[str, str]]]] = {}
    for champ in record.iter(f"{MXC}datafield"):
        sous = [(s.get("code", ""), _propre(s.text or "")) for s in champ.iter(f"{MXC}subfield")]
        champs.setdefault(champ.get("tag", ""), []).append(sous)
    return champs


def _premier(champs: dict, tags: tuple[str, ...], code: str) -> str:
    for tag in tags:
        for sous in champs.get(tag, []):
            for c, v in sous:
                if c == code and v:
                    return v
    return ""


def _personne(sous: list[tuple[str, str]]) -> str:
    d = dict(sous)
    return " ".join(p for p in (d.get("b", ""), d.get("a", "")) if p)


def lire_notice(record: ET.Element) -> dict:
    """Une notice UNIMARC de la BnF, réduite à ce que l'app affiche."""
    c = _champs(record)
    isbns = []
    for sous in c.get("010", []):
        for code, v in sous:
            chiffres = v.replace("-", "").replace(" ", "").upper()
            if code == "a" and re.fullmatch(r"\d{9}[\dX]|\d{13}", chiffres):
                isbns.append(chiffres)
    auteurs, contributeurs = [], []
    for tag in ("700", "701", "702"):
        for sous in c.get(tag, []):
            nom = _personne(sous)
            role = dict(sous).get("4", "070")
            if not nom:
                continue
            if tag != "702" and role == "070":
                auteurs.append(nom)
            elif role in ROLES:
                contributeurs.append({"nom": nom, "role": ROLES[role]})
    pages = re.search(r"(\d+)\s*p\.", _premier(c, ("215",), "a"))
    annee = re.search(r"\d{4}", _premier(c, ("214", "210"), "d"))
    sujets = list(dict.fromkeys(v for sous in c.get("606", []) for code, v in sous if code == "a" and v))
    return {
        "ark": record.get("id", ""),
        "titre": _premier(c, ("200",), "a"),
        "sous_titre": _premier(c, ("200",), "e"),
        "auteur": auteurs[0] if auteurs else "",
        "auteurs": auteurs,
        "contributeurs": contributeurs,
        "editeur": re.sub(r"\s*\(.*\)$", "", _premier(c, ("214", "210"), "c")).strip(),
        "annee": annee.group(0) if annee else "",
        "pages": int(pages.group(1)) if pages else None,
        "collection": _premier(c, ("225",), "a"),
        "resume": "\n\n".join(v for sous in c.get("330", []) for code, v in sous if code == "a" and v),
        "sujets": sujets[:8],
        "isbns": isbns,
    }


def lire_notices(xml: str) -> list[dict]:
    return [lire_notice(r) for r in ET.fromstring(xml).iter(f"{MXC}record")]


def _sru(client: httpx.Client, requete: str, nombre: int) -> list[dict]:
    r = client.get(SRU, params={"version": "1.2", "operation": "searchRetrieve", "recordSchema": "unimarcxchange",
                                "maximumRecords": str(nombre), "query": requete})
    r.raise_for_status()
    return [n for n in lire_notices(r.text) if n["isbns"] and n["titre"]]


def chercher_bnf(titre: str, auteur: str, client: httpx.Client) -> list[dict]:
    """Les éditions d'un livre précis (titre et auteur connus)."""
    requete = f'bib.title all "{_mots(titre)}"'
    nom = _mots(auteur).split(" ")[-1] if auteur.strip() else ""
    if nom:
        requete += f' and bib.author all "{nom}"'
    return _sru(client, requete + FILTRE, 12)


def cle_oeuvre(titre: str, auteur: str) -> str:
    # « Germinal (1885) » chez Hatier est le même livre que « Germinal ».
    nom = normaliser(auteur).split(" ")[-1:] if auteur else []
    return normaliser(re.sub(r"\s*\([^)]*\)", "", titre)) + "|" + "".join(nom)


def rechercher_bnf(texte: str, client: httpx.Client) -> list[dict]:
    """Les livres qui répondent à une recherche libre, une entrée par œuvre (ses éditions regroupées).

    Deux requêtes en parallèle : la phrase dans le titre (précise, trouve « De zéro à un » que les mots courants
    noient) et tous les mots n'importe où (pour « hooked eyal »). Le catalogue ne trie pas par pertinence : on
    garde les notices dont le titre et les auteurs contiennent tous les mots, puis on classe nous-mêmes.
    """
    mots = _mots(texte)
    with ThreadPoolExecutor(2) as pool:
        phrase = pool.submit(_sru, client, f'bib.title adj "{mots}"' + FILTRE, 50)
        partout = pool.submit(_sru, client, f'bib.anywhere all "{mots}"' + FILTRE, 50)
        notices = phrase.result() + partout.result()
    cherches = set(normaliser(texte).split())
    oeuvres: dict[str, dict] = {}
    for n in notices:
        vus = set(normaliser(" ".join([n["titre"], n["sous_titre"], *n["auteurs"]])).split())
        if not cherches <= vus:
            continue
        cle = cle_oeuvre(n["titre"], n["auteur"])
        oeuvre = oeuvres.setdefault(cle, {"cle": cle, "editions": []})
        if n["ark"] not in {e["ark"] for e in oeuvre["editions"]}:
            oeuvre["editions"].append(n)
    # Des éditions n'ont pas de notice d'auteur : on les range avec l'œuvre du même titre qui a le plus d'éditions.
    for cle in [c for c in oeuvres if c.endswith("|")]:
        voisines = [o for c, o in oeuvres.items() if c != cle and c.split("|")[0] == cle[:-1]]
        if voisines:
            max(voisines, key=lambda o: len(o["editions"]))["editions"] += oeuvres.pop(cle)["editions"]
    requete = normaliser(texte)

    def rang(o: dict) -> tuple:
        titre = normaliser(o["editions"][0]["titre"])
        auteur = normaliser(o["editions"][0]["auteur"])
        return (titre != requete, not titre.startswith(requete), requete not in auteur, -len(o["editions"]))

    return [resumer(o["cle"], o["editions"]) for o in sorted(oeuvres.values(), key=rang)]


def resumer(cle: str, editions: list[dict]) -> dict:
    """L'œuvre montrée par son édition la plus complète (avec résumé, puis la plus récente)."""
    triees = sorted(editions, key=lambda e: (bool(e["resume"]), e["annee"]), reverse=True)
    choisie = dict(triees[0])
    for champ in ("resume", "sous_titre", "pages", "collection"):
        if not choisie[champ]:
            choisie[champ] = next((e[champ] for e in triees if e[champ]), choisie[champ])
    if not choisie["sujets"]:
        choisie["sujets"] = next((e["sujets"] for e in triees if e["sujets"]), [])
    choisie["isbns"] = list(dict.fromkeys(i for e in triees for i in e["isbns"]))
    choisie["editions"] = len(triees)
    choisie["cle"] = cle
    return choisie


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


def couverture_en_cache(isbns: list[str], dossier: Path) -> Path | None:
    """Couverture d'un résultat de recherche, gardée sur disque ; une absence aussi, pour 30 jours."""
    dossier.mkdir(parents=True, exist_ok=True)
    cle = hashlib.sha1(",".join(isbns).encode()).hexdigest()[:16]
    image, absence = dossier / f"{cle}.jpg", dossier / f"{cle}.absente"
    if image.is_file():
        return image
    if absence.is_file() and time.time() - absence.stat().st_mtime < ABSENCE_VALABLE:
        return None
    try:
        with httpx.Client(headers=ENTETES, timeout=10) as client:
            trouve = chercher_couverture(isbns, client)
    except httpx.HTTPError:
        return None
    if not trouve:
        absence.touch()
        return None
    image.write_bytes(trouve[1])
    return image


def completer(titre: str, auteur: str, dossier: Path, nom_fichier: str) -> dict:
    """Infos de la BnF et couverture enregistrée dans `dossier`. Vide si les registres ne répondent pas."""
    try:
        with httpx.Client(headers=ENTETES, timeout=12) as client:
            notices = chercher_bnf(titre, auteur, client)
            if not notices:
                return {}
            isbns = list(dict.fromkeys(i for n in notices for i in n["isbns"]))
            trouve = chercher_couverture(isbns[:10], client)
    except httpx.HTTPError:
        return {}
    isbn = trouve[0] if trouve else isbns[0]
    edition = next(n for n in notices if isbn in n["isbns"])
    # Le résumé et les sujets manquent souvent à une édition : on les prend à une autre édition du même livre.
    cle = cle_oeuvre(edition["titre"], edition["auteur"])
    oeuvre = resumer(cle, [edition] + [n for n in notices if n is not edition and cle_oeuvre(n["titre"], n["auteur"]) == cle])
    infos = {k: edition[k] for k in ("ark", "editeur", "annee", "pages", "collection", "contributeurs")}
    infos.update(isbn=isbn, sous_titre=oeuvre["sous_titre"], resume=oeuvre["resume"], sujets=oeuvre["sujets"])
    if trouve:
        dossier.mkdir(parents=True, exist_ok=True)
        (dossier / nom_fichier).write_bytes(trouve[1])
        infos["couverture"] = nom_fichier
    return infos
