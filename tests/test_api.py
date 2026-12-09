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
    with TestClient(main.app) as client:
        r = client.post("/api/livres", json={"titre": " Hooked ", "auteur": "Nir Eyal"})
        assert r.status_code == 201
        assert client.post("/api/livres", json={"titre": "hooked", "auteur": "nir eyal"}).status_code == 409
        assert client.post("/api/livres", json={"titre": "  "}).status_code == 422
        livres = client.get("/api/livres?statut=a_lire").json()
        assert [(l["titre"], l["statut"], l["ebook"]) for l in livres] == [("Hooked", "a_lire", False)]
        assert client.get("/api/livres?statut=lu").json() == []
        assert client.get("/api/livres?statut=nimporte").status_code == 422
        assert client.delete(f"/api/livres/{r.json()['id']}").status_code == 204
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
