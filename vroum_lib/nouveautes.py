"""Nouvelles voitures intéressantes entre deux relevés du site, et le message qui les annonce (issue #148).

Intéressante = bénéfice possible positif (verdict « a-creuser » : même après la réserve de précaution ;
« neutre » : rentable si le contrôle ne révèle rien). Les trop chères ne sont jamais annoncées.
"""
SITE = "https://benfye.github.io/Vroum/"
LIBELLE = {"a-creuser": "À acheter", "neutre": "Rentable si saine"}
MAX_LIGNES = 10  # au-delà, le message renvoie au site


def _eur(x):
    return f"{round(x):,}".replace(",", " ") + " €"


def nouvelles(avant, apres):
    """Offres de `apres` absentes de `avant` (par id) et intéressantes, la meilleure marge d'abord."""
    vus = {o.get("id") for o in avant}
    neuves = [o for o in apres if o.get("id") not in vus and o.get("verdict") in LIBELLE and o.get("marge", 0) >= 0]
    return sorted(neuves, key=lambda o: -o["marge"])


def message(neuves, mention=""):
    """Texte Markdown du message, ou "" s'il n'y a rien à annoncer."""
    if not neuves:
        return ""
    n = len(neuves)
    lignes = [f"{mention + ' ' if mention else ''}🔔 {n} nouvelle{'s' if n > 1 else ''} voiture{'s' if n > 1 else ''} intéressante{'s' if n > 1 else ''} sur le site :"]
    for o in neuves[:MAX_LIGNES]:
        lignes.append(f"- **{o['titre']}** ({LIBELLE[o['verdict']]}) : {_eur(o['prix_eur'])}, bénéfice possible "
                      f"{_eur(o['marge'])}, {o['pays']} · [annonce]({o['url']})")
    if n > MAX_LIGNES:
        lignes.append(f"- … et {n - MAX_LIGNES} autres")
    lignes.append(f"Tout voir : {SITE}")
    return "\n".join(lignes)
