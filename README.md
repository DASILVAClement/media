# Media

Médiathèque perso pour un seul utilisateur (Clément) : chercher des livres libres de droits, les ranger, les lire
sur l'iPhone. Les films viendront peut-être ensuite. Même famille que le QG, Patrimoine et Daily.

> **Dépôt privé.** Les EPUB téléchargés et la base (positions de lecture) ne sont jamais versionnés (`data/`).

## Stack
- **API** : Python 3.12, FastAPI, SQLite. Elle sert aussi l'app compilée (`app/dist`) : un seul service.
- **App** : React 19, Vite, TypeScript, Tailwind v4, PWA (manifeste et service worker sans cache : l'app est derrière
  la connexion). Liseuse prévue : foliate-js (voir `docs/PLANS/`).

## Lancer en local
```bash
python3 -m venv venv && venv/bin/pip install -r requirements.txt
venv/bin/python main.py                  # API sur 127.0.0.1:8030
cd app && npm ci && npm run dev          # app sur :5173, /api relayé vers :8030
```
Tests : `venv/bin/python -m pytest -q`. Build de l'app : `cd app && npm run build`.

## Structure
- `main.py` : point d'entrée ; `api/main.py` : les routes (et le renvoi de `index.html` pour les adresses de l'app).
- `core/db.py` : schéma (livres, réglages), connexion.
- `app/src/` : `App.tsx` (barres du haut et du bas), `pages/` (Lire, Bibliothèque, Chercher, Films, Réglages),
  `router.ts` (une adresse par écran), `theme.ts`, `Logo.tsx`.
- `deploy/` : service systemd, oauth2-proxy, vhost nginx, `installer.sh` (repris de Daily).
- `docs/` : `CADRAGE.md` (le pourquoi), `PLANS/` (le comment), `CHARTE.md` (logo, couleurs ; essais dans `charte/`).

## Déploiement
Sur le serveur, comme Daily : `media.clementdasilva.fr` → nginx → oauth2-proxy (connexion GitHub, DASILVAClement seul,
`127.0.0.1:4183`) → API sur `127.0.0.1:8030`. Tout exige la connexion, sauf les icônes, le manifeste et le service
worker (voir `deploy/media.nginx`).

```bash
# Première fois : prérequis en tête de deploy/installer.sh (DNS et application OAuth GitHub)
cd app && npm ci && npm run build && cd ..
sudo bash deploy/installer.sh

# Mise à jour
git pull && (cd app && npm ci && npm run build) && sudo systemctl restart media
```
Infra : `~/dev/hq/infra/projets/media.md`.
