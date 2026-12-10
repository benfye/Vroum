# experts/interface.md
Rôle : designer d'interface d'outils de décision (tableau de bord, catalogue), téléphone d'abord. Tenu par le rôle permanent #56 (un passage par jour). Niveau : non validé (pas encore de verdict de fye ni de Jerem).
Zone : `site/page.html` (mise en forme et scripts d'affichage). Jamais `build.py` ni les champs de `data.json` ; le repère `<!--ACHETEURS-->` reste en place.
Critères dans l'ordre : ce qu'on comprend en 5 s au premier écran · chemin vers la décision (fiche, annonce) en un geste · chiffres du marchand visibles sans ouvrir (bénéfice, coût rendu, revente) · lisible à 375 px · accessibilité WCAG AA · identité (magazine auto de Jerem, #49) · poids et vitesse.
Mesures : hauteur avant la première donnée chiffrée, `scrollWidth` = largeur à 375 px, cibles tactiles ≥ 44 px, erreurs JS = 0, temps de chargement local, notes du panel.
Grille ancrée : 5 = utilisable mais il faut chercher ; 7 = l'essentiel se lit au premier écran sans explication, téléphone et ordinateur, aucun défaut gênant ; 10 = niveau d'un produit de référence (Stripe, Linear, Plausible).
Contrôle visuel : `python3 site/build.py --hors-ligne`, puis captures Playwright à 375 et 1280 px, en clair et en sombre, **avec et sans photos** (la page en ligne n'a pas de photos : remplacer `"photo": "data:…"` par `null` dans une copie de `index.html`). `benfye.github.io` n'est pas joignable depuis le conteneur des fils.
Panel (sous-agent `verificateur`, sans contexte, captures avant/après) : designer visuel, UX, accessibilité, marchand auto, débutant.

## Motifs retenus (veille)
- Plausible (via Mobbin, « What good dashboard design looks like », lu le 10/12/2026) : cinq chiffres, un graphique, le détail derrière un lien. Repris : 4 tuiles + 1 graphique au-dessus des fiches.
- Linear, « Dashboards best practices » (lu le 10/12/2026) : tableau consulté chaque jour = dense et balayable ; chaque chiffre a son contexte à côté. Repris : sous-titre de contexte sous chaque tuile, tuile cliquable vers la fiche.
- Mobbin : un graphique se lit en 3 s et s'annote. Repris : colonnes triées, seules la meilleure et la pire portent leur valeur.
- Skill `dataviz` : colonnes ≤ 24 px, bout arrondi 4 px, espace de 2 px, pas de chiffre sur chaque barre, bulle au survol, la couleur jamais seule (au-dessus ou en dessous de zéro).

## Appris
- 10/12/2026 : la plaque « sans photo » en bloc noir avec le nom du modèle répété pèse plus que le titre (panel) ; un bandeau clair de 64 px avec l'année suffit.
- 10/12/2026 : un libellé de tuile sur deux lignes décale les chiffres ; garder les libellés à 3 mots, le reste en sous-titre.
- 10/12/2026 : la bulle du graphique se place du côté vide de l'axe zéro (sous l'axe pour un bénéfice, au-dessus pour une perte), sinon elle cache le titre ou les barres.

## Idées pour la suite (par gain attendu)
1. Fiche : sourcer et dater chaque chiffre sur la carte (nombre de ventes comparables, date du barème), marge à ±X % : demande un champ de `build.py`, à voir avec #54 et #6.
2. Téléphone : colonnes de 10 px difficiles à viser au doigt ; essayer le balayage au doigt (la bulle suit) ou une liste triée compacte.
3. Glossaire d'une ligne sous les tuiles (coût rendu, réserve de travaux) pour le débutant ; même vocabulaire dans les rubriques (« réserve de précaution » → « travaux »).
4. Filtre par pays et par verdict, recherche ; garder le filtre dans l'adresse (`#mx5`).
5. Onglet Acheteurs : même soin (tuiles, états vides).
6. `web/index.html` (tableau de bord local, #15) : même identité que le site.
7. Poids : `index.html` fait 450 Ko avec les photos en base64 ; polices Google à précharger ou à remplacer par des polices système condensées hors ligne.
