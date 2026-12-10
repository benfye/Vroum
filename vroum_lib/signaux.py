"""Signaux d'alerte (arnaque, papiers, état, kilométrage) et points forts.

Chaque règle : (code, gravité, poids, message, motif regex sur texte normalisé).
Gravité : "bloquant" (on écarte), "fort", "moyen", "faible".
"""
import re
from datetime import date

from .extract import normaliser

REGLES = [
    # --- Arnaques classiques (FR / EN / ES)
    ("paiement-douteux", "bloquant", 60, "Mode de paiement typique d'arnaque (mandat, Western Union, coupons, crypto, acompte avant visite)",
     r"mandat cash|western ?union|moneygram|transcash|paysafecard|coupons? pcs|neosurf|bitcoin|crypto|acompte avant|virement (bancaire )?avant|cartes? cadeaux?|gift cards?|(deposit|payment) before (viewing|inspection|collection|delivery|shipping)|pago por adelantado|senal antes de ver|reserva con transferencia|transferencia antes"),
    ("vendeur-absent", "bloquant", 55, "Vendeur « à l'étranger », « muté » ou « militaire » qui propose d'expédier la voiture",
     r"(je suis|actuellement|currently|estoy) (a l'etranger|en mission|abroad|overseas|en el extranjero|fuera de espana)|(travaille|vis|habite) a l'etranger|work(ing)? (abroad|overseas|offshore)|mute a l'etranger|militaire en mission|ship(ping)? (the car )?to you|livraison (par|via) (transporteur|un transporteur)|envio (a domicilio|del coche)|agence de transport s'occupe|escrow|sequestre"),
    ("contact-hors-site", "fort", 25, "Demande de contact uniquement par e-mail ou WhatsApp, hors de la plateforme",
     r"(contact|contactez|contactar|reply|repondre).{0,25}(uniquement|only|solo|seulement)(?:(?!pas de|no ).){0,15}(mail|e-mail|whatsapp|sms)|whatsapp uniquement|solo whatsapp|email only"),
    # --- Papiers / statut
    ("epave-ou-categorie", "bloquant", 60, "Véhicule déclaré épave ou sinistré (VGA/VE, Cat S/N/C/D, salvage, siniestro total)",
     r"\bvga\b|\bvei\b|gravement endommage|vehicule endommage|epave|\bcat ?[scdn]\b(?!')|category ?[abscdn]\b|salvage|write ?off|written off|total loss|economiquement irreparable|siniestro total|siniestrad[oa]|baja definitiva"),
    ("sans-papiers", "bloquant", 50, "Papiers manquants ou à refaire (sans carte grise, no V5, export only, sin papeles)",
     r"sans (carte grise|papiers|cg)|pas de carte grise|no v5c?|without v5|no logbook|export only|sin papeles|sin documentacion|documentacion pendiente|papiers (en cours|perdus)|carte grise (perdue|en cours)"),
    ("gage-opposition", "fort", 30, "Gage, opposition ou financement en cours mentionné",
     r"(?<!non )\bgage\b(?! de (serieux|qualite|confiance))|opposition|outstanding finance|finance outstanding|embargo|reserva de dominio"),
    # --- Kilométrage
    ("km-non-garanti", "fort", 30, "Kilométrage non garanti, compteur changé ou TMU",
     r"(km|kilometrage|compteur) (non garanti|inconnu|change|remplace)|compteur (change|remplace|bloque)|\btmu\b|true mileage unknown|mileage (unknown|unverified|to be confirmed|not (warranted|guaranteed|verified))|(can't|cannot|can not|unable to) (verify|warrant|guarantee|confirm|prove) (the )?(mileage|miles)|kilometrage (a confirmer|inverifiable|non certifie)|ne peux pas (garantir|prouver|certifier) le kilometrage|no puedo garantizar (el kilometraje|los kilometros)|clocked|kilometraje (no garantizado|desconocido)|cuentakilometros cambiado"),
    # --- État mécanique / caisse
    ("non-roulante", "fort", 30, "Ne roule pas, moteur HS ou à restaurer entièrement",
     r"ne (demarre|roule) (pas|plus)|non roulante|moteur (hs|casse|serre)|a restaurer|pour pieces|spares or repairs|non ?runner|project car|needs (restoration|engine)|no arranca|para piezas|para restaurar|motor roto|averiad[oa]"),
    ("joint-culasse", "fort", 25, "Joint de culasse ou surchauffe évoqués",
     r"joint de culasse|head gasket|junta de culata|surchauffe|overheat|se calienta"),
    ("rouille", "moyen", 18, "Rouille ou corrosion mentionnée",
     r"rouille|corrosion|corrode|\brust|rusty|oxido|oxidacion|perforation"),
    ("accident", "moyen", 18, "Accident, choc ou réparation de carrosserie mentionné",
     r"accidente|accident|\bchoc\b|crash|accidentad[oa]|golpe|(?<!un)damaged|repaired (front|rear|after)"),
    ("modifiee", "moyen", 15, "Voiture modifiée (les collectionneurs veulent l'origine ; peut aussi bloquer le statut collection)",
     r"preparee|modifiee|\bswap\b|kit turbo|rabaissee|tuning|\bstance\b|drift|(?<!un)modified|track car|replica|replique|reproduction|preparad[oa]|modificad[oa]|tuneado"),
    ("ct-defavorable", "moyen", 15, "Contrôle technique / MOT / ITV défavorable ou expiré",
     r"(ct|controle technique) (defavorable|a refaire|contre-visite|expire)|contre[- ]visite|no mot(?! (required|needed))|mot (expired|failed)|without mot|sans (ct|controle technique)|pas de ct|itv (caducada|desfavorable|pasada no)|sin itv"),
    ("replique", "fort", 30, "Réplique ou version transformée (« replica », « look GTI », « tribute ») : ce n'est pas la version annoncée, vérifier le type sur la carte grise et le numéro de série",
     r"replica|replique|\btribute\b|evocation|recreation|look ?alike|\bclone\b|(gti|m3|williams|cosworth|16s) (look|conversion|kit)|look (gti|m3|williams|cosworth)|badgee? (gti|m3)|homenaje"),
    ("soudures", "fort", 30, "Soudures à prévoir ou tôle pourrie : la structure est atteinte, demander un devis de carrossier avant de calculer la marge",
     r"welding (repairs? )?(is |are |will be |will likely be )?(required|needed)|needs? (some |a bit of |a little )?welding|require[sd]? welding|\brot\b|rotten|pourri|soudures? a (prevoir|faire|reprendre)|a ressouder|plancher (perce|troue)|bas de caisse (perces?|troues?|a refaire)|corrosion perforante|podrid[oa]|necesita soldadura"),
    ("vendeur-non-titulaire", "fort", 30, "Le vendeur n'est pas le titulaire de la carte grise : exiger la présence du titulaire ou une procuration écrite avec sa pièce d'identité",
     r"(registered|logbook|v5c?)( owner| keeper)? (is|in|under) my (late )?(aunt|uncle|father|mother|dad|mum|brother|sister|friend|wife|husband|son|daughter)|not in my name|selling (it )?(on behalf of|for) (a|my)|pour le compte d|carte grise (est )?au nom de (mon|ma)|pas a mon nom|vends pour (un|une|mon|ma) |a nombre de mi |vendo (por encargo|para un|para mi)"),
    ("import-japon", "moyen", 12, "Import japonais : la vie de la voiture au Japon ne se vérifie pas et les compteurs y sont souvent reculés avant l'export ; demander la feuille d'enchères et le certificat d'export avec le kilométrage",
     r"\beunos\b|\befini\b|\bjdm\b|japanese import|import japonais|import(ed|e|ee)? (du|from|de|desde) (japon|japan)|imported (to|into) (the )?uk|fresh import|ex[- ]japan|importad[oa] de japon"),
    ("compteur-en-panne", "moyen", 12, "Compteur ou totalisateur en panne : le kilométrage n'est plus enregistré de façon fiable",
     r"(trip (counter|meter)|odometer|speedo(meter)?|compteur|totalisateur)[^.;!?]{0,20}(inoperative|not working|doesn't work|broken|faulty|stopped working|intermittent|\bhs\b|en panne|ne fonctionne)|cuentakilometros (roto|no funciona)"),
    ("immobilisation", "moyen", 12, "Voiture restée longtemps à l'arrêt : joints, freins, essence et pneus à reprendre, prévoir une remise en route",
     r"(stored|parked|standing|sat|laid up|off the road|dry stored) for (nearly |over |about |almost |the last |the past )?(\d+|several|many|a long|some) (years|time)|barn find|sortie de grange|recommission|remise en route|immobilisee? depuis|n'a pas roule depuis|a l'arret depuis|parad[oa] (desde|durante)|lleva (\d+ )?anos parad"),
    ("vendu-en-letat", "moyen", 12, "Vendue en l'état, sans garantie : aucun recours après l'achat, tout se vérifie avant de payer",
     r"vendue? en l'etat|sold as seen|sold as is\b|as is where is|no (warranty|guarantee) (of any kind|given|implied)|sans aucune garantie|se vende tal cual|sin garantia"),
    ("defaut-declare", "moyen", 12, "Défaut déclaré et non réparé (voyant allumé, bruit non diagnostiqué) : faire chiffrer la réparation",
     r"(abs|airbag|engine|srs|eml|check engine|management) (warning )?light (is |has )?(on|illuminated|recently illuminated)|warning light (is )?(on|illuminated)|voyant (abs|moteur|airbag)[^.;!?]{0,15}allume|testigo[^.;!?]{0,20}encendido|knocking (noise|from)|bruit (suspect|anormal)|ruido extrano"),
    ("mot-dispense", "faible", 8, "Dispensée de MOT (plus de 40 ans au Royaume-Uni) : aucun contrôle indépendant récent, demander un MOT volontaire ou des photos du dessous",
     r"mot exc?empt|exempt from (an )?mot|tax and mot exc?empt|no mot (required|needed)"),
    ("peinture-recente", "faible", 8, "Peinture refaite récemment : elle peut cacher mastic et soudures, demander les photos avant peinture",
     r"(full|recent|fresh|complete|bare metal) respray|resprayed|repeinte?( entierement| recemment| integralement)|peinture (neuve|refaite|recente)|recien pintad[oa]|repintad[oa]"),
    ("km-affiche", "faible", 5, "Kilométrage « affiché » ou « indiqué » : formule qui évite de le garantir, à faire confirmer par l'historique",
     r"\b(showing|displaying|indicated|shows) [\d., ]*\d ?k? ?(miles|km|kilometres)|indicated mileage|(miles|km|kilometres) (shown|indicated|showing)|km affiches|kilometrage affiche"),
    ("urgence", "faible", 8, "Vente pressée (« urgent », « cause départ ») : levier de négociation, mais aussi méthode d'arnaque",
     r"urgent|cause depart|demenagement|must go|quick sale|\burge\b|necesito vender"),
    ("boite-auto", "faible", 0, "Boîte automatique (souvent moins recherchée en collection)",
     r"boite (auto|automatique)|automatic (gearbox|transmission)|\bautomatic\b|cambio automatico"),
]

