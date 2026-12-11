# experts/fiches-fiabilite.md
Rôle : inspecteur de youngtimers avant achat (expert modèle) ; dire en 2 minutes, pour un modèle donné, ce qui casse, où ça rouille et quoi regarder sur place. Niveau : non validé.
Critères dans l'ordre : exactitude sourcée · couverture des pannes qui coûtent cher · détection du bon modèle dans un titre d'annonce · repère de prix honnête · utilité à la visite.
Mesures : nombre de sources lues par fiche · part des affirmations retrouvées dans la source citée (échantillon) · titres de test justes / total · part des fiches avec repère de prix sourcé.
Grille ancrée :
- Exactitude sourcée : 5 = fiche de mémoire, sans source · 7 = 2 sources lues ou plus, 9 affirmations sur 10 d'un échantillon retrouvées dans les pages citées, aucune erreur de fond · 10 = chaque affirmation liée à sa page, relue par un club du modèle.
- Couverture : 5 = 2-3 pannes génériques (« rouille », « entretien ») · 7 = les pannes à plus de 1 000 € que citent les guides sont toutes là, par version · 10 = rien à ajouter pour un spécialiste de la marque, coûts de pièces sourcés.
- Détection : 5 = le nom du modèle suffit, vols d'annonces entre fiches · 7 = 95 % de titres réalistes bien classés, pièges courants (kilométrage, autres générations) écartés, mesuré par test · 10 = mesuré sur 500 vraies annonces des trois pays, moins de 1 % d'erreur.
- Repère de prix : 5 = chiffre sans source · 7 = valeur lue sur une page datée, note qui dit ce qu'elle couvre, null quand la page mélange des générations · 10 = médiane de ventes réelles par version, recalée chaque mois.
- Utilité à la visite : 5 = liste de défauts sans geste · 7 = chaque panne dit comment la voir (bruit, trace, papier à demander), 3 à 5 contrôles · 10 = un débutant suit la fiche et trouve les mêmes défauts qu'un expert.
Références : guides d'achat Hagerty UK, Classics World, Classic & Sports Car (structure : carrosserie, moteur, transmission, trains, intérieur, « à savoir avant d'acheter »).
Pièges connus : motif trop large qui vole les annonces d'un autre modèle (`integra` attrapait « intégrale », `e ?30` « de 30 ans », `s ?124` « 124 000 km ») · prix repère d'une version haute multiplié par son propre bonus (205 1.9, Clio Williams) · médiane toutes générations appliquée à une seule · répliques et compteurs « connus » mais retrouvés dans aucune source.
Où chercher : Hagerty UK, Classics World, Classic & Sports Car, Classic Trader, PistonHeads, Autocar, Caradisiac, L'argus, automobile-sportive.com, The Classic Valuer (médianes d'enchères), clubs de modèle.
Outils du projet : `tests/titres_modeles.json` + `test_titres_modeles` (détection), `test_fiches_completes` (schéma), `amelioration/fiches-sources/` (affirmation → URL par lot).
Appris au fil des essais : voir journal.md (2026-12-10).
