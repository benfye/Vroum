"""Évaluation d'une annonce pour le site « Meilleures offres ».

Tous les chiffres viennent de la configuration (taux, transport, taxes, frais), des fiches
`data/modeles.json` (repère de prix, provision, textes) et de `score.py` (coût rendu en France).
Ce module n'ajoute que les règles propres au site, nommées ci-dessous, et les phrases affichées.
"""
import re

from . import extract, score, ventes

# Règles propres au site (le repère de la fiche vaut pour un exemplaire sain au kilométrage courant).
KM_TRES_ELEVE = 250000
DECOTE_KM_TRES_ELEVE = 0.15
KM_FAIBLE = 100000
PRIME_KM_FAIBLE = 0.08
PLAFOND_EUR = 9000  # le site ne montre que les annonces sous ce prix d'achat

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


class AnnonceEcartee(ValueError):
    """Annonce qu'on ne peut pas chiffrer (modèle inconnu, année ou repère manquant)."""


def date_fr(iso):
    """'2026-12-10' -> '10 décembre 2026'."""
    an, mois, jour = (int(x) for x in iso.split("-"))
    return f"{jour if jour > 1 else '1er'} {MOIS[mois - 1]} {an}"


def _eur(x):
    return ("−" if x < 0 else "") + f"{abs(round(x)):,}".replace(",", " ")


def _etapes(pays, collection, droite, detail, conf):
    """Étapes d'import avec leur coût, lu dans le détail calculé par score.cout_rendu."""
    if pays == conf["marche_revente"]:
        return []
    transport, homol = detail["transport"], detail["homologation"]
    carte = detail["immatriculation"]
    if pays == "GB":
        pct = lambda t: f"{t * 100:g}".replace(".", ",") + " %"
        normal = conf["droits_douane_normal"] + (1 + conf["droits_douane_normal"]) * conf["tva_import_normale"]
        douane = (f"Taux collection de {pct(conf['taxe_import_collection'])} ({conf['age_collection']} ans et plus, état d'origine)." if collection
                  else f"{pct(conf['droits_douane_normal'])} de droits de douane puis {pct(conf['tva_import_normale'])} de TVA, environ {pct(round(normal, 3))} en tout.")
        e = [("Acheter et récupérer les papiers", "Carte grise anglaise (V5C) originale, facture, et si possible le certificat de conformité (COC).", None),
             ("Ramener la voiture", "Camion porte-voiture et ferry, ou par la route avec une assurance temporaire.", transport),
             ("Dédouaner", "Au bureau de douane, avec la voiture. " + douane + " Tu repars avec le certificat 846A.", detail["taxes_import"]),
             (("Attestation FFVE", "Demandée à la fédération des véhicules d'époque, 4 à 6 semaines. Elle remplace l'homologation.", homol) if collection
              else ("Homologation", "Certificat de conformité européen (e-COC) à demander au constructeur. Sans lui, réception à titre isolé, bien plus chère.", homol))]
        if droite:
            e.append(("Adapter au volant à droite", "Phares réglés pour la conduite à droite, compteur en km si besoin.", detail["adaptation_conduite_droite"]))
        e += [("Contrôle technique français", "Le contrôle anglais (MOT) n'est plus accepté depuis le Brexit.", detail.get("controle_technique")),
              ("Carte grise", "Plaque provisoire WW, puis carte grise " + ("collection" if collection else "normale") + " sur le site de l'ANTS, 3 à 6 semaines.", carte)]
        return e
    return [("Acheter et récupérer les papiers", "Carte grise étrangère, facture, certificat de conformité si possible.", None),
            ("Ramener la voiture", "Camion porte-voiture.", transport),
            ("Quitus fiscal", "Gratuit, au centre des impôts : pas de douane dans l'Union européenne.", None),
            (("Attestation FFVE", "Pour la carte grise collection, 4 à 6 semaines.", homol) if collection
             else ("Homologation", "Certificat de conformité européen (e-COC).", homol)),
            *([("Adapter au volant à droite", "Phares réglés pour la conduite à droite, compteur en km si besoin.", detail["adaptation_conduite_droite"])] if droite else []),
            ("Contrôle technique français", "Inutile si le contrôle fait dans l'Union européenne est encore valable.", detail.get("controle_technique")),
            ("Carte grise", "Sur le site de l'ANTS, 3 à 6 semaines.", carte)]


