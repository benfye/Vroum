# journal.md
## Essais
2026-12-10 | V1 aperçu, 35 annonces Car & Classic (Prelude, 190) | première version | marge, risque, fiches | regard neuf : non fait (provisoire) | verdict humain : en attente | garder
## Échecs
2026-12-10 | Prix de 205 GTI jugés « trop beaux » contre un repère de cote de voitures en bel état | alerte prix assouplie quand la revente vient d'un repère (confiance faible)
2026-12-10 | 190 2.5-16 Evolution (135 000 €) comptée comme comparable d'une 2.5-16 normale | version Evolution séparée, voitures modifiées exclues des comparables
## Calibrage
## Règles
## Prompts

## Essais : 2026-12-10 | site V3 | photos + bénéfice vs marché FR + filtre 9 000 € | lisibilité meilleure offre 7, clarté du pourquoi 7, confiance 6 (repères FR peu nombreux), sobriété 7 | regard neuf : passe à part, barre d'échelle redondante avec les 3 cases → retirée | verdict humain : en attente | décision : publié
## Échecs : 2026-12-10 | marge V2 incluait 2 000 € de travaux d'office → presque tout négatif | à la place : bénéfice avant travaux, travaux affichés à part
## Essais : 2026-12-10 | sources espagnoles (7 sites par le marque-page) + coûts Espagne | lecture par libellés du texte visible, transport par zone, CT selon ITV, rapport DGT | couverture des sources 6 (pages de test reconstituées, pas encore de capture réelle), coût rendu 6 (transport non officiel) | regard neuf : non fait | verdict humain : en attente | décision : PR
## Échecs : 2026-12-10 | « 1995 259.000 km » lu comme 995 259 000 km (l'espace pris pour un séparateur de milliers) | à la place : nombre espagnol sans espace comme séparateur
## Échecs : 2026-12-10 | les sites espagnols bloquent la lecture hors navigateur : JSON-LD et données cachées non vérifiés | à la place : on ne lit que le texte visible, et `garder_captures` enregistre de vraies captures pour les tests
## Essais : 2026-12-10 | Espagne, tour 1 de la boucle | prix (exclusions avant et après le montant, « contado » prime sur les données cachées), km (le plus grand), année (dates parasites retirées), 6 alertes propres à l'Espagne, listes refusées par défaut, sources à l'écran | avant → après : lecture 5 → 7 (18 → 35 cas justes sur 38), coût 6 → 7, risque 5 → 7, couverture 6 → 6, fiabilité 6 → 7 | regard neuf : sous-agent sans contexte, notes « avant » de lui, notes « après » de moi (provisoires) | verdict humain : en attente | décision : arrêt, la couverture ne montera qu'avec de vraies captures
## Échecs : 2026-12-10 | premier prix de la page pris pour le prix (acompte, facture, prix financé placé avant) : 10 prix faux sans avertissement sur 38 cas | à la place : exclusions par le mot voisin, et alerte « plusieurs prix » quand rien n'est étiqueté
## Échecs : 2026-12-10 | ITV supposée annuelle pour une matrícula histórica : contrôle technique oublié à tort | à la place : pas de déduction si « histórica » figure dans l'annonce
## Échecs : 2026-12-10 | restent faux : prix barré sans libellé (« 9.900 € 9.000 € »), bloc d'annonces voisines placé avant le prix | l'alerte « plusieurs prix » les signale, pas de correction sûre sans capture réelle
