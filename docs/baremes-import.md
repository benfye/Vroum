# Barèmes d'import : coût rendu en France

Vérifié le 10/12/2026. Les valeurs vivent dans `DEFAUT` (`vroum_lib/config.py`) ; ce tableau dit d'où elles viennent.
« Non vérifié » = aucune source officielle trouvée ou consultable ce jour-là.

**Pour qui vaut ce calcul** : réglage `statut_acheteur` de `config.json`, `"particulier"` (défaut) ou `"societe"` (assujettie à la TVA).

| | Particulier | Société |
|---|---|---|
| TVA d'import (Royaume-Uni) | payée et comptée dans le coût | déduite, non comptée ([BOFiP BOI-TVA-SECT-90-20-20 § 370](https://bofip.impots.gouv.fr/bofip/13268-PGP.html/identifiant=BOI-TVA-SECT-90-20-20-20250514), 14/05/2025) |
| Droits de douane | comptés | comptés |
| TVA à la revente, voiture importée du Royaume-Uni | aucune | sur tout le prix de vente, jamais sur la marge (même BOFiP, § 90 et § 360) : 5,5 % en collection ([BOI-TVA-SECT-90-40 § 1](https://bofip.impots.gouv.fr/bofip/1285-PGP.html/identifiant=BOI-TVA-SECT-90-40-20250514), 14/05/2025), sinon 20 % |
| TVA à la revente, voiture achetée en France ou en Espagne | aucune | 20 % sur la marge seulement (CGI art. 297 A), hypothèse : le vendeur est un particulier |

Vroum retire cette TVA de la marge et l'écrit dans le détail. Limites : seul le Royaume-Uni est traité comme pays hors UE (comme pour la douane), et la page « Meilleures offres » ne sait pas repérer une voiture modifiée. Le taux de 20 % à la revente d'une voiture importée hors collection découle du régime général, le texte ne le dit pas mot pour mot : à faire confirmer par ton comptable.

| Frais | Valeur dans Vroum | Statut | Source et date |
|---|---|---|---|
| Droits de douane, Royaume-Uni, hors collection | 10 % de (prix + transport) | Vérifié | [douane.gouv.fr, « Achat d'un véhicule à l'étranger »](https://www.douane.gouv.fr/fiche/achat-dun-vehicule-letranger-ou-dans-un-dom-com), mise à jour du 05/02/2021. Réduits ou nuls seulement avec une preuve d'origine préférentielle : non appliqué. |
| TVA à l'import, hors collection | 20 % de (prix + transport + droits) | Vérifié | Même fiche ; assiette : CGI art. 292 ([BOFiP BOI-TVA-SECT-90-70 § 50](https://bofip.impots.gouv.fr/bofip/1294-PGP.html/identifiant=BOI-TVA-SECT-90-70-20250514), 14/05/2025). |
| Import en collection (position 9705) | 5,5 % de TVA, droits exonérés | Vérifié | CGI art. 278-0 bis, I ; [BOFiP BOI-TVA-SECT-90-40 § 20](https://bofip.impots.gouv.fr/bofip/1285-PGP.html/identifiant=BOI-TVA-SECT-90-40-20250514), 14/05/2025. |
| Critères collection en douane | 30 ans et non modifiée | Vérifié, incomplet dans le code | Plus de 30 ans, caractéristiques d'origine, modèle dont la production a cessé : [réponse ministérielle QE 27094](https://www.assemblee-nationale.fr/dyn/14/questions/QANR5L14QE27094.pdf), JO du 13/08/2013. Le troisième critère n'est pas testé ; la douane tranche au cas par cas. |
| Certificat 846 A | 0 € | Vérifié | Délivré par la douane après paiement, exigé pour la carte grise : fiche douane ci-dessus et [service-public F1925](https://www.service-public.gouv.fr/particuliers/vosdroits/F1925), 19/06/2026. |
| Espagne : douane | 0 € | Vérifié | Quitus fiscal à demander au service des impôts : [service-public F20992](https://www.service-public.gouv.fr/particuliers/vosdroits/F20992), 30/09/2026. |
| Attestation FFVE, véhicule importé | 90 € | Vérifié (était 75 €) | [ffve.org, « Ce qui change au 1er octobre »](https://www.ffve.org/actualite/ce-qui-change-au-1er-octobre/), 08/09/2026 : 90 € TTC pour un véhicule importé ou sans carte grise française, 75 € avec carte grise française en ligne. |
| Carte grise, taxe régionale | CV × tarif régional, moitié prix à partir de 10 ans | Formule vérifiée (était un forfait de 350 €) | CIBS art. L. 421-42 (plafond 60 €/CV) et L. 421-45 (demi-tarif) : [BOFiP BOI-AIS-MOB-10-20-30 § 120 à 160](https://bofip.impots.gouv.fr/bofip/13925-PGP.html/identifiant=BOI-AIS-MOB-10-20-30-20240710), 10/07/2024. |
| Tarif du cheval fiscal | 55,40 € par défaut (moyenne métropolitaine 2026), réglable | Non vérifié | Moyenne et tarifs publiés par Que Choisir le 30/01/2026, non officiels : de 42 € (Hauts-de-France) à 60 € (7 régions sur 13) ; Île-de-France 54,95, Auvergne-Rhône-Alpes 43. Plafond légal : 60 €. |
| Carte grise, taxe fixe et acheminement | 11 € + 2,76 € | Vérifié | [service-public F19211](https://www.service-public.gouv.fr/particuliers/vosdroits/F19211), vérifiée le 08/09/2026. |
| Chevaux fiscaux par défaut | 9 CV | Hypothèse | À remplacer par la puissance fiscale réelle (champ `cv` de l'annonce ou de la fiche). |
| Malus CO2 | 0 € | Vérifié | Nul pour une 1re immatriculation avant le 01/01/2015, décote de 100 % à partir de 181 mois : [fiche service-public F35947, lue sur sa copie justice.fr](https://www.justice.fr/fiche/taxe-emissions-co2-vehicules-tourisme-malus-co2), 21/02/2026. Malus au poids : non vérifié. |
| Contrôle technique, Royaume-Uni | 80 € (absent avant) | Règle vérifiée, prix non vérifié | À faire en France sauf contrôle fait dans l'UE : [fiche service-public, lue sur sa copie justice.fr](https://www.justice.fr/fiche/on-faire-controle-technique-etranger), 29/04/2026. Exigé pour la carte grise collection (voitures de 1960 ou après) : F1925. Prix libre. Délai « moins de 6 mois » non confirmé. |
| Adaptation volant à droite | 300 € | Non vérifié | Aucun barème. L'immatriculation d'un volant à droite ne peut pas être refusée : [réponse ministérielle QE 112864](https://questions.assemblee-nationale.fr/dyn/12/questions/QANR5L12QE112864.pdf), JO du 06/02/2007. |
| Transport | Royaume-Uni 1 200 €, Espagne 900 €, Allemagne 900 € | Non vérifié | Pas de barème officiel : devis à fournir (voir la tâche logistique). Allemagne : haut de la fourchette camion 400 à 900 € de [motorsactu.com](https://motorsactu.com/importer-voiture-allemagne-vers-france-demarches-couts/), 12/05/2026. Belgique 600 €, Pays-Bas 800 €, Italie 1 100 € : estimations calées sur cette fourchette et la distance jusqu'à Paris (300, 500 et 850 km) ; pour l'Italie, plaques de transit italiennes environ 200 € avec assurance si tu la ramènes toi-même ([eplaque.fr](https://www.eplaque.fr/import-export-vehicule/importer-voiture-italie), 13/05/2024). |
| Homologation hors collection | 250 € (certificat de conformité) | Non vérifié | Prix fixé par chaque constructeur. Sans certificat, il faut une réception à titre isolé à la Dreal ([service-public F20992](https://www.service-public.gouv.fr/particuliers/vosdroits/F20992), 30/09/2026), nettement plus chère : non chiffrée ici. |
| Voiture modifiée | 10 % + 20 %, pas d'attestation FFVE | Vérifié | La collection exige les caractéristiques d'origine (QE 27094 et F1925 ci-dessus). |
| 30 ans tout juste | alerte affichée | Hypothèse | Vroum compte par année ; la douane regarde la date de 1re immatriculation. Écart possible entre 5,5 % et 32 %. |

## Corée du Sud (ajout du 12/12/2026, issue #189)

Pays tiers comme le Royaume-Uni : douane, certificat 846 A, contrôle technique français. Volant à gauche. Les valeurs vivent dans `DEFAUT` (`vroum_lib/config.py`).

| Frais | Valeur dans Vroum | Statut | Source et date |
|---|---|---|---|
| Plus de 30 ans, d'origine | 5,5 % de TVA, droits exonérés, attestation FFVE | Vérifié | Mêmes textes que pour le Royaume-Uni (position 9705, CGI art. 278-0 bis). |
| Moins de 30 ans : droits | 10 % ; 0 % si la voiture est fabriquée en Corée et que l'exportateur signe la déclaration d'origine (champ `origine_preferentielle` de l'annonce) | Vérifié pour la règle, 0 % non appliqué par défaut | Accord UE-Corée : déclaration d'origine par tout exportateur jusqu'à 6 000 €, au-delà exportateur agréé ; [Access2Markets, accord UE-Corée du Sud](https://trade.ec.europa.eu/access-to-markets/fr/content/accord-de-libre-echange-ue-coree-du-sud), lu le 12/12/2026. Une Mercedes ou une BMW vendue en Corée n'est pas d'origine coréenne : 10 %. |
| Moins de 30 ans : homologation | 3 000 € (réception à titre isolé) | Non vérifié | Une version du marché coréen n'a pas de certificat de conformité européen : réception à titre isolé à la Dreal ([service-public F20992](https://www.service-public.gouv.fr/particuliers/vosdroits/F20992), 30/09/2026). Prix : ordre de grandeur prudent, aucun barème. |
| Transport | 3 700 € | Non vérifié | Fret roulier Corée-Europe environ 2 200 € et 100 € jusqu'au port coréen ([mobile.md, calculateur import KR](https://mobile.md/en/tools/import-kr), lu le 12/12/2026, moyennes ±7 %) ; manutention, papiers d'export et radiation, transitaire au port d'arrivée et camion Anvers ou Bremerhaven vers la France : environ 1 400 €, estimation. À remplacer par un devis. |
| Conteneur au lieu du roulier | + 600 € | Non vérifié | Conteneur 1 200 à 4 000 USD contre 800 à 2 500 USD en roulier ([shglobalauto.com](https://shglobalauto.com/blog/shipping-used-car-from-korea), 26/04/2026). |
| Change | 1 € = 1 435,29 KRW au 10/12/2026, mis à jour chaque jour par la BCE | Vérifié | Taux de référence BCE, [copie Banca d'Italia du 10/12/2026](https://www.bancaditalia.it/compiti/operazioni-cambi/cambio/cambi_rif_20261210). |

**Ce qu'on y trouve** : les voitures japonaises n'ont pu être importées en Corée qu'à partir de juillet 1999 ([Toyota, 75 ans d'histoire](https://www.toyota-global.com/company/history_of_toyota/75years/text/leaping_forward_as_a_global_corporation/chapter4/section3/item1_f.html)) : presque aucune JDM des années 90 sur place. Les allemandes vendues neuves en Corée (W124, 190, E34, W126) entrent dans les fiches existantes.

**Annonces** : ajout à la main seulement. Encar interdit aux robots ses pages d'annonces (`/cars/detail/` dans son robots.txt, lu le 12/12/2026) : marque-page dans ton navigateur, jamais de collecte automatique. KCar autorise la lecture mais ne vend presque que des voitures récentes. Le marque-page lit le pays (`.kr`, encar, kcar), le prix en 만원 (dix mille wons) et les mots coréens courants (벤츠 = Mercedes, 클래스, 시리즈, 만km).

**Sites d'annonces vérifiés le 12/12/2026 (issue #191)**

| Site | Équivalent | robots.txt et conditions | Usage dans Vroum |
|---|---|---|---|
| Bobaedream (bobaedream.co.kr) | leboncoin des voitures, particuliers et pros | robots.txt ouvert à tous sauf Amazonbot ; conditions (art. 11 ③) : pas de copie ni de réutilisation des contenus sans accord | Lecture d'une annonce comme un visiteur, marque-page ; on garde prix, année, km et lien, jamais texte ni photo |
| Danggeun / Karrot (daangn.com) | leboncoin généraliste | robots.txt bloque Claude-User, Claude-SearchBot et ClaudeBot sur tout le site | Marque-page à la main par un humain seulement |
| Encar | le plus gros site auto | `/cars/detail/` interdit aux robots | Marque-page à la main seulement |
| KB Chachacha | site auto d'une banque | pas de robots.txt lisible le 12/12 ; voitures récentes de pros | Non utilisé |

**Sondage Bobaedream du 12/12/2026** (rubrique 수입차, voitures importées d'avant 2000, change 1 435,29 KRW) : 48 annonces en tout, dont 16 Mercedes, 4 BMW, 5 Porsche, 2 Skyline GT-R (R33, R34). La moitié est « prix sur demande » (상담). Prix affichés des cibles : W124 E220 de 1995, 1 800 만원 (12 541 €) ; W126 300 SEL de 1989, 3 000 만원 (20 902 €) ; 190 E 2.6, 2 890 만원 (20 135 €). Seule annonce sous 9 000 € : une W210 E280 de 06/1997 à 990 만원 (6 898 €), pas encore 30 ans et sans fiche dans Vroum. Les vieilles allemandes se vendent en Corée comme pièces de collection : **aucune annonce dans le budget**, la Corée ne vaut que pour une affaire ponctuelle repérée à la main.

## Japon (ajout du 12/12/2026, issue #193)

Pays tiers comme le Royaume-Uni et la Corée : douane, certificat 846 A, contrôle technique français. Volant à droite (décote de revente comptée). Les valeurs vivent dans `DEFAUT` (`vroum_lib/config.py`).

| Frais | Valeur dans Vroum | Statut | Source et date |
|---|---|---|---|
| Plus de 30 ans, d'origine | 5,5 % de TVA, droits exonérés, attestation FFVE | Vérifié | Mêmes textes que pour le Royaume-Uni (position 9705, CGI art. 278-0 bis). En 2026 : construite en 1996 ou avant. |
| Moins de 30 ans : droits | 10 % ; 0 % possible pour une voiture fabriquée au Japon avec la preuve d'origine (champ `origine_preferentielle`) | Règle vérifiée, 0 % non appliqué par défaut | Accord UE-Japon : déclaration d'origine de l'exportateur ou « connaissance de l'importateur » ([Access2Markets](https://trade.ec.europa.eu/access-to-markets/en/content/eu-japan-economic-partnership-agreement), lu le 12/12/2026). L'accord prévoit la fin progressive du droit de 10 % sur les voitures japonaises ; calendrier non vérifié, et une preuve d'origine est rare pour une voiture d'occasion : 10 % par prudence. |
| Moins de 30 ans : homologation | 3 000 € (réception à titre isolé) | Non vérifié | Version du marché japonais sans certificat de conformité européen : réception à titre isolé à la Dreal ([service-public F20992](https://www.service-public.gouv.fr/particuliers/vosdroits/F20992), 30/09/2026). |
| Transport | 3 000 € | Non vérifié | Fret roulier environ 1 200 $ (Nagoya-Le Havre) et 1 100 à 3 500 $ tout compris selon le mode, 43 à 52 jours de mer ([courtage-expertise-auto.fr](https://www.courtage-expertise-auto.fr/combien-coute-le-transport-d-une-voiture-du-japon-en-france/), lu le 12/12/2026) ; soit environ 1 200 € de bateau, plus les frais de l'exportateur (enchère, radiation, camion jusqu'au port), le transitaire au port d'arrivée et le camion vers la France : environ 1 800 €, estimation. Total 3 000 €. À remplacer par un devis d'exportateur. |
| Change | 1 € = 174,42 JPY au 11/12/2026, mis à jour chaque jour par la BCE | Vérifié | [Taux de référence BCE](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml). |

**Ce qu'on y trouve** : le seul vrai réservoir de JDM. Les JDM cotées sont déjà chères chez les marchands japonais (Eunos Roadster 1990 vers 16 000 $, Mark II GX81 vers 13 000 $, [jdmbuysell.com](https://www.jdmbuysell.com/ad/goo-net-1990-eunos-goonetexchange-0504203a30241020w001/), 2026). Aux enchères, les modèles moins courus restent bas : Celica 1995-1999 adjugées 200 000 à 730 000 ¥ ([drom.ru, statistiques d'enchères](https://www.drom.ru/world/japan/toyota/celica/), lu le 12/12/2026). Avec 9 000 € rendus, l'adjudication doit rester vers 5 000 € : Celica, MR2 AW11, Mark II atmosphérique. Supra MK4, Skyline et RX-7 dépassent : section « Hors budget » de l'onglet Enchères.

**Lots** : ajout à la main seulement (`site/encheres.jsonl`, `pays` « JP », `devise` « JPY », prix en yens). Les prix des enchères USS ne se lisent qu'avec un compte d'exportateur ; aucune collecte automatique.

## Frais non comptés (à ajouter toi-même si tu les paies)

Aucun n'a de barème officiel ; les montants sont des estimations du regard neuf du 10/12/2026, non sourcées.

| Frais | Ordre de grandeur | Quand |
|---|---|---|
| Déclarant en douane ou transitaire, formalités d'export côté Royaume-Uni | 100 à 300 € | Royaume-Uni, si tu ne déclares pas toi-même |
| Réception à titre isolé | 500 à 1 500 € | Moins de 30 ans sans certificat de conformité |
| Marge de change de la banque | 1 à 3 % du prix | Paiement en livres (Vroum applique le taux BCE sans marge) |
| Plaques et immatriculation provisoire WW | 30 à 60 € | Tout import |
| Contrôle technique en France pour une voiture d'Espagne | 80 € | Si le contrôle espagnol n'est plus valable |
| Radiation en Espagne, plaques de transit, assurance du transport | 50 à 200 € | Selon le vendeur et le transporteur |
| Malus au poids | non vérifié | Voitures récentes et lourdes seulement |
