"""API de Media. Un seul utilisateur ; l'accès est protégé en amont par oauth2-proxy (voir deploy/)."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from pydantic import BaseModel, Field

from core import registre
from core.db import (
    COUVERTURES,
    ajouter_fiche,
    connexion,
    enregistrer_registre,
    lire_livre,
    ecrire_reglages,
    initialiser,
    lire_reglages,
    lister_livres,
    retirer_livre,
)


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
        livre_id = ajouter_fiche(conn, titre, auteur)
    if livre_id is None:
        raise HTTPException(409, "Déjà dans la bibliothèque")
    completer_depuis_registres(livre_id, titre, auteur)
    return {"id": livre_id}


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
