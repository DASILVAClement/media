# Biblio

Bibliothèque d'ebooks pour un seul utilisateur (Clément) : chercher des livres libres de droits, les ranger, les lire
sur l'iPhone. Les films viendront peut-être ensuite. Même famille que le QG, Patrimoine et Daily.

> **Dépôt privé.** Les EPUB téléchargés et la base (positions de lecture) ne sont jamais versionnés.

## Stack
Prévue comme Daily (à confirmer dans le plan de la v1) : API Python 3.12 + FastAPI + SQLite qui sert aussi l'app
compilée ; app React + Vite + TypeScript + Tailwind v4 en PWA ; liseuse EPUB dans le navigateur (foliate-js ou
epub.js).

## Lancer en local
Pas encore de code : rien à lancer. Les commandes arriveront avec la v1.

## Structure
- `app/public/` : le logo (`icone.svg`) et les icônes PNG qui en sont tirées.
- `docs/` : `CADRAGE.md` (le pourquoi), `CHARTE.md` (logo, couleurs ; essais dans `charte/`).

## Déploiement
Prévu sur le serveur comme Daily : `biblio.clementdasilva.fr` → nginx → oauth2-proxy (GitHub, DASILVAClement seul) →
API locale. Rien de déployé pour l'instant. Infra : `~/dev/hq/infra/projets/biblio.md`.
