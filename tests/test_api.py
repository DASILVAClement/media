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


def _app(tmp_path, monkeypatch):
    monkeypatch.setenv("MEDIA_DB", str(tmp_path / "api.db"))
    from core import db
    importlib.reload(db)
    from api import main
    importlib.reload(main)
    return main


def test_fiche_statut_et_ebook(tmp_path, monkeypatch):
    main = _app(tmp_path, monkeypatch)
    monkeypatch.setattr(main.registre, "completer", lambda *a: {
        "isbn": "9782212569957", "resume": "Un résumé.", "sujets": ["Marketing"], "pages": 230,
        "contributeurs": [{"nom": "Pascale-Marie Deschamps", "role": "Traduction"}]})
    monkeypatch.setattr(main.MODULES["gutenberg"], "telecharger", lambda i, c: b"PK\x03\x04epub")
    with TestClient(main.app) as client:
        hooked = client.post("/api/livres", json={"titre": "Hooked", "auteur": "Nir Eyal"}).json()["id"]
        fiche = client.get(f"/api/livres/{hooked}").json()
        assert fiche["resume"] == "Un résumé." and fiche["sujets"] == ["Marketing"] and fiche["pages"] == 230
        assert fiche["contributeurs"][0]["role"] == "Traduction" and not fiche["ebook"]
        assert client.patch(f"/api/livres/{hooked}", json={"statut": "lu"}).json()["fini_le"]
        assert client.patch(f"/api/livres/{hooked}", json={"statut": "a_lire"}).json()["fini_le"] is None
        assert client.patch(f"/api/livres/{hooked}", json={"statut": "x"}).status_code == 422
        assert client.get("/api/livres/999").status_code == 404

        # Un livre libre ajouté depuis la recherche arrive avec son ebook ; le même ebook ne s'ajoute pas deux fois.
        germinal = client.post("/api/livres", json={"titre": "Germinal", "auteur": "Émile Zola", "source": "gutenberg",
                                                    "source_id": "5711"})
        assert germinal.status_code == 201
        fiche = client.get(f"/api/livres/{germinal.json()['id']}").json()
        assert fiche["ebook"] and fiche["source_nom"] == "Project Gutenberg" and fiche["taille"] == 8
        assert (tmp_path / "livres" / f"{fiche['id']}.epub").read_bytes() == b"PK\x03\x04epub"
        assert client.post("/api/livres", json={"titre": "Germinal", "auteur": "Émile Zola", "source": "gutenberg",
                                                "source_id": "5711"}).status_code == 409
        assert client.post("/api/livres", json={"titre": "X", "source": "fnac", "source_id": "1"}).status_code == 422

        # Une fiche sans ebook reçoit celui d'une source libre.
        r = client.post(f"/api/livres/{hooked}/ebook", json={"source": "gutenberg", "source_id": "1"})
        assert r.status_code == 200 and r.json()["ebook"]
        assert client.post(f"/api/livres/{hooked}/ebook", json={"source": "gutenberg", "source_id": "2"}).status_code == 409
        client.delete(f"/api/livres/{hooked}")
        assert not (tmp_path / "livres" / f"{hooked}.epub").exists()


