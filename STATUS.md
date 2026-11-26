# STATUS — biblio

> Dernière mise à jour : 2026-11-26 · serveur

## Le projet en 2 phrases
Une PWA pour lire sur l'iPhone des ebooks libres de droits (point de départ : la sélection gratuite de la Fnac, prise à
la source). Sur le serveur, derrière la connexion GitHub comme Daily ; rien de déployé encore.

## État actuel
- ✅ Fait : cadrage (`docs/CADRAGE.md`), logo choisi (`docs/CHARTE.md`, icônes dans `app/public/`), socle du dépôt.
- 🔄 En cours : rien.
- ⏭️ Prochaine étape : écrire le plan de la v1 dans `docs/PLANS/` (modèle de données, sources et leur API, choix de
  la liseuse, écrans, port de l'API et d'oauth2-proxy libres sur le serveur), puis l'app OAuth GitHub et le DNS
  `biblio`.

## Décisions récentes et pourquoi
- 2026-11-26 : livres pris aux sources libres (Gutenberg, Wikisource…), la Fnac seulement comme vitrine — pas d'API ni
  d'accès sans compte chez eux. Détail dans `docs/CADRAGE.md`.
- 2026-11-26 : construction hybride — ebooks faits maison, films plus tard par Jellyfin sur le Mac mini.

## Accès & environnement
- Dossier : `~/dev/perso/dasilvaclement/biblio` sur le serveur.
- Aucun secret pour l'instant ; l'OAuth GitHub ira dans un `.env` hors git, comme Daily.

## Pièges connus
- Disque du serveur limité (48 Go, 18 libres le 2026-11-26) : pas de films ici.
