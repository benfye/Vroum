"""Comment ramener une voiture en France : les façons possibles, leur coût et leur risque, et celle qu'on conseille.

Le conseil met en balance le prix et la sécurité : coût du mode + risque converti en euros
(une part de ce que vaut la voiture en France, plus forte si la voiture risque d'arriver abîmée ou pas du tout).
On garde le mode au plus petit total ; à égalité, le plus sûr.

Tous les chiffres sont des ordres de grandeur NON VÉRIFIÉS, à remplacer par tes devis (voir SOURCES).
Le camion porte-voitures reprend le transport déjà compté dans le coût rendu (config transport_eur, zones d'Espagne).
"""

# Part de la valeur de la voiture comptée comme coût du risque, par niveau. HYPOTHÈSE de jérém et Claude (11/12/2026).
RISQUE_PART = {"très faible": 0.01, "faible": 0.03, "moyen": 0.06, "élevé": 0.12}
NIVEAUX = list(RISQUE_PART)

# Aller la chercher soi-même : billet aller, carburant, péages, assurance temporaire, et la traversée depuis l'Angleterre.
SOI_MEME_EUR = {"ES": 500, "GB": 750, "autre": 600}  # en France : le déplacement déjà compté (transport_eur["FR"])
# Camion porte-voitures d'une région à l'autre en France (le transport compté pour la France n'est que le déplacement).
CAMION_FRANCE_EUR = 500
# Camion fermé : environ 1,7 fois le camion ouvert en groupage.
COEF_FERME = 1.7
# Corée du Sud : conteneur partagé plutôt que roulier, supplément NON VÉRIFIÉ (fret Corée-Europe 1 200 à 4 000 USD
# en conteneur contre 800 à 2 500 en roulier, shglobalauto.com, 26/04/2026).
CONTENEUR_EN_PLUS_EUR = 600
# Agent d'import clés en main (transport, dédouanement, papiers) : honoraires en plus du camion.
AGENT_HONORAIRES_EUR = 1000

SOURCES = (
    "Camion ouvert : transport déjà compté dans le coût rendu (vroum_lib/config.py, vroum_lib/espagne.py), non officiel. "
    "Camion fermé, aller soi-même, agent : ordres de grandeur tirés des tarifs publics de transporteurs (Eurosender, 2026) "
    "et des prix de traversée de la Manche, non vérifiés ; part du risque : hypothèse. Remplace-les par tes devis."
)

PAIEMENT = "Paie par virement une fois la voiture vue et les papiers vérifiés, jamais d'avance par mandat ou crypto."


def _soi_meme(pays, marche, transport):
    loin = pays != marche
    texte = {
        "GB": "Ferry ou tunnel, assurance temporaire, et 1 000 km avec une voiture ancienne à volant à droite.",
        "ES": "Assurance temporaire et 1 000 km de route avec une voiture ancienne.",
    }.get(pays, "Assurance temporaire et route avec une voiture ancienne." if loin else "Un aller en train, puis le retour au volant.")
    cout = SOI_MEME_EUR.get(pays, SOI_MEME_EUR["autre"]) if loin else transport
    return ("Aller la chercher", texte, cout, "élevé" if loin else "moyen")


def options(pays, transport_camion, valeur, marche="FR"):
    """Liste des façons de ramener la voiture, dans l'ordre du conseil (la conseillée en premier).

    Chaque option : dict(nom, texte, cout, risque, conseil). `valeur` = ce que vaut la voiture en France."""
    if pays in ("KR", "JP"):  # pas de route : bateau seulement, le transport compté est le roulier (config transport_eur)
        modes = [("Bateau roulier", "Voiture roulée dans le navire jusqu'à Anvers ou Bremerhaven, puis camion.", transport_camion, "moyen"),
                 ("Conteneur", "Voiture calée dans un conteneur, à l'abri, souvent partagé avec d'autres.", transport_camion + CONTENEUR_EN_PLUS_EUR, "faible"),
                 ("Agent d'import", "Il gère radiation, bateau, douane et papiers à ta place.", transport_camion + AGENT_HONORAIRES_EUR, "très faible")]
        return _classer(modes, valeur)
    soi = _soi_meme(pays, marche, transport_camion)
    if pays == marche:
        transport_camion = CAMION_FRANCE_EUR
    modes = [soi,
             ("Camion porte-voitures", "Plateau ouvert en groupage, assuré par le transporteur.", transport_camion, "faible"),
             ("Camion fermé", "À l'abri des chocs et des regards, assurance plus haute.", transport_camion * COEF_FERME, "très faible")]
    if pays not in (marche, "ES") and pays != "autre":
        modes.append(("Agent d'import", "Il gère camion, douane et papiers à ta place.", transport_camion + AGENT_HONORAIRES_EUR, "très faible"))
    return _classer(modes, valeur)


def _classer(modes, valeur):
    valeur = max(valeur or 0, 0)
    total = lambda m: m[2] + RISQUE_PART[m[3]] * valeur
    modes.sort(key=lambda m: (round(total(m)), NIVEAUX.index(m[3])))
    return [dict(nom=n, texte=t, cout=round(c), risque=r, conseil=i == 0) for i, (n, t, c, r) in enumerate(modes)]
