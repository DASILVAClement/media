"""API de Media. Un seul utilisateur ; l'accès est protégé en amont par oauth2-proxy (voir deploy/)."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from core.db import connexion, ecrire_reglages, initialiser, lire_reglages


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
