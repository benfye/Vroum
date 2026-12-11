# Carte des besoins : tableau de bord achat-revente

Établie le 10/12/2026 (tâche #55). Elle liste ce qui bloque ou coûte de l'argent à quelqu'un qui se lance dans l'achat-revente de youngtimers (France, Royaume-Uni, Espagne, revente en France), étape par étape, puis ce que le tableau de bord doit faire pour chaque problème.

**Comment lire.** V = valeur pour fye et Jerem (1 à 5). E = effort (1 = une demi-journée, 5 = plusieurs semaines). R = ce que ça coûte si on l'oublie (1 = gêne, 5 = perte d'argent ou problème avec la loi). « Où » : `public` = peut aller sur la page GitHub Pages ; `privé` = jamais sur la page publique (outil local ou dépôt privé). « Lot » renvoie à `plans/tableau-de-bord.md`.

**Sources.** Deux recherches du 10/12/2026 : textes officiels (tableau du § Loi) et guides du métier (L'argus, Hagerty, Classic Trader, Caroom, Corpay). Ce qui n'a pas pu être lu sur une source officielle est écrit « non vérifié » et ne doit pas servir à décider.

## 1. Repérer

| Problème réel | Besoin | V | E | R | Où | Lot | Déjà là |
|---|---|---|---|---|---|---|---|
| Trop d'annonces, on rate celle qui compte | Classement de priorité, les 3 à 5 annonces à traiter d'abord en gros, avec le pourquoi | 5 | 2 | 3 | public | 1 | page « Meilleures offres » (tri par bénéfice seul) |
| Relevés à la main, données vite périmées | Collecte qui se met à jour seule depuis les sources autorisées (API eBay, CSV déposés), date du relevé visible | 5 | 4 | 3 | public | 5 | `quotidien.py` (#28), clés eBay manquantes (#11) |
| Une bonne affaire part en 48 h | Alertes : nouvelle annonce, baisse de prix, annonce disparue | 4 | 2 | 3 | public | 1 puis 5 | `baisses_depuis` dans l'outil local |
| La même voiture sur trois sites | Doublons écartés | 3 | 3 | 2 | public | 5 | #12 |
| Prix d'appât 30 à 40 % sous la cote ([L'argus](https://www.largus.fr/actualite-automobile/voiture-doccasion-acheter-sans-vous-faire-arnaquer-5478379.html)), photos volées ([Hagerty](https://hagerty.com/media/buying-and-selling/5-tips-to-spot-a-classic-car-scam-online/comment-page-2)) | Signal « trop beau » affiché à côté du classement, jamais une mise en avant sans le risque | 5 | 2 | 5 | public | 1 | `signaux.py` (#14), crible #29 |
| Des acheteurs cherchent déjà un modèle | Rapprocher les demandes d'achat des annonces | 3 | 2 | 1 | public | fait | onglet Acheteurs (PR 44, 48, 53) |

## 2. Évaluer

| Problème réel | Besoin | V | E | R | Où | Lot | Déjà là |
|---|---|---|---|---|---|---|---|
| Frais d'import sous-estimés | Coût rendu en France détaillé, chaque frais avec sa source et sa date | 5 | 3 | 5 | public | fait | `docs/baremes-import.md` (#5) |
| Prix affiché pris pour un prix de vente | Revente calée sur des ventes conclues, écart mesuré | 5 | 4 | 4 | public | fait en partie | #6 (276 ventes) |
| Compteur rajeuni ([L'argus](https://www.largus.fr/actualite-automobile/voiture-doccasion-acheter-sans-vous-faire-arnaquer-5478379.html)), accident caché ([Classic Trader](https://www.classic-trader.com/fr/risques-associes-a-lachat-dune-voiture-ancienne)) | Historique officiel croisé : MOT au Royaume-Uni, HistoVec en France | 5 | 3 | 5 | privé (plaques) | 7 | `mot.py` sans identifiants (#13) |
| Fausse version, réplique, châssis cloné ([Hagerty](https://hagerty.com/media/market-trends/hagerty-insider/fakes-frauds-and-forgeries-illegality-in-the-collector-car-market/comment-page-2)) | Par modèle : comment reconnaître la vraie version (numéros, options) | 4 | 3 | 5 | public | 7 | fiches modèles (#7) |
| Marge qui tient à un seul chiffre fragile | Confiance affichée : repère sourcé ou simple estimation | 4 | 1 | 4 | public | 1 | note de source dans chaque offre |

## 3. Contacter, voir, négocier

| Problème réel | Besoin | V | E | R | Où | Lot | Déjà là |
|---|---|---|---|---|---|---|---|
| Acompte demandé avant d'avoir vu la voiture, excuse du vendeur à l'étranger ([Caroom](https://www.caroom.fr/guide/importation/comment-verifier-mandataire/eviter-arnaques/acompte), [Hagerty](https://hagerty.com/media/buying-and-selling/5-tips-to-spot-a-classic-car-scam-online/comment-page-2)) | Règle affichée : aucun paiement avant d'avoir vu la voiture, le numéro de série et la carte grise | 5 | 1 | 5 | public | 2 | non |
| Rouille masquée par une peinture fraîche ([Hagerty UK, 11/06/2026](https://www.hagerty.co.uk/articles/how-to-buy-yourself-a-great-classic-car/)) | Liste de contrôle de visite par modèle, imprimable, à cocher sur téléphone | 4 | 2 | 4 | public | 2 | `a_verifier` des fiches |
| On ne sait plus qui a appelé quel vendeur ni ce qui a été dit | Fiche par voiture : étape, responsable, notes, prix proposé | 5 | 3 | 3 | privé | 3 | non (#20 prévoit la table) |
| Pas de prix plafond en tête pendant la négociation | Prix d'achat maximum pour garder la marge visée, calculé | 4 | 1 | 3 | public | 1 | calculable depuis l'offre |

## 4. Payer et acheter

| Problème réel | Besoin | V | E | R | Où | Lot | Déjà là |
|---|---|---|---|---|---|---|---|
| Faux séquestre, faux transitaire, virement instantané irréversible ([Classic Trader](https://www.classic-trader.com/fr/risques-associes-a-lachat-dune-voiture-ancienne), [Caroom](https://www.caroom.fr/guide/importation/comment-verifier-mandataire/eviter-arnaques/acompte)) | Liste « paiement sûr » et arnaques connues | 5 | 1 | 5 | public | 2 | non |
| Papiers pas au nom du vendeur, voiture gagée, crédit non soldé (UK) | Liste des papiers à contrôler avant de payer, par pays | 5 | 2 | 5 | public | 2 | étapes d'import de la page |
| Espèces au-delà du plafond | Rappel du plafond (voir § Loi, ligne 13) | 3 | 1 | 4 | public | 2 | non |

## 5. Rapatrier

| Problème réel | Besoin | V | E | R | Où | Lot | Déjà là |
|---|---|---|---|---|---|---|---|
| Devis de transport très variables, transporteur payé d'avance qui disparaît | Comparatif des options et devis réels par voiture | 4 | 2 | 3 | privé (devis) | 3 | `docs/logistique/` (#31) |
| Voiture « quelque part » entre deux pays | Étape « en transport » avec date prévue et échéance | 3 | 2 | 2 | privé | 3 | non |

## 6. Papiers et immatriculation

| Problème réel | Besoin | V | E | R | Où | Lot | Déjà là |
|---|---|---|---|---|---|---|---|
| Suite d'étapes longue (douane 846 A ou quitus, FFVE, contrôle technique, ANTS) avec des délais courts | Échéancier par voiture : étape faite, à faire, date limite | 5 | 3 | 4 | privé | 3 | étapes génériques dans chaque offre |
| Règle qui change (prix FFVE, tarif carte grise) | Chaque règle datée, date de dernière vérification visible, alerte quand elle a plus de 6 mois | 4 | 2 | 4 | public | 2 | `docs/baremes-import.md` |

## 7. Remise en état

| Problème réel | Besoin | V | E | R | Où | Lot | Déjà là |
|---|---|---|---|---|---|---|---|
| Travaux qui dérapent (sellerie, chromes, carrosserie : [Hagerty UK](https://www.hagerty.co.uk/articles/how-to-buy-yourself-a-great-classic-car/)) | Budget travaux prévu contre dépensé, par voiture, alerte au dépassement | 5 | 3 | 4 | privé | 4 | réserve travaux estimée |
| Factures éparpillées | Documents et photos rattachés à la voiture | 3 | 3 | 2 | privé | 3 | non |

## 8. Revendre

| Problème réel | Besoin | V | E | R | Où | Lot | Déjà là |
|---|---|---|---|---|---|---|---|
| Voiture qui ne part pas (la durée de vente se compte parfois en années : [Hagerty](https://www.hagerty.com/media/?p=738)) | Jours en stock par voiture, alerte au-delà d'un seuil, baisse de prix proposée | 5 | 2 | 4 | privé | 4 | non |
| Où vendre, à quel prix, quelle saison | Canaux de revente et leur coût | 3 | 2 | 2 | public | 6 | #21 |
| Litige après la vente (vice caché, version contestée) | Dossier de vente : annonce honnête, état décrit, pièces remises, à garder | 4 | 2 | 5 | privé | 3 | non |

## 9. Compter

| Problème réel | Besoin | V | E | R | Où | Lot | Déjà là |
|---|---|---|---|---|---|---|---|
| On ne sait pas ce qu'une voiture a vraiment rapporté | Coût réel contre coût estimé, marge réalisée, par voiture | 5 | 3 | 4 | privé | 4 | #20 |
| Argent bloqué dans le stock | Trésorerie immobilisée et durée de détention | 4 | 2 | 3 | privé | 4 | non |
| Quel modèle, quelle source rapporte | Bilan par modèle et par source ; l'écart estimé/réel recale le calcul | 4 | 2 | 3 | privé | 4 | non |
| Deux associés, des apports inégaux | Ce que chacun a mis et repris, solde entre associés | 5 | 2 | 4 | privé | 4 | non |
| TVA sur la marge calculée voiture par voiture, pertes non compensées (§ Loi, ligne 4) | Marge par opération prête pour la comptabilité | 3 | 2 | 4 | privé | 4 | non |

## 10. Travailler à deux

| Problème réel | Besoin | V | E | R | Où | Lot | Déjà là |
|---|---|---|---|---|---|---|---|
| Deux personnes sur la même voiture, ou personne | Responsable par voiture, prochaine action datée | 4 | 2 | 3 | privé | 3 | issues GitHub pour le code seulement |
| Décision oubliée (« pourquoi on ne l'a pas prise ? ») | Journal des décisions par voiture | 3 | 2 | 2 | privé | 3 | non |
| L'autre n'est pas prévenu | Notifications (Discord déjà branché) sans donnée sensible dans le message | 3 | 2 | 2 | privé | 6 | `discord.yml` pour les tâches |

## Loi et fiscalité (lecture du 10/12/2026)

Ce tableau n'est pas un conseil juridique. Avant la première revente, un rendez-vous avec un expert-comptable reste la bonne dépense.

| N° | Sujet | Ce que dit la source | Source | Statut |
|---|---|---|---|---|
| 1 | Particulier ou marchand | Acheter des biens pour les revendre est une activité imposable à déclarer (cotisations, inscription) ; revendre sa propre voiture ne l'est pas. Aucun nombre officiel de ventes par an n'a été trouvé. | [impots.gouv, fiche « vente de mes biens »](https://www.impots.gouv.fr/sites/default/files/media/1_metier/1_particulier/EV/1_declarer/141_autres_revenus/eco-collabo-fiscal-vente-biens.pdf) (revenus 2025, lue le 11/12/2026) ; Code de commerce L110-1 non lu | Vérifié, sauf le seuil (aucun) |
| 2 | Micro-entreprise | Vente de marchandises : 203 100 € de chiffre d'affaires par an. Franchise de TVA : 85 000 € (93 500 € majoré). | [economie.gouv.fr](https://www.economie.gouv.fr/entreprises/gerer-sa-micro-entreprise/micro-entreprise-que-se-passe-t-il-quand-le-seuil-de-chiffre-daffaires-est-depasse), page du 25/02/2026 | Vérifié |
| 3 | Livre de police | Registre des objets mobiliers (description, provenance, vendeur, prix, paiement), déclaration préalable en préfecture (cerfa 11733), conservé 5 ans ; sans registre 6 mois et 30 000 €. | [entreprendre F39552](https://entreprendre.service-public.gouv.fr/vosdroits/F39552), 24/04/2026 | Vérifié |
| 4 | TVA sur la marge | Taxe sur (prix de vente − prix d'achat), voiture par voiture ; une perte ne se déduit pas d'un gain ; sans justificatif d'achat, TVA sur le prix total. Une voiture importée de hors Union européenne (Royaume-Uni) est exclue du régime de la marge. | [BOFiP BOI-TVA-SECT-90-20-20](https://bofip.impots.gouv.fr/doctrine/BOI-TVA-SECT-90-20-20) § 90, 110, 140, 210, en vigueur depuis le 14/05/2025 | Vérifié |
| 5 | Plus-value du particulier | Les automobiles sont exonérées de la taxe sur les plus-values de biens meubles ; pas si on les achète pour les revendre. | Fiche impots.gouv du n° 1 | Vérifié |
| 6 | Papiers de la vente | Certificat de situation administrative de moins de 15 jours ; cerfa 15776 en 2 exemplaires ; déclaration de cession sur l'ANTS dans les 15 jours ; code de cession valable 15 jours ; contrôle technique de moins de 6 mois. | [service-public F31611](https://www.service-public.gouv.fr/particuliers/vosdroits/F31611), vérifiée le 13/10/2026 | Vérifié |
| 7 | Garanties du vendeur | Vices cachés pour tout vendeur, particulier compris : 2 ans après la découverte, 20 ans au plus. Garantie de conformité si le vendeur est professionnel : 2 ans, défaut présumé 1 an pour une occasion. | [F11007](https://www.service-public.gouv.fr/particuliers/vosdroits/F11007), 25/11/2025 ; [F11094](https://www.service-public.gouv.fr/particuliers/vosdroits/F11094), 17/08/2026 | Vérifié |
| 8 | Import d'Espagne | Pas de douane ; quitus fiscal au service des impôts. | [service-public F20992](https://www.service-public.gouv.fr/particuliers/vosdroits/F20992), 30/09/2026 (voir `docs/baremes-import.md`) | Vérifié |
| 9 | Import du Royaume-Uni | 10 % de droits puis 20 % de TVA ; en collection (30 ans, état d'origine, modèle plus fabriqué) 5,5 % de TVA sans droits ; certificat 846 A remis par la douane. Droits réduits ou nuls avec une preuve d'origine préférentielle : non vérifié. | [douane.gouv.fr](https://www.douane.gouv.fr/fiche/achat-dun-vehicule-letranger-ou-dans-un-dom-com) (page du 05/02/2021, ancienne), BOFiP (voir `docs/baremes-import.md`) | Vérifié en partie |
| 10 | Carte grise collection | 30 ans, modèle plus fabriqué, non modifiée ; attestation FFVE (90 € pour un véhicule importé) ; contrôle technique tous les 5 ans. | [service-public F1925](https://www.service-public.gouv.fr/particuliers/vosdroits/F1925), 19/06/2026 ; [ffve.org](https://www.ffve.org/actualite/ce-qui-change-au-1er-octobre/), 08/09/2026 | Vérifié |
| 11 | Malus | Malus CO2 et malus au poids nuls pour une première immatriculation avant le 01/01/2015. | [service-public F35950](https://www.service-public.gouv.fr/particuliers/vosdroits/F35950?lang=fr), 01/03/2026 | Vérifié |
| 12 | Zones à faibles émissions | Les ZFE restent en vigueur (suppression annulée par le Conseil constitutionnel le 21/05/2026). Une voiture d'avant 1997 n'a pas de vignette ; pour une voiture de collection, la règle dépend de la ville. | [ecologie.gouv.fr](https://www.ecologie.gouv.fr/politiques-publiques/zones-faibles-emissions-zfe), 08/12/2026 ; [F33371](https://www.service-public.gouv.fr/particuliers/vosdroits/F33371), 04/12/2026 | Vérifié |
| 13 | Espèces | Plafond de 1 000 € quand l'une des parties est un professionnel ; pas de plafond entre deux particuliers hors activité professionnelle. | [BOFiP BOI-CF-CPF-30-30](https://bofip.impots.gouv.fr/doctrine/BOI-CF-CPF-30-30) | Vérifié |

Sujets du juriste repris le 11/12/2026 dans l'assistant papiers (`data/papiers.json`, rubrique 05 de `site/gestion.html`, issue #59) : réception à titre isolé ou certificat de conformité (F20992, vérifié), assurance frontière depuis le Royaume-Uni et certificat W garage réservé aux professionnels, interdit à l'étranger (douane, F22637, vérifiés), rétractation de 14 jours en vente à distance par un professionnel (F10485, vérifié). Restent non vérifiés : TVA d'un achat à un professionnel espagnol, plaques d'export des pays de départ, lutte contre le blanchiment, données personnelles d'un fichier de vendeurs.

## Ce que font les outils des négociants (référence, on garde la méthode)

Suivi par numéro de série, jours en stock et rapport de vieillissement, chaque euro de remise en état imputé à la voiture, coût réel = achat + remise en état, écritures à la vente, prix répercutés sur les sites d'annonces, photos ([Corpay, 07/01/2026](https://www.corpay.com/en-NZ/resources/blog/what-is-dealer-management-system-dms)). Aucun outil propre aux voitures de collection n'a été trouvé.

## Ce que la recherche n'a pas trouvé

Durée moyenne de détention et marge brute par voiture chez un marchand de youngtimers, coût d'une inspection avant achat, prix à jour d'un rapport d'historique. Ces chiffres viendront de nos propres achats (lot 4).