def test_recherche(tmp_path, monkeypatch):
    main = _app(tmp_path, monkeypatch)
    from core import recherche
    monkeypatch.setattr(recherche.gutenberg, "rafraichir_en_fond", lambda connecter: None)
    monkeypatch.setattr(recherche.registre, "rechercher_bnf", lambda texte, client: [{
        "cle": "germinal|zola", "titre": "Germinal", "sous_titre": "", "auteur": "Émile Zola", "annee": "2020",
        "editeur": "Folio", "pages": 600, "collection": "Folio classique", "resume": "", "sujets": [],
        "contributeurs": [], "editions": 40, "isbns": ["9782070411184"]}])
    monkeypatch.setattr(recherche.ebooksgratuits, "chercher", lambda texte, client: [
        {"source": "ebooksgratuits", "source_id": "667", "titre": "Germinal", "auteur": "Emile Zola"},
        {"source": "ebooksgratuits", "source_id": "9", "titre": "La Terre", "auteur": "Emile Zola"}])
    monkeypatch.setattr(recherche.wikisource, "chercher", lambda texte, client: [
        {"source": "wikisource", "source_id": "Germinal", "titre": "Germinal", "auteur": "",
         "indices": "Romans d’Émile Zola ; Romans français"},
        {"source": "wikisource", "source_id": "Germinal (Brest)", "titre": "Germinal (Brest)", "auteur": "", "indices": ""}])
    with TestClient(main.app) as client:
        with main.connexion() as conn:
            conn.execute("INSERT INTO catalogue_gutenberg VALUES (5711, 'Germinal', 'Émile Zola', 'germinal zola emile 1840 1902')")
        resultats = client.get("/api/recherche?q=germinal").json()
        assert resultats["bnf"]
        germinal, brest = resultats["resultats"]
        assert [l["source"] for l in germinal["libres"]] == ["ebooksgratuits", "wikisource", "gutenberg"]
        assert germinal["livre_id"] is None
        # La page Wikisource qui n'est pas l'œuvre de la BnF reste un résultat à part, sans auteur inventé.
        assert brest["titre"] == "Germinal (Brest)" and brest["libres"][0]["source"] == "wikisource"
        assert client.get("/api/recherche?q=g").status_code == 422


def test_lecture_unimarc():
    from core.registre import lire_notices
    xml = """<srw:searchRetrieveResponse xmlns:srw="http://www.loc.gov/zing/srw/"><srw:records><srw:record><srw:recordData>
<mxc:record xmlns:mxc="info:lc/xmlns/marcxchange-v2" id="ark:/12148/cb455333366">
<mxc:datafield tag="010"><mxc:subfield code="a">978-2-212-56995-7</mxc:subfield><mxc:subfield code="b">br.</mxc:subfield></mxc:datafield>
<mxc:datafield tag="200"><mxc:subfield code="a">Hooked</mxc:subfield><mxc:subfield code="e">comment créer un produit addictif</mxc:subfield></mxc:datafield>
<mxc:datafield tag="214"><mxc:subfield code="c">Eyrolles</mxc:subfield><mxc:subfield code="d">DL 2018</mxc:subfield></mxc:datafield>
<mxc:datafield tag="215"><mxc:subfield code="a">1 vol. (XIII-230 p.)</mxc:subfield></mxc:datafield>
<mxc:datafield tag="330"><mxc:subfield code="a">Pourquoi certains produits captent-ils notre attention ?</mxc:subfield></mxc:datafield>
<mxc:datafield tag="606"><mxc:subfield code="a">Marketing comportemental</mxc:subfield></mxc:datafield>
<mxc:datafield tag="700"><mxc:subfield code="a">Eyal</mxc:subfield><mxc:subfield code="b">Nir</mxc:subfield><mxc:subfield code="4">070</mxc:subfield></mxc:datafield>
<mxc:datafield tag="702"><mxc:subfield code="a">Deschamps</mxc:subfield><mxc:subfield code="b">Pascale-Marie</mxc:subfield><mxc:subfield code="4">730</mxc:subfield></mxc:datafield>
</mxc:record></srw:recordData></srw:record></srw:records></srw:searchRetrieveResponse>"""
    (n,) = lire_notices(xml)
    assert (n["titre"], n["sous_titre"], n["auteur"], n["editeur"], n["annee"], n["pages"]) == (
        "Hooked", "comment créer un produit addictif", "Nir Eyal", "Eyrolles", "2018", 230)
    assert n["isbns"] == ["9782212569957"] and n["sujets"] == ["Marketing comportemental"]
    assert n["contributeurs"] == [{"nom": "Pascale-Marie Deschamps", "role": "Traduction"}]
    assert n["resume"].startswith("Pourquoi") and n["ark"] == "ark:/12148/cb455333366"