def evaluer(a, fiches, conf):
    """Chiffre une annonce du site. Lève AnnonceEcartee (avec la raison) si elle n'est pas chiffrable.

    `a` : id, url, titre, spec, prix, devise, lieu, pays ; en option annee, prov, plus, moins, travaux_connus.
    """
    texte = a["titre"] + " · " + a.get("spec", "")
    fiche, version = extract.detecter_modele(texte, fiches)
    if not fiche:
        raise AnnonceEcartee("modèle inconnu des fiches (data/modeles.json)")
    cle = version["cle"] if version else None
    ref, src = score.repere(fiche, cle, conf)
    if not ref:
        raise AnnonceEcartee(f"pas de repère de prix pour {fiche['nom']}")
    an = a.get("annee") or extract.parse_annee(a["titre"], mini=1950, maxi=2030)
    if not an:
        raise AnnonceEcartee("année introuvable (ajouter le champ annee)")
    pe = score.en_eur(a["prix"], a["devise"], conf)
    if pe is None:
        raise AnnonceEcartee(f"devise {a['devise']} sans taux de change dans la configuration")
    pays = a["pays"]
    droite = extract.conduite(a.get("spec", ""), pays) == "droite"
    auto = bool(re.search(r"\bautomati", extract.normaliser(a.get("spec", ""))))
    km = extract.parse_km(a.get("spec", ""), pays)[0]

    R = []
    if ventes.FRAGILE in src:
        R.append(("!", "Revente estimée sur un repère fragile (peu de ventes réelles, ou ventes britanniques) : à recouper avant d'acheter"))
    rev = ref
    if droite:
        d = conf["decote_conduite_droite"]
        rev *= 1 - d
        R.append(("-", f"Volant à droite : environ {d * 100:g} % de moins à la revente en France"))
    if km and km > KM_TRES_ELEVE:
        rev *= 1 - DECOTE_KM_TRES_ELEVE
        R.append(("-", f"{km // 1000} 000 km : kilométrage très élevé"))
    elif km and km < KM_FAIBLE:
        rev *= 1 + PRIME_KM_FAIBLE
        R.append(("+", f"{km // 1000} 000 km seulement"))
    if not km:
        R.append(("!", "Kilométrage non indiqué"))
    R += [("+", p) for p in a.get("plus", [])] + [("-", p) for p in a.get("moins", [])]
    if auto and fiche.get("decote_boite_auto"):
        rev *= 1 - fiche["decote_boite_auto"]
        R.append(("-", "Boîte auto : moins recherchée sur ce modèle"))
    if not (fiche["annees"][0] - 1 <= an <= fiche["annees"][1] + 1):
        R.append(("!", f"Année {an} hors de la période de la fiche ({fiche['annees'][0]}-{fiche['annees'][1]}) : repère de prix peu fiable"))

    voiture = {"prix_eur": pe, "pays": pays, "annee": an, "conduite": "droite" if droite else "gauche"}
    total, detail = score.cout_rendu(voiture, fiche, conf)
    cout = total - detail["provision_remise_en_etat"]  # sur le site, la réserve de travaux est comptée à part
    collection = score.est_collection(voiture, conf)
    if pays == "GB":
        if collection:
            R.append(("+", f"Plus de {conf['age_collection']} ans : import en collection à {conf['taxe_import_collection'] * 100:g} %".replace(".", ",")))
        else:
            R.append(("-", f"Moins de {conf['age_collection']} ans : environ {round(detail['taxes_import'] / (pe + detail['transport']) * 100)} % de taxes d'import"))
    E = _etapes(pays, collection, droite, detail, conf)

    tva, note_tva = score.tva_revente(voiture, rev, conf)
    if note_tva:
        R.append(("-", note_tva[0].upper() + note_tva[1:] + f" : {_eur(tva)} €"))
    ben = rev - cout - tva
    ecart = (pe - ref) / ref * 100
    signe = "+" if ecart < -20 else "-" if ecart > 0 else "="
    R.insert(0, (signe, f"Prix d'achat {abs(round(ecart))} % {'sous le' if ecart < 0 else 'au-dessus du'} marché français ({round(ref):,}\u00a0€)".replace(",", " ")))
    pv = a.get("prov", fiche.get("provision_eur", 2000))
    net = ben - pv
    verdict = "a-creuser" if net >= 0 else "neutre" if ben >= 0 else "trop-cher"
    if net >= 0:
        phrase = f"Rendue en France pour {_eur(cout)} €, revendable vers {_eur(rev)} € : bénéfice même en gardant {_eur(pv)} € de côté par précaution."
    elif ben >= 0:
        phrase = "Bénéfice possible si le contrôle technique ne révèle rien. S'il faut réparer, la marge peut disparaître."
    else:
        phrase = f"Rendue en France elle coûte {_eur(cout)} €, plus que ce qu'elle vaut ici ({_eur(rev)} €)."
    if not E:
        imp = None
    elif ben >= 0:
        imp = (f"Oui, l'import est couvert : il reste {_eur(ben)} € une fois la voiture immatriculée en France"
               + ("." if ben >= pv else ", mais peu de marge si le contrôle technique demande des réparations."))
    else:
        imp = f"Non, l'import ne couvre pas : la voiture coûte {_eur(-ben)} € de plus que ce qu'elle vaut en France."
    verif = score.champ(fiche, cle, "verif_rapide") or next(iter(fiche.get("a_verifier", [])), None)
    return dict(
        id=a["id"], modele=fiche.get("nom_court", fiche["nom"]), modele_id=fiche["id"], titre=a["titre"], annee=an, km=km, pays=pays,
        lieu=a.get("lieu", ""), prix=a["prix"], devise=a["devise"], prix_eur=round(pe), cout=round(cout), revente=round(rev),
        marge=round(ben), marche=ref, source=src, verdict=verdict, phrase=phrase, raisons=R, verifier=[verif] if verif else [],
        url=a["url"], volant="droite" if droite else "gauche", travaux=pv,
        reserve=score.champ(fiche, cle, "reserve") or [p["texte"] for p in fiche.get("problemes", [])][:3],
        connus=a.get("travaux_connus") or "L'annonce ne signale aucun travaux.", net=round(net),
        frais=dict(transport=detail["transport"], taxes=detail.get("taxes_import", 0),
                   immat=detail["immatriculation"] + detail.get("homologation", 0) + detail.get("adaptation_conduite_droite", 0) + detail.get("controle_technique", 0)),
        etapes=[[t, d, round(c) if c else None] for t, d, c in E], imp=imp)
