import importlib

from fastapi.testclient import TestClient


def test_squelette(tmp_path, monkeypatch):
    monkeypatch.setenv("MEDIA_DB", str(tmp_path / "api.db"))
    from core import db
    importlib.reload(db)
    from api import main
    importlib.reload(main)
    with TestClient(main.app) as client:
        assert client.get("/api/etat").json() == {"livres": 0}
        assert client.get("/api/reglages").json()["taille"] == 100
        reglages = client.put("/api/reglages", json={"taille": 120, "inconnu": 1}).json()
        assert reglages["taille"] == 120 and "inconnu" not in reglages
        assert client.get("/api/nexiste").status_code == 404


def test_fiches_sans_ebook(tmp_path, monkeypatch):
    monkeypatch.setenv("MEDIA_DB", str(tmp_path / "api.db"))
    from core import db
    importlib.reload(db)
    from api import main
    importlib.reload(main)
    # Pas de réseau en test : les registres répondent par une édition et une fausse couverture.
    def faux_registre(titre, auteur, dossier, nom):
        dossier.mkdir(parents=True, exist_ok=True)
        (dossier / nom).write_bytes(b"jpeg")
        return {"isbn": "9782212569957", "editeur": "Eyrolles", "annee": "2018", "couverture": nom}
    monkeypatch.setattr(main.registre, "completer", faux_registre)
    with TestClient(main.app) as client:
        r = client.post("/api/livres", json={"titre": " Hooked ", "auteur": "Nir Eyal"})
        assert r.status_code == 201
        assert client.post("/api/livres", json={"titre": "hooked", "auteur": "nir eyal"}).status_code == 409
        assert client.post("/api/livres", json={"titre": "  "}).status_code == 422
        livres = client.get("/api/livres?statut=a_lire").json()
        assert [(l["titre"], l["statut"], l["ebook"]) for l in livres] == [("Hooked", "a_lire", False)]
        assert client.get("/api/livres?statut=lu").json() == []
        assert client.get("/api/livres?statut=nimporte").status_code == 422
        assert livres[0]["isbn"] == "9782212569957" and livres[0]["a_couverture"]
        assert client.get(f"/api/livres/{r.json()['id']}/couverture").content == b"jpeg"
        assert client.delete(f"/api/livres/{r.json()['id']}").status_code == 204
        assert not (tmp_path / "couvertures" / f"{r.json()['id']}.jpg").exists()
        assert client.delete(f"/api/livres/{r.json()['id']}").status_code == 404


def test_migration_ebook_facultatif(tmp_path):
    from core import db
    conn = db.connecter(tmp_path / "ancienne.db")
    conn.executescript(
        "CREATE TABLE livres (id INTEGER PRIMARY KEY, titre TEXT NOT NULL, auteur TEXT NOT NULL DEFAULT '',"
        " langue TEXT NOT NULL DEFAULT 'fr', source TEXT NOT NULL, source_id TEXT NOT NULL, fichier TEXT NOT NULL,"
        " couverture TEXT, taille INTEGER NOT NULL DEFAULT 0, statut TEXT NOT NULL DEFAULT 'a_lire',"
        " progression REAL NOT NULL DEFAULT 0, position TEXT, lu_le TEXT, fini_le TEXT,"
        " ajoute_le TEXT NOT NULL DEFAULT (datetime('now')), UNIQUE (source, source_id));"
        "INSERT INTO livres (titre, source, source_id, fichier) VALUES ('Germinal', 'wikisource', 'Germinal', 'x.epub');"
    )
    db.initialiser(conn)
    db.initialiser(conn)
    assert [l["titre"] for l in db.lister_livres(conn)] == ["Germinal"]
    assert db.ajouter_fiche(conn, "Lean Startup", "Eric Ries")
    conn.close()


NOTICE_BNF = """<?xml version="1.0" encoding="UTF-8"?><srw:searchRetrieveResponse xmlns:srw="http://www.loc.gov/zing/srw/">
<srw:records><srw:record><srw:recordData>
<oai_dc:dc xmlns:oai_dc="http://www.openarchives.org/OAI/2.0/oai_dc/" xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:title>Hooked : comment créer un produit ou un service addictif / Nir Eyal ; traduit par P.-M. Deschamps</dc:title>
<dc:publisher>Eyrolles (Paris)</dc:publisher><dc:date>2018</dc:date>
<dc:identifier>http://catalogue.bnf.fr/ark:/12148/cb455333366</dc:identifier>
<dc:identifier>ISBN 978-2-212-56995-7</dc:identifier>
</oai_dc:dc></srw:recordData></srw:record></srw:records></srw:searchRetrieveResponse>"""


def test_lecture_notice_bnf():
    from core.registre import lire_notices
    assert lire_notices(NOTICE_BNF) == [{
        "titre": "Hooked : comment créer un produit ou un service addictif",
        "isbns": ["9782212569957"], "editeur": "Eyrolles", "annee": "2018",
    }]
