# Barèmes d'import : coût rendu en France

Vérifié le 10/12/2026. Les valeurs vivent dans `DEFAUT` (`vroum_lib/config.py`) ; ce tableau dit d'où elles viennent.
« Non vérifié » = aucune source officielle trouvée ou consultable ce jour-là.

| Frais | Valeur dans Vroum | Statut | Source et date |
|---|---|---|---|
| Droits de douane, Royaume-Uni, hors collection | 10 % de (prix + transport) | Vérifié | [douane.gouv.fr, « Achat d'un véhicule à l'étranger »](https://www.douane.gouv.fr/fiche/achat-dun-vehicule-letranger-ou-dans-un-dom-com), mise à jour du 05/02/2021. Réduits ou nuls seulement avec une preuve d'origine préférentielle : non appliqué. |
| TVA à l'import, hors collection | 20 % de (prix + transport + droits) | Vérifié | Même fiche ; assiette : CGI art. 292 ([BOFiP BOI-TVA-SECT-90-70 § 50](https://bofip.impots.gouv.fr/bofip/1294-PGP.html/identifiant=BOI-TVA-SECT-90-70-20250514), 14/05/2025). |
| Import en collection (position 9705) | 5,5 % de TVA, droits exonérés | Vérifié | CGI art. 278-0 bis, I ; [BOFiP BOI-TVA-SECT-90-40 § 20](https://bofip.impots.gouv.fr/bofip/1285-PGP.html/identifiant=BOI-TVA-SECT-90-40-20250514), 14/05/2025. |
| Critères collection en douane | 30 ans et non modifiée | Vérifié, incomplet dans le code | Plus de 30 ans, caractéristiques d'origine, modèle dont la production a cessé : [réponse ministérielle QE 27094](https://www.assemblee-nationale.fr/dyn/14/questions/QANR5L14QE27094.pdf), JO du 13/08/2013. Le troisième critère n'est pas testé ; la douane tranche au cas par cas. |
| Certificat 846 A | 0 € | Vérifié | Délivré par la douane après paiement, exigé pour la carte grise : fiche douane ci-dessus et [service-public F1925](https://www.service-public.gouv.fr/particuliers/vosdroits/F1925), 19/06/2026. |
| Espagne : douane | 0 € | Vérifié | Quitus fiscal à demander au service des impôts : [service-public F20992](https://www.service-public.gouv.fr/particuliers/vosdroits/F20992), 30/09/2026. |
| Attestation FFVE, véhicule importé | 90 € | Vérifié (était 75 €) | [ffve.org, « Ce qui change au 1er octobre »](https://www.ffve.org/actualite/ce-qui-change-au-1er-octobre/), 08/09/2026 : 90 € TTC pour un véhicule importé ou sans carte grise française, 75 € avec carte grise française en ligne. |
| Carte grise, taxe régionale | CV × 60 €, moitié prix à partir de 10 ans | Formule vérifiée (était un forfait de 350 €) | CIBS art. L. 421-42 (plafond 60 €/CV) et L. 421-45 (demi-tarif) : [BOFiP BOI-AIS-MOB-10-20-30 § 120 à 160](https://bofip.impots.gouv.fr/bofip/13925-PGP.html/identifiant=BOI-AIS-MOB-10-20-30-20240710), 10/07/2024. |
| Tarif de ta région en 2026 | 60 € par défaut | Non vérifié | Île-de-France 54,95, Auvergne-Rhône-Alpes 43, Hauts-de-France 42, Pays de la Loire 51, Nouvelle-Aquitaine 58… : relevé Que Choisir du 30/01/2026, non officiel. |
| Carte grise, taxe fixe et acheminement | 11 € + 2,76 € | Non vérifié | Simulateur service-public en maintenance le 10/12/2026 ; montants de Que Choisir, 30/01/2026. |
| Chevaux fiscaux par défaut | 9 CV | Hypothèse | À remplacer par la puissance fiscale réelle (champ `cv` de l'annonce ou de la fiche). |
| Malus CO2 | 0 € | Vérifié | Nul pour une 1re immatriculation avant le 01/01/2015, décote de 100 % à partir de 181 mois : [fiche service-public F35947](https://www.justice.fr/fiche/taxe-emissions-co2-vehicules-tourisme-malus-co2), 21/02/2026. Malus au poids : non vérifié. |
| Contrôle technique, Royaume-Uni | 80 € (absent avant) | Règle vérifiée, prix non vérifié | À faire en France sauf contrôle fait dans l'UE : [fiche service-public](https://www.justice.fr/fiche/on-faire-controle-technique-etranger), 29/04/2026. Exigé pour la carte grise collection (voitures de 1960 ou après) : F1925. Prix libre. Délai « moins de 6 mois » non confirmé. |
| Adaptation volant à droite | 300 € | Non vérifié | Aucun barème. L'immatriculation d'un volant à droite ne peut pas être refusée : [réponse ministérielle QE 112864](https://questions.assemblee-nationale.fr/dyn/12/questions/QANR5L12QE112864.pdf), JO du 06/02/2007. |
| Transport | Royaume-Uni 1 200 €, Espagne 900 € | Non vérifié | Pas de barème officiel : devis à fournir (voir la tâche logistique). |
