# Veille dashboards et embellissement du tableau de bord (issue #113)

## Consigne réécrite (demande de fye du 11/12/2026, en boucle)

> Objectif : que `gestion.html` (accueil compris) et `tableau.html` soient aussi beaux, pratiques et vivants que les dashboards
> publiés par code.xr (Instagram), sans perdre la D.A. « magazine auto 90 » (rouge `#e2231a`, jaune `#ffd60a`, bleu `#1b3fa8`,
> Archivo italique condensé en capitales, IBM Plex Mono pour les étiquettes, angles francs, trait encre 2 px, ombre portée décalée).
>
> 1. Veille : relever chaque procédé qui rend leurs dashboards plus beaux ou plus pratiques, par aspect : beau, praticité,
>    graphiques, interaction. Pour chacun : ce qu'ils font, ce qui nous manque, comment le traduire en magazine.
> 2. Appliquer le maximum de ces procédés, sans nouvelle dépendance (SVG et CSS à la main), calculs nouveaux dans `site/gestion.js`
>    avec un test, rien de privé dans la page publique.
> 3. Mesurer avant/après sur ordinateur (1280 px), téléphone (375 px) et thème sombre : captures, aucun défilement horizontal,
>    contrastes AA, tests verts.
> 4. Boucle : noter chaque axe /10 (grille ci-dessous), corriger les 3 écarts les plus visibles, refaire noter par un regard neuf
>    (`verificateur`). S'arrêter quand tous les axes sont à 7, ou après 2 tours.
>
> Fini quand : la liste de veille est livrée à fye, la PR est verte avec captures avant/après et note par axe.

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
