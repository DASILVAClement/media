"""Recherche : la BnF trouve tous les livres, les sources libres disent lesquels se lisent gratuitement."""
import sqlite3
from concurrent.futures import ThreadPoolExecutor

import httpx

from core import db, registre
from core.registre import cle_oeuvre, normaliser
from core.sources import NOMS, ORDRE, ebooksgratuits, gutenberg, wikisource

ISBNS_MONTRES = 6


def _avec_client(fonction, texte: str):
    # Un client par fil : chaque source a ses propres connexions.
    with httpx.Client(headers=registre.ENTETES, timeout=15, follow_redirects=True) as client:
        return fonction(texte, client)


def _titre_court(titre: str) -> str:
    # Gutenberg colle le sous-titre au titre (« Le rouge et le noir: chronique du XIXe siècle »).
    return normaliser(titre.split(":")[0].split(";")[0])


def correspond(libre: dict, titre: str, auteur: str) -> bool:
    if _titre_court(libre["titre"]) != _titre_court(titre):
        return False
    nom = normaliser(auteur).split()[-1:]
    if not nom:
        return False
    if libre["source"] == "wikisource":
        return nom[0] in normaliser(libre.get("indices", "")).split()
    return nom[0] in normaliser(libre["auteur"]).split()


def _libres_tries(libres: list[dict]) -> list[dict]:
    uniques = {(l["source"], l["source_id"]): l for l in libres}.values()
    return [{"source": l["source"], "source_id": l["source_id"], "nom": NOMS[l["source"]]}
            for l in sorted(uniques, key=lambda l: ORDRE.index(l["source"]))]


def libres_du_livre(libres: list[dict], titre: str, auteur: str) -> list[dict]:
    return _libres_tries([l for l in libres if correspond(l, titre, auteur)])


def chercher_libres(texte: str, conn: sqlite3.Connection) -> list[dict]:
    """Ce que les trois sources libres trouvent pour ce texte ; une source qui ne répond pas est ignorée."""
    gutenberg.rafraichir_en_fond(db.connecter)
    libres = gutenberg.chercher(texte, conn)
    with ThreadPoolExecutor(2) as pool:
        for tache in [pool.submit(_avec_client, ebooksgratuits.chercher, texte),
                      pool.submit(_avec_client, wikisource.chercher, texte)]:
            # Une source en panne ne doit jamais faire échouer la recherche : réponses imprévues comprises (Wikisource
            # a répondu sans « query » le 2026-12-09, Ebooks libres et gratuits une erreur PHP au milieu du XML).
            try:
                libres += tache.result()
            except Exception:
                pass
    return libres


def rechercher(texte: str, conn: sqlite3.Connection) -> dict:
    with ThreadPoolExecutor(1) as pool:
        bnf = pool.submit(_avec_client, registre.rechercher_bnf, texte)
        libres = chercher_libres(texte, conn)
        try:
            oeuvres, bnf_ok = bnf.result(), True
        except Exception:
            oeuvres, bnf_ok = [], False

    restants = list(libres)
    resultats = []
    for o in oeuvres:
        trouves = [l for l in libres if correspond(l, o["titre"], o["auteur"])]
        restants = [l for l in restants if l not in trouves]
        resultats.append({
            **{k: o[k] for k in ("cle", "titre", "sous_titre", "auteur", "annee", "editeur", "pages", "collection",
                                 "resume", "sujets", "contributeurs", "editions")},
            "isbns": o["isbns"][:ISBNS_MONTRES],
            "libres": _libres_tries(trouves),
        })

    # Les livres libres que la BnF n'a pas ramenés (souvent des classiques noyés sous leurs éditions) : à la suite,
    # s'ils contiennent tous les mots cherchés. Wikisource ramène aussi des pages qui ne font que citer le texte.
    cherches = set(normaliser(texte).split())
    seuls: dict[str, dict] = {}
    for l in restants:
        if not cherches <= set(normaliser(f"{l['titre']} {l['auteur']}").split()):
            continue
        cle = cle_oeuvre(l["titre"].split(":")[0], l["auteur"])
        seuls.setdefault(cle, {"cle": cle, "titre": l["titre"].split(":")[0].strip(), "auteur": l["auteur"],
                                "sous_titre": "", "annee": "", "editeur": "", "pages": None, "collection": "",
                                "resume": "", "sujets": [], "contributeurs": [], "editions": 0, "isbns": [],
                                "libres": []})["libres"].append(l)
    for r in seuls.values():
        r["libres"] = _libres_tries(r["libres"])
        if not r["auteur"]:
            r["auteur"] = next((l["auteur"] for l in restants if l["auteur"] and _titre_court(l["titre"]) == _titre_court(r["titre"])), "")
    return {"resultats": resultats + list(seuls.values()), "bnf": bnf_ok}
