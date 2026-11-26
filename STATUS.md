# STATUS — media

> Dernière mise à jour : 2026-11-26 · serveur

## Le projet en 2 phrases
Une PWA pour lire sur l'iPhone des ebooks libres de droits (point de départ : la sélection gratuite de la Fnac, prise à
la source), puis peut-être des films. Sur le serveur, derrière la connexion GitHub comme Daily ; pas encore en ligne.

## État actuel
- ✅ Fait : cadrage (`docs/CADRAGE.md`), logo provisoire (`docs/CHARTE.md`), plan de la v1
  (`docs/PLANS/2026-11-26-v1-ebooks.md`), **étape 1 codée** : API vide (`/api/etat`, `/api/reglages`), app avec les
  barres du haut et du bas (Lire, Bibliothèque, Chercher, Films grisé) et des écrans vides, fichiers de déploiement.
  Tests verts, build OK, écrans vérifiés en capture à la taille d'un iPhone.
- 🔄 En cours : mise en ligne de l'étape 1, bloquée par deux prérequis de Clément (ci-dessous). Dépôt poussé le 2026-11-26.
- ⏭️ Prochaine étape : dès que le DNS et l'application OAuth existent, `sudo bash deploy/installer.sh`, puis vérifier
  sur l'iPhone. En parallèle, l'étape 2 (sources et recherche) peut commencer.

## À faire par Clément
1. Zone DNS OVH de `clementdasilva.fr` : enregistrement **A** `media` → `141.94.52.208`.
2. GitHub (DASILVAClement) → Settings → Developer settings → OAuth Apps → New : nom « Media », page
   `https://media.clementdasilva.fr`, retour `https://media.clementdasilva.fr/oauth2/callback`. L'identifiant et le
   secret vont dans `/etc/oauth2-proxy/media.env` (voir l'en-tête de `deploy/installer.sh`).

## Décisions récentes et pourquoi
- 2026-11-26 : livres pris aux sources libres (Gutenberg, Wikisource…), la Fnac seulement comme vitrine — pas d'API ni
  d'accès sans compte chez eux. Détail dans `docs/CADRAGE.md`.
- 2026-11-26 : construction hybride — ebooks faits maison, films plus tard par Jellyfin sur le Mac mini.
- 2026-11-26 : nom **Media** (préféré à Biblio, Médiathèque, Plot), logo provisoire « triangle lecture dans un anneau
  rouge » en attendant un dessin qui réunisse livre et film.
- 2026-11-26 : ports **8030** (API) et **4183** (oauth2-proxy), libres ce jour-là.

## Accès & environnement
- Dossier : `~/dev/perso/dasilvaclement/media` sur le serveur ; dépôt `DASILVAClement/media` (privé).
- Secrets : `/etc/oauth2-proxy/media.env` (application OAuth GitHub), jamais dans le dépôt.
- Données : `data/media.db` et `data/livres/`, sous `/home` donc dans la sauvegarde restic nocturne.

## Pièges connus
- Disque du serveur limité (48 Go, 18 libres le 2026-11-26) : pas de films ici.
- `gutenberg.org` répondait 503 et Gutendex bloque le serveur (Cloudflare) le 2026-11-26 : passer par le miroir
  `gutenberg.pglaf.org`. La page Fnac répond 403 au serveur.
- Pour tuer un essai local de l'API, viser son PID : `pkill -f "venv/bin/python main.py"` attraperait aussi Daily et
  Patrimoine, qui tournent sous la même commande.