POINTS_FORTS = [
    ("historique", 12, "Historique / factures / carnet mentionnés",
     r"carnet|factures|historique (complet|limpide)|suivi complet|full (service )?history|\bfsh\b|service history|libro de (mantenimiento|revisiones)|facturas"),
    ("premiere-main", 8, "Première main ou peu de propriétaires",
     r"premiere main|1ere main|un seul proprietaire|(?<!\d)1 proprietaire|one owner|(?<!\d)1 owner|single owner|unico (dueno|propietario)|primera mano"),
    ("origine", 8, "État d'origine revendiqué",
     r"d'origine|etat d'origine|original (condition|paint)|peinture d'origine|unmodified|totalmente original|estado original"),
    ("ct-ok", 5, "Contrôle technique / MOT / ITV récent",
     r"ct (ok|vierge|recent|a jour)|controle technique (ok|vierge|recent)|long mot|mot (until|till|to) |12 months mot|itv (pasada|al dia|recien)"),
    ("collection", 4, "Carte grise collection ou attestation FFVE",
     r"carte grise collection|cg collection|ffve|historic vehicle|tax exempt|vehiculo historico"),
]


NEGATIONS = re.compile(r"\b(pas|aucun|aucune|jamais|sans|zero|no|not|never|nunca|sin|ningun|ninguna|non|free|ni|nor)\b[^.;!?,]{0,20}$")
APRES = re.compile(r"^(e?s|ed)?[- ]free\b")  # « rust free », « accident-free »


