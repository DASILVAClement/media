# Charte — « Collection »

> Choisie par Clément le 2026-12-09 parmi trois directions (Velours, Collection, Encre : `charte/directions.html`),
> appliquée à l'app le même jour. Elle remplace la charte de l'étape 1, qui reprenait les neutres, Inter et les
> briques de Daily et Patrimoine.

Une collection de poche moderne : blanc franc, noir, une orange vive ; des titres larges, étroits et très gras ; des
couvertures en aplats géométriques. Pensée claire d'abord, lisible en plein jour.

**Ce qui reste commun aux apps** (QG, Patrimoine, Daily, Media) : connexion Pocket ID directe, barre du bas translucide avec
une pastille derrière l'onglet actif, fenêtres au centre de l'écran, menu latéral sur ordinateur.

## Couleurs

Jetons dans `app/src/index.css`, utilisables en classes Tailwind (`bg-accent`, `text-accent-ink`…).

| Jeton | Clair (défaut) | Sombre | Rôle |
|---|---|---|---|
| `bg` | `#ffffff` | `#111111` | Fond |
| `surface` / `surface-2` | `#ffffff` / `#f2f2f2` | `#1a1a1a` / `#242424` | Cartes, segments |
| `fg` | `#111111` | `#f5f5f5` | Texte |
| `muted` / `faint` | `#5c5c5c` / `#737373` | `#a3a3a3` / `#8a8a8a` | Texte secondaire |
| `line` | `#e8e8e8` | `#2a2a2a` | Filets |
| `accent` | `#ff4f12` | `#ff5a1f` | Aplats : boutons, pastilles, barres de progression |
| `on-accent` | `#111111` | `#111111` | Texte posé sur l'orange |
| `accent-ink` | `#d63c00` | `#ff7340` | Libellés et icônes en orange |

**Règle de l'orange** : sur blanc, `#ff4f12` ne contraste qu'à 3,3:1. Il sert donc en **aplat avec du texte noir
dessus** (5,7:1). Quand du texte ou une icône doit être orange, c'est `accent-ink`, qui passe 4,5:1.

Couleurs des couvertures dessinées (en plus de l'orange et du noir) : cobalt `#2347ff`, jaune `#ffd23f`, rose
`#ff9ec4`, vert d'eau `#0f9d8a`.

## Polices

| Rôle | Police | Réglage |
|---|---|---|
| Titres d'écran | Archivo | 800, largeur 75 % (`font-stretch`), interligne 1, approche −0,01 em ; classe `.titre` (34 px) |
| Interface | Archivo | 400 à 600, largeur normale |
| Lecture (liseuse) | Source Serif 4 | à installer avec la liseuse (`@fontsource-variable/source-serif-4`) |

Archivo vient de `@fontsource-variable/archivo/wdth.css`, qui porte les deux axes (graisse 100–900, largeur 62–125 %).

## Formes

- Rayons modestes : 8 px pour les boutons et les segments, 12 px pour les cartes. Seule la pastille de la barre du bas
  reste ronde (base commune).
- Couvertures : coins de 2 px, ombre courte.

## Couvertures dessinées

Les couvertures des sources libres sont souvent absentes ou laides : l'app dessine les siennes, dans la collection.
Un fond d'une couleur de la palette, une forme géométrique (disque qui déborde, bande en biais) d'une autre couleur, le
titre en Archivo étroit 800 en bas à gauche, l'auteur dessous. Couleur et forme sont tirées du livre (son identifiant),
pour qu'un même livre garde toujours la même couverture. Construit le 2026-12-09 : `app/src/Couverture.tsx`
(tailles en `cqw`, pour suivre la largeur de la couverture). Le disque ne passe jamais sous le titre.

## Logo

Trois dos de livres sur une étagère : deux noirs debout, un blanc penché contre eux, sur un fond orange. Le seul blanc
est le livre qu'on sort de l'étagère. Définitif le 2026-12-09.

| Rôle | Couleur |
|---|---|
| Fond | `#ff4f12` |
| Dos et étagère | `#111111` |
| Livre sorti | `#ffffff` |

Source : `app/public/icone.svg`, pleine page (iOS arrondit lui-même) ; `favicon.svg` a ses coins arrondis ;
`app/src/Logo.tsx` reprend le même dessin. Les PNG (`apple-touch-icon.png` 180, `icon-192.png`, `icon-512.png`) en sont
tirés avec le Chromium headless de Playwright présent sur le serveur :

```bash
CH=$(ls -d ~/.cache/ms-playwright/chromium_headless_shell-*/*/ | tail -1)headless_shell
# page d'une ligne qui affiche icone.svg sur toute la fenêtre, puis pour chaque taille n :
$CH --no-sandbox --hide-scrollbars --force-device-scale-factor=1 --window-size=$n,$n --screenshot=public/<nom>.png file:///tmp/rendu.html
```

L'Accueil du QG garde les logos 7 jours en cache (`qg/.cache/icones/projet-media.*`) : supprimer ces deux fichiers
pour qu'il prenne le nouveau tout de suite.

## Historique
- 2026-11-26 : logo provisoire (triangle lecture dans un anneau rouge sur bleu encre), essais dans
  `charte/logo-essais.html`.
- 2026-12-09 : trois directions comparées dans `charte/directions.html` ; Collection retenue.
