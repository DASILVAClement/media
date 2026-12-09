# Cadrage

> Fait le 2026-11-26 avec Clément. Ce document fixe **quoi** et **pourquoi** ; le **comment** (données, écrans,
> déploiement) ira dans le plan de la v1 (`docs/PLANS/`).

## Le besoin

Lire des ebooks sur l'iPhone dans une app de la même famille que le QG, Patrimoine et Daily. Point de départ : la Fnac
propose environ 500 ebooks gratuits. Plus tard, peut-être des films, sans source décidée pour l'instant.

## Décisions

| Sujet | Décision | Pourquoi |
|---|---|---|
| Sources | Les livres libres de droits, pris **à la source** : Project Gutenberg (API Gutendex), Wikisource, Ebooks libres et gratuits, Bibebook. | Les ebooks gratuits de la Fnac sont pour l'essentiel des classiques du domaine public, accessibles seulement par un compte Fnac/Kobo, sans API ; les récupérer en masse irait contre leurs conditions et casserait au premier changement du site. Les mêmes titres existent ailleurs en EPUB sans DRM. |
| La Fnac | Sert de **vitrine** : sa liste de gratuits est lue une fois et chaque titre est cherché dans les sources libres. | Garder l'idée de départ (leur sélection) sans dépendre de leur compte. |
| Plateforme | **PWA sur l'iPhone**, lecture dans l'app elle-même. Pas de liseuse (Kobo, Kindle) pour l'instant. | Dit par Clément. Une liseuse demanderait un flux OPDS ou un envoi vers l'appareil : à ajouter seulement si le besoin vient. |
| Utilisateurs | **Clément seul** (DASILVAClement). Peut-être des proches plus tard. | Dit par Clément. |
| Base commune | Comme Daily : connexion Pocket ID directe par sa propre instance d'oauth2-proxy, rien de visible sans connexion (sauf icônes, manifeste, `sw.js`), barre du bas de Patrimoine. | Règle commune des apps perso (2026-11-25). |
| Construction | **Hybride** : la liseuse et le catalogue sont faits maison ; pour les films, un moteur existant (Jellyfin) piloté par son API, invisible derrière l'app. | Les ebooks sont simples (des fichiers EPUB, une base, une position de lecture). La vidéo (transcodage, sous-titres, formats) ne se refait pas. Les outils tout faits (Kavita, Booklore, Calibre-Web) imposent leur interface et leur connexion. |
| Hébergement | Le serveur pour l'app et les EPUB. Les films, s'ils viennent, sur le Mac mini avec Jellyfin. | 500 EPUB pèsent quelques centaines de Mo ; le serveur n'a que 48 Go de disque (18 libres le 2026-11-26), trop peu pour des films. |

## La v1 : les ebooks

1. **Catalogue** : chercher un titre ou un auteur dans les sources libres, l'ajouter en un geste ; l'EPUB est téléchargé
   sur le serveur.
2. **Import de la sélection Fnac** : la liste des gratuits, rapprochée titre par titre des sources libres.
3. **Ma bibliothèque** : couvertures, rangées en *En cours*, *À lire*, *Lus*.
4. **Liseuse** : pages tournées en glissant, taille de police, thème sombre, position retenue sur le serveur.

En option : **« Où j'en étais ? »**, un résumé des chapitres déjà lus quand on reprend un livre, par Claude Code en mode
non interactif (`claude -p`) sur l'abonnement, comme Daily.

## Plus tard
- **Films** : Jellyfin sur le Mac mini, l'app affiche les fiches et lance la lecture par son API. Source à décider.
- Liseuse physique (OPDS), proches : seulement si le besoin se présente.