RESUME_RELEVE = re.compile(r"\d{3,4} ?cc\s*·")  # « 2300cc · Petrol · 88,500 miles · Manual · RHD »


def _trouve(motif, texte):
    """Extrait de l'annonce si le motif apparaît sans négation (« aucune rouille », « no rust », « rust free »), sinon None."""
    for m in re.finditer(motif, texte):
        avant = texte[max(0, m.start() - 30):m.start()]
        if not NEGATIONS.search(avant) and not APRES.match(texte[m.end():m.end() + 8]):
            return _extrait(texte, m)
    return None


def _extrait(texte, m, marge=35):
    """Le passage de l'annonce qui déclenche le signal : c'est la preuve montrée à l'acheteur."""
    debut, fin = max(0, m.start() - marge), min(len(texte), m.end() + marge)
    return ("…" if debut else "") + texte[debut:fin].strip() + ("…" if fin < len(texte) else "")


def _texte(annonce):
    brut = (annonce.get("titre") or "") + " " + (annonce.get("description") or "")
    return normaliser(brut.replace("\u2019", "'").replace("\u2018", "'"))


def analyser(annonce, fiche=None, valeur_marche_eur=None, confiance_forte=True):
    """Renvoie (alertes, points_forts) ; chaque élément est un dict."""
    texte = _texte(annonce)
    alertes, forts = [], []

    for code, gravite, poids, message, motif in REGLES:
        extrait = _trouve(motif, texte)
        if extrait:
            alertes.append({"code": code, "gravite": gravite, "poids": poids, "message": message, "extrait": extrait})
    for code, bonus, message, motif in POINTS_FORTS:
        extrait = _trouve(motif, texte)
        if extrait:
            forts.append({"code": code, "bonus": bonus, "message": message, "extrait": extrait})

    prix = annonce.get("prix_eur")
    # --- Prix anormalement bas par rapport au marché
    if prix and valeur_marche_eur:
        ratio = prix / valeur_marche_eur
        if not confiance_forte:
            if ratio < 0.25:
                alertes.append({"code": "prix-tres-bas", "gravite": "moyen", "poids": 15,
                                "message": f"Prix à {ratio:.0%} du repère de cote : vérifier l'état réel (repère approximatif, peu d'annonces comparables)"})
        elif ratio < 0.30:
            alertes.append({"code": "prix-irreel", "gravite": "bloquant", "poids": 60,
                            "message": f"Prix à {ratio:.0%} de la valeur de marché : quasi certainement une arnaque ou une épave"})
        elif ratio < 0.50:
            alertes.append({"code": "prix-tres-bas", "gravite": "fort", "poids": 35,
                            "message": f"Prix à {ratio:.0%} de la valeur de marché : trop beau pour être vrai tant qu'on n'a pas vu la voiture et les papiers"})

    # --- Cohérence kilométrage / âge
    annee, km = annonce.get("annee"), annonce.get("km")
    if annee and km:
        age = max(1, date.today().year - annee)
        par_an = km / age
        if par_an < 2500 and not any(f["code"] == "historique" for f in forts):
            alertes.append({"code": "km-faible-non-prouve", "gravite": "moyen", "poids": 15,
                            "message": f"{par_an:,.0f} km/an seulement, sans historique mentionné : exiger les factures et les CT/MOT pour prouver le kilométrage".replace(",", " ")})
        elif par_an > 30000:
            alertes.append({"code": "km-tres-eleve", "gravite": "faible", "poids": 8,
                            "message": f"{par_an:,.0f} km/an en moyenne : usure importante probable".replace(",", " ")})
        if km % 10000 == 0 and km >= 50000:
            alertes.append({"code": "km-rond", "gravite": "faible", "poids": 5,
                            "message": "Kilométrage parfaitement rond : approximatif ou inventé, à faire préciser"})
    if km and annonce.get("pays") == "GB" and annonce.get("km_unite") == "km":
        alertes.append({"code": "compteur-km-uk", "gravite": "moyen", "poids": 10,
                        "message": "Compteur en kilomètres sur une voiture vendue au Royaume-Uni : import probable (Japon, Irlande), l'historique MOT ne couvre que la période britannique"})
    if not km:
        alertes.append({"code": "km-absent", "gravite": "moyen", "poids": 10, "message": "Kilométrage absent de l'annonce"})
    if not annee:
        alertes.append({"code": "annee-absente", "gravite": "faible", "poids": 5, "message": "Année absente de l'annonce"})

    # --- Qualité de l'annonce
    desc = annonce.get("description") or ""
    if len(desc) < 150 and RESUME_RELEVE.search(desc):
        alertes.append({"code": "description-non-lue", "gravite": "faible", "poids": 0,
                        "message": "Seul le résumé du relevé est connu : les signaux du texte n'ont pas pu être cherchés, relire l'annonce complète"})
    elif len(desc) < 150:
        alertes.append({"code": "annonce-courte", "gravite": "faible", "poids": 8,
                        "message": "Description très courte : vendeur peu transparent ou annonce copiée"})
    photos = annonce.get("photos")
    if photos is not None and photos < 4:
        alertes.append({"code": "peu-photos", "gravite": "moyen", "poids": 12,
                        "message": f"{photos} photo(s) seulement : demander dessous, bas de caisse, compteur, carte grise"})

    # --- Vendeur eBay
    note = annonce.get("vendeur_note")
    if note is not None and note < 97:
        alertes.append({"code": "vendeur-note", "gravite": "moyen", "poids": 15,
                        "message": f"Évaluations du vendeur à {note:.1f} % positives"})

    # --- Hors période de la fiche
    if fiche and annee and not (fiche["annees"][0] - 1 <= annee <= fiche["annees"][1] + 1):
        alertes.append({"code": "hors-periode", "gravite": "faible", "poids": 5,
                        "message": f"Année {annee} hors de la période connue ({fiche['annees'][0]}-{fiche['annees'][1]}) : vérifier le modèle exact"})

    # --- Réputation spécifique au modèle
    if fiche:
        for p in fiche.get("problemes", []):
            if p["gravite"] == "critique":
                alertes.append({"code": "point-critique-modele", "gravite": "info", "poids": 0,
                                "message": "À vérifier (point critique du modèle) : " + p["texte"]})
    return alertes, forts
