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
     r"mandat cash|western ?union|moneygram|transcash|paysafecard|coupon pcs|neosurf|bitcoin|crypto|acompte avant|deposit before (viewing|inspection)|pago por adelantado|senal antes de ver|reserva con transferencia"),
    ("vendeur-absent", "bloquant", 55, "Vendeur « à l'étranger », « muté » ou « militaire » qui propose d'expédier la voiture",
     r"(je suis|actuellement|currently|estoy) (a l'etranger|en mission|abroad|overseas|en el extranjero|fuera de espana)|mute a l'etranger|militaire en mission|ship(ping)? (the car )?to you|livraison (par|via) (transporteur|un transporteur)|envio (a domicilio|del coche)|agence de transport s'occupe|escrow|sequestre"),
    ("contact-hors-site", "fort", 25, "Demande de contact uniquement par e-mail ou WhatsApp, hors de la plateforme",
     r"(contact|contactez|contactar|reply|repondre).{0,25}(uniquement|only|solo|seulement).{0,15}(mail|e-mail|whatsapp|sms)|whatsapp uniquement|solo whatsapp|email only"),
    # --- Papiers / statut
    ("epave-ou-categorie", "bloquant", 60, "Véhicule déclaré épave ou sinistré (VGA/VE, Cat S/N/C/D, salvage, siniestro total)",
     r"\bvga\b|\bvei\b|gravement endommage|vehicule endommage|epave|\bcat ?[scdn]\b|category ?[scdn]\b|salvage|write ?off|written off|siniestro total|siniestrad[oa]|baja definitiva"),
    ("sans-papiers", "bloquant", 50, "Papiers manquants ou à refaire (sans carte grise, no V5, export only, sin papeles)",
     r"sans (carte grise|papiers|cg)|pas de carte grise|no v5c?|without v5|no logbook|export only|sin papeles|sin documentacion|documentacion pendiente|papiers (en cours|perdus)|carte grise (perdue|en cours)"),
    ("gage-opposition", "fort", 30, "Gage, opposition ou financement en cours mentionné",
     r"(?<!non )\bgage\b|opposition|outstanding finance|finance outstanding|embargo|reserva de dominio"),
    # --- Kilométrage
    ("km-non-garanti", "fort", 30, "Kilométrage non garanti, compteur changé ou TMU",
     r"(km|kilometrage|compteur) (non garanti|inconnu|change|remplace)|compteur (change|remplace|bloque)|\btmu\b|true mileage unknown|mileage (unknown|not (warranted|guaranteed))|clocked|kilometraje (no garantizado|desconocido)|cuentakilometros cambiado"),
    # --- État mécanique / caisse
    ("non-roulante", "fort", 30, "Ne roule pas, moteur HS ou à restaurer entièrement",
     r"ne (demarre|roule) (pas|plus)|non roulante|moteur (hs|casse|serre)|a restaurer|pour pieces|spares or repairs|non ?runner|project car|needs (restoration|engine)|no arranca|para piezas|para restaurar|motor roto|averiad[oa]"),
    ("joint-culasse", "fort", 25, "Joint de culasse ou surchauffe évoqués",
     r"joint de culasse|head gasket|junta de culata|surchauffe|overheat|se calienta"),
    ("rouille", "moyen", 18, "Rouille ou corrosion mentionnée",
     r"rouille|corrosion|corrode|\brust|rusty|oxido|oxidacion|perforation"),
    ("accident", "moyen", 18, "Accident, choc ou réparation de carrosserie mentionné",
     r"accidente|accident|\bchoc\b|crash|accidentad[oa]|golpe|damaged|repaired (front|rear|after)"),
    ("modifiee", "moyen", 15, "Voiture modifiée (les collectionneurs veulent l'origine ; peut aussi bloquer le statut collection)",
     r"preparee|modifiee|\bswap\b|kit turbo|rabaissee|tuning|stance|drift|modified|track car|replica|replique|reproduction|preparad[oa]|modificad[oa]|tuneado"),
    ("ct-defavorable", "moyen", 15, "Contrôle technique / MOT / ITV défavorable ou expiré",
     r"(ct|controle technique) (defavorable|a refaire|contre-visite|expire)|contre[- ]visite|no mot|mot (expired|failed)|without mot|itv (caducada|desfavorable|pasada no)|sin itv"),
    ("urgence", "faible", 8, "Vente pressée (« urgent », « cause départ ») : levier de négociation, mais aussi méthode d'arnaque",
     r"urgent|cause depart|demenagement|must go|quick sale|urge|necesito vender"),
    ("boite-auto", "faible", 0, "Boîte automatique (souvent moins recherchée en collection)",
     r"boite (auto|automatique)|automatic (gearbox|transmission)|\bautomatic\b|cambio automatico"),
]

POINTS_FORTS = [
    ("historique", 12, "Historique / factures / carnet mentionnés",
     r"carnet|factures|historique (complet|limpide)|suivi complet|full (service )?history|\bfsh\b|service history|libro de (mantenimiento|revisiones)|facturas"),
    ("premiere-main", 8, "Première main ou peu de propriétaires",
     r"premiere main|1ere main|un seul proprietaire|1 proprietaire|one owner|1 owner|single owner|unico (dueno|propietario)|primera mano"),
    ("origine", 8, "État d'origine revendiqué",
     r"d'origine|etat d'origine|original (condition|paint)|peinture d'origine|unmodified|totalmente original|estado original"),
    ("ct-ok", 5, "Contrôle technique / MOT / ITV récent",
     r"ct (ok|vierge|recent|a jour)|controle technique (ok|vierge|recent)|long mot|mot (until|till|to) |12 months mot|itv (pasada|al dia|recien)"),
    ("collection", 4, "Carte grise collection ou attestation FFVE",
     r"carte grise collection|cg collection|ffve|historic vehicle|tax exempt|vehiculo historico"),
]


NEGATIONS = re.compile(r"\b(pas|aucun|aucune|jamais|sans|zero|no|not|never|nunca|sin|ningun|ninguna|non|free)\b[^.;!?]{0,20}$")


def _trouve(motif, texte):
    """Vrai si le motif apparaît sans négation juste avant (« aucune rouille », « no rust »)."""
    for m in re.finditer(motif, texte):
        avant = texte[max(0, m.start() - 30):m.start()]
        if not NEGATIONS.search(avant):
            return True
    return False


def analyser(annonce, fiche=None, valeur_marche_eur=None, confiance_forte=True):
    """Renvoie (alertes, points_forts) ; chaque élément est un dict."""
    texte = normaliser((annonce.get("titre") or "") + " " + (annonce.get("description") or ""))
    alertes, forts = [], []

    for code, gravite, poids, message, motif in REGLES:
        if _trouve(motif, texte):
            alertes.append({"code": code, "gravite": gravite, "poids": poids, "message": message})
    for code, bonus, message, motif in POINTS_FORTS:
        if _trouve(motif, texte):
            forts.append({"code": code, "bonus": bonus, "message": message})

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
    if not km:
        alertes.append({"code": "km-absent", "gravite": "moyen", "poids": 10, "message": "Kilométrage absent de l'annonce"})
    if not annee:
        alertes.append({"code": "annee-absente", "gravite": "faible", "poids": 5, "message": "Année absente de l'annonce"})

    # --- Qualité de l'annonce
    desc = annonce.get("description") or ""
    if len(desc) < 150:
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
