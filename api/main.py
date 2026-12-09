"""API de Media. Un seul utilisateur ; l'accès est protégé en amont par oauth2-proxy (voir deploy/)."""
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from core import recherche, registre
from core.db import (
    CACHE_COUVERTURES,
    COUVERTURES,
    EBOOKS,
    ajouter_fiche,
    attacher_ebook,
    changer_statut,
    connexion,
    ebook_deja_la,
    ecrire_reglages,
    enregistrer_registre,
    initialiser,
    lire_livre,
    lire_reglages,
    lister_livres,
    retirer_livre,
    trouver_livre,
)
from core.sources import MODULES, NOMS


@asynccontextmanager
async def demarrage(_app: FastAPI):
    with connexion() as conn:
        initialiser(conn)
    yield


app = FastAPI(title="Media", docs_url="/api/docs", openapi_url="/api/openapi.json", lifespan=demarrage)


@app.get("/api/etat")
def etat():
    with connexion() as conn:
        livres = conn.execute("SELECT count(*) FROM livres").fetchone()[0]
    return {"livres": livres}


@app.get("/api/reglages")
def reglages():
    with connexion() as conn:
        return lire_reglages(conn)


@app.put("/api/reglages")
def modifier_reglages(valeurs: dict):
    with connexion() as conn:
        ecrire_reglages(conn, valeurs)
        return lire_reglages(conn)


STATUTS = {"a_lire", "en_cours", "lu"}


class NouvelleFiche(BaseModel):
    titre: str = Field(min_length=1, max_length=300)
    auteur: str = Field(default="", max_length=300)
    # Un livre libre trouvé par la recherche : son ebook est téléchargé à l'ajout.
    source: str | None = None
    source_id: str | None = Field(default=None, max_length=300)


class Ebook(BaseModel):
    source: str
    source_id: str = Field(min_length=1, max_length=300)


class Statut(BaseModel):
    statut: str


@app.get("/api/recherche")
def rechercher(q: str = Query(min_length=2, max_length=200)):
    with connexion() as conn:
        resultats = recherche.rechercher(q, conn)
        bibliotheque = {registre.cle_oeuvre(l["titre"], l["auteur"]): l["id"] for l in lister_livres(conn)}
    for r in resultats["resultats"]:
        r["livre_id"] = bibliotheque.get(r["cle"])
    return resultats


@app.get("/api/couvertures")
def couverture_de_recherche(isbn: list[str] = Query()):
    isbns = [i for i in isbn if i.isalnum() and len(i) in (10, 13)][:6]
    fichier = registre.couverture_en_cache(isbns, CACHE_COUVERTURES) if isbns else None
    if not fichier:
        raise HTTPException(404, "Pas de couverture")
    return FileResponse(fichier, media_type="image/jpeg", headers={"Cache-Control": "max-age=604800"})


@app.get("/api/livres")
def livres(statut: str | None = None):
    if statut is not None and statut not in STATUTS:
        raise HTTPException(422, "Statut inconnu")
    with connexion() as conn:
        return lister_livres(conn, statut)


@app.post("/api/livres", status_code=201)
def ajouter_livre(fiche: NouvelleFiche):
    titre, auteur = fiche.titre.strip(), fiche.auteur.strip()
    if not titre:
        raise HTTPException(422, "Titre vide")
    with connexion() as conn:
        existant = trouver_livre(conn, titre, auteur)
    # Un livre déjà rangé sans ebook reçoit celui de la source libre.
    if existant and not (fiche.source and not existant["fichier"]):
        raise HTTPException(409, "Déjà dans la bibliothèque")
    epub = telecharger(fiche.source, fiche.source_id or "") if fiche.source else None
    with connexion() as conn:
        livre_id = existant["id"] if existant else ajouter_fiche(conn, titre, auteur)
        if epub:
            ranger_ebook(conn, livre_id, fiche.source, fiche.source_id, epub)
    if not existant:
        completer_depuis_registres(livre_id, titre, auteur)
    return {"id": livre_id}


def telecharger(source: str, source_id: str) -> bytes:
    if source not in MODULES or not source_id:
        raise HTTPException(422, "Source inconnue")
    with connexion() as conn:
        if ebook_deja_la(conn, source, source_id):
            raise HTTPException(409, "Cet ebook est déjà dans la bibliothèque")
    try:
        with httpx.Client(headers=registre.ENTETES, timeout=60, follow_redirects=True) as client:
            epub = MODULES[source].telecharger(source_id, client)
    except httpx.HTTPError:
        raise HTTPException(502, f"{NOMS[source]} ne répond pas")
    # Un EPUB est une archive zip : une page d'erreur servie en 200 se repère à son début.
    if not epub.startswith(b"PK"):
        raise HTTPException(502, f"{NOMS[source]} n'a pas envoyé d'EPUB")
    return epub


