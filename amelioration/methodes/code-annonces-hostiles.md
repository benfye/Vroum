# methodes/code-annonces-hostiles.md
Pour quoi : tout code qui lit des annonces saisies à la main ou venues d'un site (site/build.py, importers, marque-page).
Recette à copier :
1. Une fonction `valider(annonce)` à l'entrée : champs requis, type de chaque champ, nombres strictement positifs et finis, année et pays dans une liste ou des bornes nommées. Elle lève une exception métier (`AnnonceEcartee`) dont le message dit la vraie cause.
2. La boucle qui traite le lot attrape cette exception par annonce, et en dernier filet toute autre exception, en gardant le titre et la raison. Le lot ne tombe jamais.
3. Un dictionnaire de cas hostiles dans les tests (objet vide, mauvais type, prix nul, négatif, infini, texte avec devise, pays inconnu, année hors bornes, ligne JSON illisible, doublon) et un dictionnaire de cas incomplets mais chiffrables. Un test vérifie que chaque hostile est écarté avec une raison, un autre que chaque toléré donne un résultat juste.
4. Faire jouer par un relecteur sans contexte 15 cas qu'il invente lui-même : il en trouve que l'auteur n'a pas imaginés.
Pourquoi ça marche : robustesse du site passée de 3 à 5 puis 7 (10/12/2026, tests/test_site.py) ; le prix 0 n'arrive plus en tête de page, « gb » ne perd plus ses taxes d'import.
Sources : grille « robustesse d'un code » du skill amelioration-continue (5 = cas normal, 7 = cas limites listés, 10 = 20 cas hostiles sans plantage).
Limites : ne protège pas d'une configuration mal typée, ni d'une fiche modèle abîmée (elles sortent en « erreur imprévue »).
