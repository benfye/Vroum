# retours/top-hebdo.md
Rôle #30, zone `outputs/top-hebdo/`. Boucle A du skill amelioration-continue, demandée par fye le 10/12/2026. À fusionner dans `journal.md` par le rôle #32.

## Cadre
Objectif : fye décide en 2 minutes quelles voitures méritent un déplacement cette semaine, et à quel prix maximal, avec des chiffres qu'un marchand de youngtimers ne démonte pas.
Où se juge le résultat : fichier Markdown lu sur GitHub ou sur téléphone, le lundi matin.
Morceau héros : la demi-page d'en-tête et la fiche de la première voiture.
Référence : grille de `experts/achat-revente-youngtimer.md` (marchand qui chiffre en 2 minutes, à ±10 % des ventes réelles).

## Grille ancrée du rapport (5 / 7 / 10)
1. Décision en 2 minutes : 5 = il faut tout lire pour savoir quoi faire · 7 = la première demi-page dit quelle voiture, à quel prix maximal, quoi vérifier, et rien plus bas ne la contredit · 10 = un marchand décide en 30 secondes.
2. Coût rendu : 5 = un total sans détail · 7 = chaque frais listé, avec source datée ou la mention « non vérifié », frais oubliés nommés · 10 = à ±5 % d'un devis réel.
3. Revente : 5 = un seul chiffre tiré d'annonces · 7 = fourchette appuyée sur des ventes conclues (nombre, source), prix d'achat maximal déduit · 10 = écart mesuré à ±10 % sur un échantillon de ventes.
4. Risque : 5 = un score seul · 7 = chaque point dit pourquoi et combien, plus ce que le score ne voit pas et la vérification à faire · 10 = historique officiel vérifié.
5. Reproductibilité : 5 = chiffres impossibles à refaire · 7 = les commandes et le fichier d'entrée redonnent les chiffres du rapport sur la branche principale · 10 = automatisé et testé.
6. Fraîcheur et couverture : 5 = annonces non revérifiées · 7 = tête de classement revérifiée le jour même avec la date, nombre d'annonces par pays, manques dits · 10 = trois pays alimentés chaque jour.

## Essais (date | sujet | levier changé | notes par axe : décision, coût, revente, risque, reproductibilité, fraîcheur | regard neuf | verdict humain | décision)
2026-12-10 | top hebdo v1 (PR #43 et #50) | première version | 5, 6, 4, 7, 4, 6 → niveau 4 | sous-agent verificateur, rôle marchand | en attente | à reprendre
2026-12-10 | top hebdo v2 | chiffres refaits sur la branche principale (ventes réelles #47, frais vérifiés #27), config versionnée, en-tête « décision en 30 secondes », plafonds de prix, coût ligne par ligne, couverture par pays, suivi hebdo | 6, 7, 6, 7, 7, 6 → niveau 6 | second verificateur, sans contexte | en attente | garder, un tour de plus
2026-12-10 | top hebdo v3 | règle « à suivre / à acheter » alignée sur l'en-tête, colonne « marge au cas bas » sur ventes conclues, Supra sortie du classement faute de relecture, libellés corrigés | estimation provisoire, non renotée par un regard neuf : 7, 7, 6, 7, 7, 6 → niveau 6 | pas de regard neuf (3 tours atteints) | en attente | livré

## Échecs (date | ce qui a fait baisser la note | à la place)
2026-12-10 | Un avis révisé ajouté en bas du rapport sans réécrire l'en-tête : l'en-tête disait « mérite un déplacement », la suite « pas à 5 000 € » | toute révision commence par l'en-tête
2026-12-10 | Rapport figé sur une branche alors que l'outil changeait le même jour : 4 marges sur 4 non reproductibles deux heures plus tard | recalculer sur la branche principale juste avant de publier, et versionner la config (taux de change)
2026-12-10 | Marge annoncée sur des prix d'annonces (8 241 €) alors que les ventes conclues donnent 4 365 € | montrer les deux et décider sur le cas bas
2026-12-10 | Une annonce classée 2e alors que sa dernière copie lisible datait de sept semaines | annonce non relue dans la semaine = hors classement
2026-12-10 | Tableau du classement passé à 15 colonnes pour porter les deux reventes : dur à lire sur téléphone | prochain gain : deux tableaux courts ou une fiche par voiture

## Ce qui a marché (candidats à `methodes/`)
- En-tête de quatre lignes : combien à acheter, combien à suivre, à quel prix, quoi vérifier avant de bouger. Axe décision 5 → 6 puis 7 estimé.
- Tableau « marge selon le prix payé » à deux reventes (ventes conclues, annonces) : donne le prix d'ouverture de la négociation.
- Config versionnée à côté du rapport : reproductibilité 4 → 7, vérifiée par rejeu.
- Réutiliser les autres rôles au lieu de refaire : crible des risques (#29), comparatif transport (#31), barèmes (#5), ventes (#6).

## Oublis de l'auditeur non traités (pour la suite)
- Revente : aucun écart mesuré entre estimation et ventes réelles sur un échantillon ; délai de revente non chiffré. Bloque l'axe revente à 6. Dépend de #6 et #21.
- Fraîcheur : une seule source (Car & Classic), 0 annonce d'Espagne, pas d'eBay. Bloque l'axe fraîcheur à 6. Dépend de #28, #9, #11.
- Suivi d'une semaine sur l'autre : base posée, le premier vrai comparatif sera celui du 14/12.
- 16 plaques anglaises non croisées avec l'historique MOT (#13).

## Défauts de l'outil vus en faisant le rapport (hors de ma zone)
- `score` : la revente par annonces comparables ignore les ventes conclues dès 4 comparables (#41 ou #6).
- `score` : une réplique d'Evolution II est comparée aux vraies (#41).
- `import` puis `score` : 13 annonces changent entre le premier et le second passage (#41).
- `top` n'affiche ni la revente ni le coût rendu : le rapport doit lire la base pour ces colonnes.

## Décisions
2026-12-10 | Règle de tri du top hebdo | tranchée par un sous-agent expert-cote (modèle Fable), fye ayant demandé de ne plus lui soumettre les choix métier | Retenu : « à suivre » = marge avant travaux ≥ 2 000 € et ≥ 20 % du coût rendu, revente sur ≥ 4 annonces comparables ou ≥ 3 ventes conclues, risque < 30, annonce relue dans la semaine ; « à acheter » = en plus, prix sous le plafond prudent (marge avant travaux ≥ 0 avec la médiane des ventes conclues) | Raisons : les deux reventes divergent du simple au double ; 20 % couvre les frais de revente non comptés et l'erreur de ±20 % des repères « dont Royaume-Uni » ; la clause « comparables réels » exclut la Celica sans jugement au cas par cas | Écarté : ne montrer que les « à acheter » (top vide, plafond fondé sur 4 ventes surtout de 1.8) ; seuil à 1 000 € (dans le bruit des prix d'annonces) ; déduire la provision (contraire à la règle « bénéfice avant travaux ») | À revoir si : un modèle atteint 5 ventes françaises à gauche, « à acheter » vide 4 lundis de suite, première revente réelle à plus de 10 % de l'estimation, frais de revente comptés par l'outil.
