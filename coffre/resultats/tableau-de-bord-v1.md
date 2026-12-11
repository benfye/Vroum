# Tableau de bord, V1 (11/12/2026)
- Quoi : deux pages. « Gestion » (`site/gestion.html`) : suivi de chaque voiture par étape, fiche, dépenses réelles, vente, journal, comptes, solde entre associés. « Annonces à appeler » (`site/tableau.html`) : ordre de traitement, risque à côté du bénéfice, prix d'achat maximum, écarts entre relevés. Tâches #55, #66, #61, #62.
- Mesures : 15 calculs de gestion testés (node), 30 tests Python sur le classement et les pages ; parcours complet joué dans un navigateur (3 voitures, achat, travaux au-dessus de la réserve, vente, export, import, fichier illisible) sans erreur ; aucun défilement horizontal à 375 et 1100 px.
- Notes du panel (annonces à appeler, tour 1, six regards) : 5 à 6 sur 10. Tour 2 corrigé mais non renoté. Page de gestion : pas encore notée par le panel, verdict de fye en attente.
- Choix : données de gestion dans le navigateur, jamais sur la page publique ; partage par fichier exporté.
- Non couvert : synchronisation automatique entre associés, documents et photos par voiture, liste des papiers par pays, guide de la loi (lot 2), TVA sur la marge.
- Leçon : « dashboard de suivi » voulait dire gérer nos voitures, pas classer des annonces de plus. La première version est partie sur les annonces et a coûté un tour.
