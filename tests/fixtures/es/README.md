# Pages de test espagnoles

Un fichier par site, au format de ce que le marque-page « + Vroum » envoie (`capture`), avec le résultat attendu (`attendu`).

Ces fichiers sont **reconstitués** : la mise en page et les libellés viennent de fiches réelles lues le 10/12/2026
(coches.net, Milanuncios, Wallapop, coches.com, Autocasión ; pour AutoScout24.es et motor.es, seuls les libellés des listes ont pu être lus),
mais la voiture, le prix et le texte sont des exemples. Aucune page n'a été copiée.

Pour les remplacer par de vraies captures : mets `"garder_captures": true` dans `config.json`, ouvre une annonce de chaque site,
clique sur « + Vroum » ; le fichier arrive dans `captures/` (hors dépôt). Copie-le ici en retirant le texte du vendeur dont tu n'as pas besoin,
ajoute le bloc `attendu`, et le test `Espagne.test_fiches` le prendra tout seul.