def ranger_ebook(conn, livre_id: int, source: str, source_id: str, epub: bytes) -> None:
    EBOOKS.mkdir(parents=True, exist_ok=True)
    nom = f"{livre_id}.epub"
    (EBOOKS / nom).write_bytes(epub)
    attacher_ebook(conn, livre_id, source, source_id, nom, len(epub))


def fiche_publique(livre: dict) -> dict:
    return {
        **{k: livre[k] for k in ("id", "titre", "auteur", "statut", "progression", "isbn", "editeur", "annee", "ark",
                                 "sous_titre", "resume", "pages", "collection", "sujets", "contributeurs", "ajoute_le",
                                 "fini_le", "source", "taille")},
        "source_nom": NOMS.get(livre["source"] or ""),
        "ebook": bool(livre["fichier"]),
        "a_couverture": bool(livre["couverture"]),
    }


@app.get("/api/livres/{livre_id}")
def livre(livre_id: int):
    with connexion() as conn:
        trouve = lire_livre(conn, livre_id)
    if not trouve:
        raise HTTPException(404, "Livre inconnu")
    return fiche_publique(trouve)


@app.patch("/api/livres/{livre_id}")
def modifier_livre(livre_id: int, corps: Statut):
    if corps.statut not in STATUTS:
        raise HTTPException(422, "Statut inconnu")
    with connexion() as conn:
        if not changer_statut(conn, livre_id, corps.statut):
            raise HTTPException(404, "Livre inconnu")
        return fiche_publique(lire_livre(conn, livre_id))


@app.get("/api/livres/{livre_id}/libres")
def ebooks_libres(livre_id: int):
    """Les sources libres qui ont ce livre, pour lui donner un ebook."""
    with connexion() as conn:
        trouve = lire_livre(conn, livre_id)
        if not trouve:
            raise HTTPException(404, "Livre inconnu")
        libres = recherche.chercher_libres(trouve["titre"], conn)
    return recherche.libres_du_livre(libres, trouve["titre"], trouve["auteur"])


@app.post("/api/livres/{livre_id}/ebook")
def ajouter_ebook(livre_id: int, corps: Ebook):
    with connexion() as conn:
        trouve = lire_livre(conn, livre_id)
    if not trouve:
        raise HTTPException(404, "Livre inconnu")
    if trouve["fichier"]:
        raise HTTPException(409, "Ce livre a déjà son ebook")
    epub = telecharger(corps.source, corps.source_id)
    with connexion() as conn:
        ranger_ebook(conn, livre_id, corps.source, corps.source_id, epub)
        return fiche_publique(lire_livre(conn, livre_id))


def completer_depuis_registres(livre_id: int, titre: str, auteur: str) -> dict:
    # Hors connexion à la base : les registres peuvent mettre quelques secondes à répondre.
    infos = registre.completer(titre, auteur, COUVERTURES, f"{livre_id}.jpg")
    with connexion() as conn:
        enregistrer_registre(conn, livre_id, infos)
    return infos


@app.post("/api/livres/{livre_id}/registre")
def rechercher_dans_registres(livre_id: int):
    with connexion() as conn:
        livre = lire_livre(conn, livre_id)
    if not livre:
        raise HTTPException(404, "Livre inconnu")
    return completer_depuis_registres(livre_id, livre["titre"], livre["auteur"])


@app.get("/api/livres/{livre_id}/couverture")
def couverture(livre_id: int):
    with connexion() as conn:
        livre = lire_livre(conn, livre_id)
    fichier = COUVERTURES / livre["couverture"] if livre and livre["couverture"] else None
    if not fichier or not fichier.is_file():
        raise HTTPException(404, "Pas de couverture")
    return FileResponse(fichier, headers={"Cache-Control": "max-age=86400"})


@app.delete("/api/livres/{livre_id}", status_code=204)
def supprimer_livre(livre_id: int):
    with connexion() as conn:
        livre = lire_livre(conn, livre_id)
        if not livre or not retirer_livre(conn, livre_id):
            raise HTTPException(404, "Livre inconnu")
    if livre["couverture"]:
        (COUVERTURES / livre["couverture"]).unlink(missing_ok=True)
    if livre["fichier"]:
        (EBOOKS / livre["fichier"]).unlink(missing_ok=True)


# L'app compilée est servie par la même API : un seul service à déployer. Chaque écran a sa propre adresse
# (/bibliotheque, /chercher…) : tout chemin qui n'est pas un fichier de l'app renvoie index.html.
DIST = Path(__file__).resolve().parent.parent / "app" / "dist"


@app.get("/{chemin:path}", include_in_schema=False)
def application(chemin: str):
    if chemin.startswith("api/"):
        raise HTTPException(404, "Route inconnue")
    racine = DIST.resolve()
    fichier = (racine / chemin).resolve()
    if chemin and fichier.is_file() and fichier.is_relative_to(racine):
        return FileResponse(fichier)
    index = racine / "index.html"
    if not index.is_file():
        raise HTTPException(404, "App non compilée : cd app && npm run build")
    return FileResponse(index, headers={"Cache-Control": "no-cache"})
