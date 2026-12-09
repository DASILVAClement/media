# Charte

> **À refaire en entier** (décision du 2026-11-26) : l'étape 1 a repris les neutres, la typographie (Inter) et les
> briques de Daily et Patrimoine, avec le rouge du logo comme seule couleur d'action. Clément veut une identité propre
> à Media. Ce qui reste commun aux apps : connexion Pocket ID directe, barre du bas (translucide, pastille derrière
> l'onglet actif), fenêtres au centre de l'écran.

## Logo
Un **livre ouvert** blanc dans un **anneau de progression** (la lecture en cours, aux deux tiers), un **marque-page
rouge** comme seul détail en couleur, sur un fond **bleu encre**. Même construction que Patrimoine et Daily : un anneau
sur un fond profond, un seul détail en couleur. Choisi le 2026-11-26 (version 2 de `charte/logo-essais.html`, qui
le compare aux trois autres apps : livre agrandi, marque-page qui dépasse du livre).

| Rôle | Couleur |
|---|---|
| Fond de marque (encre) | `#16213a` |
| Marque-page | `#e8574b` |
| Livre et anneau | `#ffffff` (piste de l'anneau à 30 %) |

Source : `app/public/icone.svg`, pleine page (iOS arrondit lui-même). Les PNG (`apple-touch-icon.png` 180,
`icon-192.png`, `icon-512.png`) en sont tirés avec le Chromium headless de Playwright présent sur le serveur.
