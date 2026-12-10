# Publication de la page « Meilleures offres »

Décision de fye du 10/12/2026 : GitHub Pages, **sans les photos des annonces**. Pas de domaine à acheter.

- Adresse : <https://benfye.github.io/Vroum/> (à ouvrir sur ordinateur ou téléphone, à envoyer à Jerem).
- Mise à jour : automatique à chaque fusion sur `main` qui touche `site/`, `vroum_lib/` ou `data/` (workflow `.github/workflows/pages.yml`, environ 1 minute).
- Relancer à la main : onglet Actions > « Publier le site » > Run workflow.

## La page est publique
Même si le dépôt est privé, toute personne qui a l'adresse peut lire la page. L'accès restreint n'existe que pour les organisations GitHub Enterprise Cloud (source : docs.github.com, « Creating a GitHub Pages site », relu le 10/12/2026). La balise `noindex` et `robots.txt` demandent aux moteurs de recherche de ne pas la référencer : c'est de la discrétion, pas une protection.

| Publié | Jamais publié |
|---|---|
| `index.html` (classement, calculs, liens vers les annonces, onglet Acheteurs : demandes résumées avec lien vers le post public) | la base `vroum.db`, `config.json`, les clés |
| `robots.txt` fermé | `listings.jsonl`, les relevés, le code |
| | les vignettes des annonces (photos des vendeurs), sauf variable `PAGES_PHOTOS=1` |

À ne jamais écrire dans ce qui alimente la page (`site/listings.jsonl`, champs `plus`, `moins`, `travaux_connus` ; `site/acheteurs.jsonl`, champ `detail`) : nom ou coordonnées d'un vendeur, notes de négociation, prix que vous êtes prêts à mettre, achats réels.

## Garde-fous automatiques
`site/verifier_public.py` bloque la mise en ligne si le dossier public contient un fichier non prévu, une photo, une adresse e-mail, un numéro de téléphone, une page vide ou sans `noindex` (tests : `tests/test_site_public.py`). Après le déploiement, le workflow relit la page en ligne et échoue si elle ne répond pas.

## Retirer la page
Settings > Pages > « Unpublish site ». La page disparaît ; le dépôt ne change pas.

## Si un jour la page doit être privée
Non chiffré, non testé : hébergeur statique avec accès par e-mail (par exemple Cloudflare Pages + Access) ou organisation Enterprise Cloud. À étudier seulement si fye le demande.

## Limites de GitHub Pages (docs.github.com, relu le 10/12/2026)
Site de 1 Go au plus, 100 Go de trafic par mois (souple), déploiement de 10 minutes au plus. Pas d'usage commercial en ligne (boutique, paiement). La page fait environ 70 Ko.
