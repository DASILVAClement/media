# STATUS — media

> Dernière mise à jour : 2026-12-09 · serveur (depuis le PC boulot)

## Le projet en 2 phrases
Une PWA pour lire sur l'iPhone des ebooks libres de droits (point de départ : la sélection gratuite de la Fnac, prise à
la source), puis peut-être des films. Sur le serveur, derrière la connexion Pocket ID comme Daily ; en ligne depuis le 2026-11-26 (`media.clementdasilva.fr`).

## État actuel
- ✅ Fait : cadrage (`docs/CADRAGE.md`), logo provisoire (`docs/CHARTE.md`), plan de la v1
  (`docs/PLANS/2026-11-26-v1-ebooks.md`), **étape 1 en ligne le 2026-11-26** sur `https://media.clementdasilva.fr` :
  API vide (`/api/etat`, `/api/reglages`), app avec les barres du haut et du bas (Lire, Bibliothèque, Chercher, Films
  grisé) et des écrans vides, derrière la connexion GitHub. Contrôles de l'extérieur verts (302, 401, 200, 200).
- 🔄 En cours : rien.
- ✅ Vu par Clément le 2026-11-26 (« c'est parfait ») ; Media est dans la rangée d'applis de l'Accueil du QG.
- ⏭️ Prochaine étape : **refaire entièrement la charte graphique** (couleurs, typographie, ambiance, écrans clés en
  maquettes, logo définitif) dans `docs/CHARTE.md` et `docs/charte/`, avant l'étape 2 du plan (chercher et ajouter
  un livre). Aujourd'hui l'app reprend telles quelles les briques de Daily et Patrimoine.

## Décisions récentes et pourquoi
- 2026-12-09 : **pour les films, plus tard**, regarder d'abord **dapple** (envoie un fichier vidéo sur la télé :
  Chromecast, DLNA, Apple TV, sans réencodage), **mrename** (renomme les séries en S01E01) et **castor** ; fiches dans
  `hq/outils/auto-heberge.md`. Rien à faire avant l'étape films.
- 2026-12-09 : **connexion par Pocket ID, plus par GitHub** (choix de Clément : un seul login pour toutes les apps et pour les proches). Client « Media » réservé au groupe `media`, créé par `qg/server/acces-public/pocket-id.sh` ; 90 jours de session. Les anciens fichiers sont en `/etc/oauth2-proxy/media.*.avant-pocket-id`.
- 2026-11-26 : livres pris aux sources libres (Gutenberg, Wikisource…), la Fnac seulement comme vitrine — pas d'API ni
  d'accès sans compte chez eux. Détail dans `docs/CADRAGE.md`.
- 2026-11-26 : construction hybride — ebooks faits maison, films plus tard par Jellyfin sur le Mac mini.
- 2026-11-26 : nom **Media** (préféré à Biblio, Médiathèque, Plot), logo provisoire « triangle lecture dans un anneau
  rouge » en attendant un dessin qui réunisse livre et film.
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
- Pour tuer un essai local de l'API, viser son PID : `pkill -f "venv/bin/python main.py"` attraperait aussi Daily et
  Patrimoine, qui tournent sous la même commande.
