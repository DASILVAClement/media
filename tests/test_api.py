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
