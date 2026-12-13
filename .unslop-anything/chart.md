# Chart

Stack: HTML, CSS et JavaScript sans framework, pages générées par Python (`site/*.py`), serveur local `web/`
Platforms: web (ordinateur et téléphone)
Visits: off

## Top tasks
1. Voir la meilleure offre et sa marge (tableau de bord, `site/gestion_page.html`)
2. Ouvrir la fiche d'une annonce et décider : suivre, contacter, écarter (`site/page.html`, `web/index.html`)
3. Rapprocher un acheteur et une annonce (`site/acheteurs.py`)

## Users and context
fye et Jerem, achat-revente de youngtimers. Coup d'œil rapide, souvent au téléphone.

## Brand
- Color: rouge #e2231a, jaune #ffd60a, bleu #1b3fa8, encre et papier (`site/theme.css`)
- Type: Archivo condensé italique en capitales pour les titres, IBM Plex Mono pour les étiquettes et les chiffres
- Keep: le style magazine auto (bandeau rouge, capitales, bandes tricolores). C'est l'identité, pas un tic d'IA.
- Style: none

## Accepted
- tracked-caps-label : capitales espacées = typo magazine de la marque (`theme.css`). Claude, 2026-12-11, issue #187 ; fye peut renverser.
- template-punctuation : points médians dans le bandeau et les métadonnées, même style magazine. Idem.
- status-dot : les pastilles sont des légendes de graphique et des repères de série, elles portent une couleur qui a un sens. Idem.

## Off limits
- Les pages générées (`site/index.html`, `gestion.html`, `tableau.html`, `encheres.html`, `dossiers.html`) : corriger la source (`*_page.html`, `page.html`, `theme.css`), jamais le fichier produit.
