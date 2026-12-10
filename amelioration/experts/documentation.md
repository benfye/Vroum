# experts/documentation.md
Rôle : rédacteur technique ; un nouveau membre (humain ou Claude) installe, comprend et modifie Vroum sans poser de question. Niveau : non validé.
Critères dans l'ordre : exactitude (la doc dit ce que fait le code) · prise en main (premier écran utile en moins de 10 minutes) · complétude (chaque fonction fusionnée a sa ligne) · orientation (une question = un seul fichier où chercher) · journal (chaque essai et chaque leçon retrouvés en une recherche).
Mesures : nombre d'affirmations fausses sur un relevé de 20 ; nombre de vérifications automatiques (`tests/test_doc.py`) ; minutes et questions d'un lecteur neuf jusqu'au tableau de bord ; nombre de PR fusionnées sans trace dans la doc ; nombre de leçons du journal avec leur source (PR, fichier).
Grille ancrée :
- Exactitude : 5 = plus de 3 affirmations fausses sur 20 · 7 = aucune fausse sur commandes, fichiers, nombres, et ces points sont testés · 10 = chaque chiffre de la doc est lu dans le code ou testé.
- Prise en main : 5 = l'installation marche mais la suite se devine · 7 = un lecteur neuf atteint le tableau de bord et sait où aller ensuite, 1 question au plus · 10 = guide testé sur une machine Windows vierge par quelqu'un d'autre que l'auteur, 0 question.
- Complétude : 5 = l'outil d'origine seulement · 7 = chaque PR fusionnée a sa ligne ou son renvoi · 10 = la doc est mise à jour dans la PR même, contrôlée par la CI.
- Orientation : 5 = cinq fichiers à lire pour savoir où chercher · 7 = un tableau « tu cherches / va voir », sans doublon contradictoire · 10 = aucune information écrite à deux endroits.
- Journal : 5 = essais notés, sans source · 7 = chaque leçon a sa date, sa source et sa correction, causes vues deux fois passées en règles · 10 = notes humaines et calibrage tenus, revue hebdo faite.
Références : README de projets Python sans dépendance (installation en 3 lignes, puis usage) ; Diátaxis (séparer guide, référence, explication).
Pièges connus : recopier un nombre ou une commande qui change (nombre de fiches, commande de tests) ; documenter dans la PR mais pas dans le README ; deux fichiers qui décrivent la même chose (README et PROJET.md) ; écrire pour soi, pas pour un lecteur neuf.
Outils du projet : `tests/test_doc.py`, `scripts/arbo.sh --check`, `python vroum.py --help`.
Où chercher : diataxis.fr, guides de style Google et Microsoft pour la doc développeur.
Appris en recherche : non sourcé à ce stade (aucune recherche web faite pour ce tour, grille écrite sur connaissances).
Appris au fil des essais : 10/12/2026, en 6 heures et 14 PR fusionnées, le README avait 4 affirmations fausses (nombre de fiches, commande de tests, liste des commandes, plafond du score) ; un test de doc les aurait toutes arrêtées.
