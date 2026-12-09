# STATUS — media

> Dernière mise à jour : 2026-12-09 (soir) · serveur (depuis le PC boulot)

## Le projet en 2 phrases
Une PWA pour lire sur l'iPhone des ebooks libres de droits (point de départ : la sélection gratuite de la Fnac, prise à
la source), puis peut-être des films. Sur le serveur, derrière la connexion Pocket ID comme Daily ; en ligne depuis le 2026-11-26 (`media.clementdasilva.fr`).

## État actuel
- ✅ Fait : cadrage (`docs/CADRAGE.md`), plan de la v1
  (`docs/PLANS/2026-11-26-v1-ebooks.md`), **étape 1 en ligne le 2026-11-26** sur `https://media.clementdasilva.fr` :
  API vide (`/api/etat`, `/api/reglages`), app avec les barres du haut et du bas (Lire, Bibliothèque, Chercher, Films
  grisé) et des écrans vides, derrière la connexion (GitHub à l'origine, Pocket ID depuis le 2026-12-09). Contrôles de l'extérieur verts (302, 401, 200, 200).
- 🔄 En cours : rien.
- ✅ Vu par Clément le 2026-11-26 (« c'est parfait ») ; Media est dans la rangée d'applis de l'Accueil du QG.
- ✅ **Charte « Collection » le 2026-12-09** (`docs/CHARTE.md`) : blanc, noir, orange `#ff4f12`, Archivo (titres
  étroits 800), logo définitif (trois dos de livres sur une étagère), appliqués à l'app et en ligne. Icône de l'Accueil
  du QG rafraîchie.
- ✅ **« À lire » sert de liste de livres à lire, le 2026-12-09** : un livre peut y être rangé sans ebook (payant,
  pas encore trouvé). Routes `GET/POST /api/livres`, `DELETE /api/livres/{id}` ; la Bibliothèque affiche les
  couvertures dessinées de la charte, un formulaire « Ajouter un titre à lire » et un mode « Modifier » pour retirer.
  8 livres ajoutés pour Clément (Phil Knight, Rework, Lean Startup, De zéro à un, Cialdini, Le complexe de la pieuvre,
  Hooked, Austin Kleon). Sauvegarde de la base d'avant la migration : `/tmp/media-avant-fiches.db`.
- ✅ **Registres de livres branchés le 2026-12-09** (`core/registre.py`) : à l'ajout, la BnF donne l'édition française
  (ISBN, éditeur, année), puis la couverture vient d'Open Library ou de Google Books par ISBN ; sinon la couverture
  dessinée. 5 des 8 livres ont leur vraie couverture ; Rework, De zéro à un et Le complexe de la pieuvre n'en ont
  dans aucun de ces registres. `POST /api/livres/{id}/registre` relance la recherche.
- ✅ **Fiche d'un livre et Chercher le 2026-12-09** (étape 2 du plan) :
  - `/livre/{id}` : couverture, titre et sous-titre, auteur, statut (À lire, En cours, Lu), résumé de l'éditeur,
    éditeur, année, pages, collection, traducteur, sujets, lien vers la notice BnF, retrait. Sans ebook, la fiche
    cherche les sources libres et propose « Ebook gratuit · source ». Les 8 livres ont été complétés (résumé pour 5).
  - Chercher (`GET /api/recherche`, `core/recherche.py`) : la BnF pour tous les livres en français (éditions
    regroupées par œuvre), plus Ebooks libres et gratuits, Wikisource et Gutenberg (`core/sources/`) pour marquer
    « Ebook gratuit ». Un résultat s'ouvre en fiche par-dessus la liste : « Ajouter avec l'ebook » (télécharge l'EPUB
    dans `data/livres/`) ou « Ajouter à À lire ». Couvertures des résultats en cache dans `data/cache/couvertures/`.
  - Sauvegarde de la base d'avant : `/tmp/media-avant-fiche-detail.db`.
- ⏭️ Prochaine étape : **étape 3 du plan, la liseuse** (foliate-js) : un bouton « Lire » sur la fiche d'un livre
  qui a son ebook. À vérifier par Clément sur l'iPhone : la nouvelle icône (supprimer et
  rajouter l'app à l'écran d'accueil si iOS garde l'ancienne).

## Décisions récentes et pourquoi
- 2026-12-09 : **Chercher interroge la BnF, pas seulement les sources libres** (accord de Clément) : on trouve
  n'importe quel livre, payant ou gratuit, et la même fiche sert à la bibliothèque et aux résultats. Les notices BnF
  passent en **UNIMARC** (le Dublin Core n'a pas le résumé). Le catalogue ne trie pas par pertinence : deux requêtes
  (phrase dans le titre, tous les mots partout), filtre « tous les mots dans titre et auteurs », classement maison.
- 2026-12-09 : **registres = BnF + Open Library + adresse d'image de Google Books**, sans clé. L'API Google Books
  répond 403 au serveur (IP bloquée) et son quota sans clé est épuisé partout. **Pas de clé Google** (décision de
  Clément) : son image par ISBN ne couvrait qu'1 livre français sur 8. Les trous gardent la couverture dessinée ;
  plus tard, au besoin, une photo de la couverture depuis la fiche du livre. La liste « À lire » vaut pour les livres papier comme pour les ebooks.
- 2026-12-09 : **les livres payants entrent dans Media comme fiches sans ebook**, dans « À lire » (demande de Clément :
  sa liste de livres à lire repérés sur la Fnac). `source`, `source_id` et `fichier` deviennent facultatifs (table
  refaite au démarrage, `core/db.py`). La recherche de l'étape 2 ne les trouvera pas : elle ne couvre que les sources
  libres. Quand une source libre a le livre, la fiche pourra recevoir son ebook.
- 2026-12-09 : **charte « Collection »** choisie par Clément parmi Velours (lie-de-vin, salle de cinéma), Collection
  et Encre (bleu nuit, suite du logo d'alors) : la plus éloignée de Daily et Patrimoine, lisible en plein jour, et ses
  couvertures dessinées remplacent celles des sources, souvent absentes. L'orange sert en aplat avec du texte noir ;
  le texte orange passe par `accent-ink` (contraste). Comparaison gardée dans `docs/charte/directions.html`.
- 2026-12-09 : **pour les films, plus tard**, regarder d'abord **dapple** (envoie un fichier vidéo sur la télé :
  Chromecast, DLNA, Apple TV, sans réencodage), **mrename** (renomme les séries en S01E01) et **castor** ; fiches dans
  `hq/outils/auto-heberge.md`. Rien à faire avant l'étape films.
- 2026-12-09 : **connexion par Pocket ID, plus par GitHub** (choix de Clément : un seul login pour toutes les apps et pour les proches). Client « Media » réservé au groupe `media`, créé par `qg/server/acces-public/pocket-id.sh` ; 90 jours de session. Les anciens fichiers sont en `/etc/oauth2-proxy/media.*.avant-pocket-id`.
- 2026-11-26 : livres pris aux sources libres (Gutenberg, Wikisource…), la Fnac seulement comme vitrine — pas d'API ni
  d'accès sans compte chez eux. Détail dans `docs/CADRAGE.md`.
- 2026-11-26 : construction hybride — ebooks faits maison, films plus tard par Jellyfin sur le Mac mini.
- 2026-11-26 : nom **Media** (préféré à Biblio, Médiathèque, Plot), logo provisoire « triangle lecture dans un anneau
  rouge » (remplacé le 2026-12-09).
- 2026-11-26 : la charte graphique est à refaire en entier — Clément trouve que l'app « copie juste le suivi » ;
  garder la base commune (connexion, barre du bas, fenêtres au centre) mais donner à Media sa propre identité.
- 2026-11-26 : ports **8030** (API) et **4183** (oauth2-proxy), libres ce jour-là.

## Accès & environnement
- Dossier : `~/dev/perso/dasilvaclement/media` sur le serveur ; dépôt `DASILVAClement/media` (privé).
- Secrets : `/etc/oauth2-proxy/media.env` (client Pocket ID), jamais dans le dépôt.
- Données : `data/media.db` et `data/livres/`, sous `/home` donc dans la sauvegarde restic nocturne.

## Pièges connus
- Disque du serveur limité (48 Go, 18 libres le 2026-11-26) : pas de films ici.
- `gutenberg.org` répondait 503 et Gutendex bloque le serveur (Cloudflare) le 2026-11-26 : passer par le miroir
  `gutenberg.pglaf.org`. La page Fnac répond 403 au serveur.
- Après `systemctl reload nginx`, attendre un peu avant de tester : le rechargement est asynchrone (l'installateur
  s'arrêtait sans message sur son premier contrôle, corrigé le 2026-11-26).
- Ebooks libres et gratuits plante (erreur PHP au milieu du XML) dès qu'un accent est dans la recherche : on leur
  envoie le texte sans accents. Une source en panne est ignorée, jamais une erreur de la recherche.
- Le catalogue Gutenberg (21 Mo) met ~5 min à venir du miroir : la première recherche lance son import en fond, puis
  une fois par mois (`reglages.gutenberg_importe`).
- Pour tuer un essai local de l'API, viser son PID : `pkill -f "venv/bin/python main.py"` attraperait aussi Daily et
  Patrimoine, qui tournent sous la même commande.
