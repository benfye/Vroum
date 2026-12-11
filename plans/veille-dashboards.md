# Veille dashboards et embellissement du tableau de bord (issue #113)

## Consigne (version 2, 11/12/2026 : audit d'expert UI/UX jusqu'au moindre détail)

> **Rôle** : tu es designer produit senior, spécialiste des tableaux de bord de gestion (SaaS, back-office, fintech) et de la
> presse auto des années 90. Tu juges comme un directeur artistique et comme l'utilisateur pressé : fye, le matin, sur téléphone.
>
> **Objectif** : `gestion.html` (accueil = rubrique 01) et `tableau.html` aussi beaux, pratiques et vivants que les meilleurs
> dashboards (référence : code.xr), sans perdre la D.A. « magazine auto 90 » : rouge `#e2231a`, jaune `#ffd60a`, bleu `#1b3fa8`,
> Archivo italique condensé en capitales pour les titres, IBM Plex Mono pour les étiquettes, angles francs, trait encre 2 px,
> ombre portée décalée.
>
> **Méthode** (chaque tour) :
> 1. Captures à 1280 px et 375 px, thème clair et sombre, avec des données réalistes (5 voitures à des étapes différentes,
>    dépenses, une vente, un retard). Ne juger que sur captures, jamais sur le code seul.
> 2. Passer **chaque élément** de la page (en-tête, sommaire, salut, cartes, chiffres clés, graphiques, listes, tableaux,
>    étapes, fiche, champs, boutons, pastilles, pied de page) à la grille de détail ci-dessous. Noter chaque défaut :
>    élément, problème constaté, correction, gain attendu.
> 3. Trier par impact (ce que fye voit en 5 secondes d'abord), corriger le maximum, un levier à la fois, sans dépendance
>    nouvelle ; tout calcul nouveau dans `site/gestion.js` avec un test ; rien de privé dans la page publique.
> 4. Contrôles durs : aucun défilement horizontal à 375 px, contrastes AA (4,5:1, 3:1 pour les grands chiffres),
>    cibles tactiles ≥ 44 px, `prefers-reduced-motion` respecté, tests verts.
> 5. Regard neuf (`verificateur`, sans ton raisonnement) qui note les 4 axes ; tour suivant sur ses 3 pires défauts.
>    Arrêt : tous les axes à 7, ou 2 tours.
>
> **Grille de détail** (cocher élément par élément) :
> - *Hiérarchie* : une seule chose crie par écran ; la valeur clé est le plus gros texte de sa carte ; ordre de lecture = ordre d'action.
> - *Typographie* : 3 voix seulement (titre condensé italique, texte, étiquette mono) ; mêmes tailles pour les mêmes rôles ;
>   chiffres à chasse fixe ; pas de ligne de plus de 75 caractères ; pas de veuve dans les titres.
> - *Couleur* : rouge = action ou alerte, vert = argent gagné, bleu = information, jaune = mise en avant ; jamais une couleur
>   pour deux sens ; sombre vérifié.
> - *Espacement et grille* : multiples de 4 px ; mêmes marges internes pour les cartes de même rang ; colonnes alignées.
> - *Composants et états* : un seul style d'angle, de trait, de bouton, de champ, de pastille ; états survol, focus, actif,
>   désactivé, vide, chargement, erreur pour chacun.
> - *Données et graphiques* : unité et période écrites ; valeur clé mise en avant ; légende courte ; comparaison possible.
> - *Navigation* : savoir où on est (sommaire), aller partout en un geste, retour visible.
> - *Formulaires* : étiquette visible, bon clavier sur téléphone, erreur au bon endroit.
> - *Téléphone* : rien de coupé, tableaux lisibles (colonne fixe, indice de défilement), pas de place perdue en retraits.
> - *Mouvement* : chaque animation sert un retour ou une lecture ; ≤ 300 ms pour un retour, ≤ 1 s pour un dessin.
> - *Textes* : verbes d'action sur les boutons, nombres avant les mots, pas de jargon sans explication.
>
> **Livrable** : la liste des défauts par élément (fait / reste / confié à un autre fil), PR avec captures avant/après et note par axe.

## Grille (5 / 7 / 10)

| Axe | 5 | 7 | 10 |
|---|---|---|---|
| Beau | propre, sans défaut | hiérarchie nette, D.A. tenue partout, aucun défaut visible | niveau d'une vitrine Dribbble, reconnaissable sans logo |
| Praticité | tout est sur la page | on sait quoi faire aujourd'hui en 10 s sur téléphone | chaque action fréquente à un geste |
| Graphiques | barres CSS | chaque graphique lisible sans légende longue, valeur clé mise en avant | lu d'un coup d'œil, interactif, juste |
| Interaction | aucun retour | survol et toucher répondent, navigation rapide, animations sobres | fluide, retours partout, rien de gratuit |

## Ce que les dashboards de code.xr font mieux (veille du 11/12/2026, profil public, publications fermées sans compte)

**Beau**
1. Une couleur d'accent et ses teintes partout (violet) : nous avions du rouge seul et beaucoup de gris. → rouge, jaune, bleu en rotation sur les chiffres clés, une teinte par étape.
2. Chaque chiffre clé a un picto dans un carré coloré. → fait : pictos au trait, carré plein rouge, jaune, bleu ou encre.
3. Un en-tête « Good Morning, Admin 👋 » avec la date : la page parle à la personne. → fait : bandeau « Bonjour fye », date du jour, résumé de la journée.
4. Pastilles de statut pleines (Delivered en vert, Processing en violet). → fait : En retard en rouge plein, Travaux en jaune plein, catégories d'opération en encre, ventes en vert.
5. Cartes aérées, même rayon, même ombre. → gardé en magazine : angles francs, ombre noire décalée.
6. Mascotte et décor pixel (nuages, plantes). → non retenu : hors D.A.

**Praticité**
7. Barre latérale de navigation toujours visible. → traduit en sommaire collant 01-04, rubrique en cours soulignée, pastille du nombre de retards.
8. Rangée d'actions rapides (Add Product, Manage Users, Reports, Settings). → fait : Suivre une voiture, À faire, Comptes, À appeler, Exporter.
9. Cloche avec pastille de notification. → fait : nombre de retards sur le sommaire et sur « À faire ».
10. « Recent Orders » : les dernières opérations avec image, prix et statut. → fait : « Dernières opérations » (dépenses et ventes), une touche ouvre la fiche.
11. Recherche globale et filtre de période. → filtre de période fait (6 ou 12 mois) ; recherche laissée au fil « praticité ».

**Graphiques**
12. « Revenue Overview » : courbe lissée, aire en dégradé, point mis en valeur avec sa bulle, sélecteur « This Week ». → fait : courbe de trésorerie (solde cumulé), barres sorti et encaissé par mois, bulle du mois, sélecteur 6/12 mois.
13. « Orders by Status » : anneau avec le total au centre et légende en pourcentages. → fait : anneau des étapes, total en cours au centre, légende cliquable qui mène à la colonne de l'étape.
14. Variations « +14,8 % ▲ » sous chaque chiffre. → reste : il faut une période de comparaison (fil graphiques).
15. À appeler : la note sur 100 en texte. → fait : anneau de priorité, barre sous chaque part de la note.

**Interaction (Framer Motion dans leurs vidéos)**
16. Survol qui soulève les cartes et boutons. → fait : levée de 2 px et ombre plus longue, sur ordinateur seulement.
17. Chiffres qui montent au chargement. → fait : une fois, désactivé si l'appareil demande moins d'animation.
18. Graphiques qui se dessinent. → fait : anneau et courbe tracés à l'ouverture.
19. Bascules et boutons animés. → reste (fil praticité).

## Note par axe

| Axe | Avant | Après tour 1 (regard neuf) |
|---|---|---|
| Beau | 6 | 6 → corrigé : contrastes des pastilles, cartes non étirées |
| Praticité | 5 | 6 |
| Graphiques | 4 | 5 (points serrés par modèle, bulle sur les barres : fil graphiques) |
| Interaction | 3 | 7 |

Le vérificateur note souvent environ 1 point trop sévèrement (CLAUDE.md).

## Restes, confiés aux fils dédiés
- Graphiques : variation par période sous les chiffres clés, points du graphique par modèle plus gros et décalés quand ils se touchent, « rendue → revente » écrit sur la ligne, bulle de trésorerie qui ne cache pas les barres.
- Praticité : « À faire » plus haut sur téléphone, recherche, filtres, bascules animées, saisie plus rapide.

## Audit de détail, tour 2 (11/12/2026)

Fait dans cette passe (style et D.A.) :
1. Arrondis restants supprimés : listes À faire, cartes de voiture, tableaux, préférences, glossaire, chiffres d'À appeler, encadrés.
2. Titres de second niveau à la même voix partout (Par voiture, Bilan par modèle, Entre associés, Baisses de prix, Préférences) : avant, gras simple.
3. « Voir », « Masquer », « Régler » en petits boutons mono encadrés au lieu de liens soulignés gris.
4. Tableaux de comptes : en-têtes en capitales mono, ombre qui signale le défilement, première colonne fixe sur téléphone, ligne survolée.
5. À faire sur téléphone : pastille au-dessus de la phrase (avant : colonne étroite, texte sur 4 lignes).
6. Par étape sur téléphone : les étapes vides deviennent des tuiles deux par ligne (environ 300 px de moins).
7. Chapeau des rubriques sur toute la largeur au téléphone (avant : retrait de 50 px perdu).
8. « Qui es-tu ? » caché remplacé par « Je suis » visible à côté du choix.
9. Sommaire : fondu au bord droit qui montre qu'il défile sur téléphone.
10. Cibles tactiles : légende de l'anneau 44 px, choix de période 40 px.
11. Champs : trait encre et focus jaune, comme les boutons.
12. Fiche d'une voiture : cadre encre, ombre rouge, titre en capitales condensées, bilan en colonnes à filet.
13. À appeler : numéro de rang en rond bleu (comme les rubriques), pays en étiquette mono, chiffres en condensé italique,
    « À faire maintenant » avec filet jaune, prix maximum avec filet encre, cartes « si saines » en tirets encre.
14. À appeler, chiffres clés : picto au-dessus du chiffre quand il y en a cinq (avant : texte écrasé sur une colonne étroite).

Reste, confié aux autres fils :
- Graphiques : variations par période, points par modèle, bulle de trésorerie, légende de la courbe sur deux lignes au téléphone.
- Praticité : À faire plus haut au téléphone, recherche, filtres, saisie rapide d'une dépense depuis la liste.
- Plus tard : fiche d'une voiture avec photo, et état « chargement » quand l'import d'un fichier est long.
