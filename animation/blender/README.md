# Animations Blender du site

Scènes 3D écrites en Python pour Blender (testé avec Blender 4.0, rendu Cycles sur processeur).

| Fichier | Concept |
|---|---|
| `c_coins.py` | **En ligne sur le site** : pièces d'or qui s'empilent, maison au sommet |
| `a_maison.py` | Maison au toit doré + barres de graphique |
| `b_logo.py` | Logo WZ qui se construit |
| `d_key.py` | Clé dorée à tête de maison |
| `common.py` | Réglages partagés : couleurs du site, lumières, fond bleu nuit, rendu |
| `fraunces600.ttf` | Police Fraunces (graisse 600) convertie pour Blender (licence SIL OFL) |

## Refaire un rendu

```bash
./render.sh c_coins still   # aperçu en images fixes
./render.sh c_coins draft   # brouillon vidéo rapide
./render.sh c_coins final   # haute qualité + fichiers pour le site dans animation/
```

Les rendus intermédiaires vont dans `rendu/` (non versionné).

Pour modifier l'animation : couleurs dans `common.py` (`NAVY`, `GOLD2`…),
durée avec `FR` (192 images = 8 s), mouvements dans la fonction `anim()` de chaque scène.
Le rendu des pièces finales (`animation-pieces.*`) a été fait avec `c_coins.py` ; `render.sh final`
produit `animation-c_coins.*`, à renommer ou à référencer dans `index.html`.
