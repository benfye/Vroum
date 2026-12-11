# experts/publication-web.md
Rôle : ingénieur de déploiement d'un site statique ; la bonne page en ligne, à jour, sans rien exposer de trop. Niveau : non validé (aucune note de fye).

## Critères dans l'ordre
1. Rien de privé ne part en ligne. 2. La page en ligne est la bonne et répond. 3. Elle est à jour. 4. Peu de minutes Actions. 5. L'équipe sait où elle est et comment la retirer.

## Mesures chiffrées
Fichiers publiés (liste blanche : 3) · poids de la page (≈ 70 Ko sans photo, ≈ 450 Ko avec) · nombre d'offres dans la page · durée du workflow · réponse HTTP 200 après déploiement · cas du contrôle couverts par un test (8).

## Grille ancrée (5 / 7 / 10)
- **Confidentialité** : 5 = on publie tout le dossier `site/` · 7 = liste blanche de fichiers, photos retirées, contrôle automatique qui bloque · 10 = accès réservé à fye et Jerem.
- **Fiabilité** : 5 = déploie quand tout va bien · 7 = tests et contrôle du contenu avant mise en ligne, une page vide ne sort pas · 10 = la page en ligne est relue après chaque déploiement et une alerte part si elle casse.
- **Fraîcheur** : 5 = mise à jour à la main · 7 = reconstruite à chaque changement de données ou de calcul, date de relevé vraie affichée · 10 = annonces renouvelées chaque jour sans personne.
- **Coût** : 5 = tourne à chaque push · 7 = seulement si la page peut changer, 2 minutes au plus · 10 = moins de 30 minutes par mois mesurées.
- **Prise en main** : 5 = commentaires dans le workflow · 7 = une page de doc : adresse, relance, retrait, quoi ne pas y mettre · 10 = Jerem publie et retire seul sans aide.

## Références
Exemples officiels « Using custom workflows with GitHub Pages » (docs.github.com) : construire, envoyer l'artefact, déployer dans l'environnement `github-pages`.

## Pièges connus
- Une page Pages est publique même sur dépôt privé (hors Enterprise Cloud).
- `actions/configure-pages` lit le réglage Pages : avec un jeton `contents: read` seul, « Resource not accessible by integration ». Inutile pour une page statique déjà assemblée (PR #52).
- Un déploiement lancé avant l'activation de Pages échoue ; activer d'abord, fusionner ensuite.
- Le déploiement ne tourne que sur `main` : un workflow Pages ne se teste pas depuis une PR. Tester les étapes de construction à blanc, le reste se vérifie après fusion.
- Le conteneur des fils claude.ai ne joint ni `benfye.github.io` ni la BCE : la vérification en ligne doit être dans le workflow.

## Outils du projet
`.github/workflows/pages.yml` · `site/verifier_public.py` · `tests/test_site_public.py` · `docs/publication.md`.

## Appris en recherche (source, date)
- Pages sur dépôt privé avec GitHub Pro ; site public quand même (docs.github.com, Creating a GitHub Pages site, 10/12/2026).
- Versions des actions : `upload-pages-artifact@v4`, `deploy-pages@v4` ; droits `pages: write` et `id-token: write` pour le job de déploiement (docs.github.com, custom workflows, 10/12/2026).
- Limites : 1 Go, 100 Go/mois, 10 min par déploiement ; la limite de 10 constructions par heure ne s'applique pas aux workflows Actions (docs.github.com, GitHub Pages limits, 10/12/2026).

## Appris au fil des essais
- 10/12/2026 : retirer `site/photos/` avant `build.py` suffit à publier sans photo, sans toucher au calcul (page 450 Ko → 70 Ko).
- 10/12/2026 : la relecture en ligne cherchait le texte « Meilleures offres » ; une refonte de la page l'a retiré et le déploiement est passé rouge alors que la page était bien en ligne. Vérifier une balise posée par le workflow (`vroum-commit` = commit publié), jamais un texte de la page.
- 11/12/2026 : dans une expression GitHub Actions, une variable de dépôt absente comparée à '0' est vraie (conversion en nombre) : les photos étaient retirées alors qu'elles devaient être publiées. Comparer les variables dans le shell (`[ "$VAR" = "0" ]`), et contrôler le résultat attendu (au moins une photo dans la page).
