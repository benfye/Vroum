"""Évaluation d'une annonce pour le site « Meilleures offres ».

Tous les chiffres viennent de la configuration (taux, transport, taxes, frais), des fiches
`data/modeles.json` (repère de prix, provision, textes) et de `score.py` (coût rendu en France).
Ce module n'ajoute que les règles propres au site, nommées ci-dessous, et les phrases affichées.
"""
import re
from datetime import date

from . import extract, rapatriement, score, signaux, ventes
from .config import DEFAUT

# Règles propres au site (le repère de la fiche vaut pour un exemplaire sain au kilométrage courant).
KM_TRES_ELEVE = 250000
DECOTE_KM_TRES_ELEVE = 0.15
KM_FAIBLE = 100000
PRIME_KM_FAIBLE = 0.08
SOUS_LE_MARCHE_PCT = 20  # écart au repère à partir duquel le prix d'achat compte comme un atout
ANNEE_MIN = 1950  # bornes de l'année lue dans un titre
ANNEE_MAX = 2030
# Pays chiffrables : la France, les pays tiers de la configuration (pays_tiers : Royaume-Uni, Corée du Sud, avec douane)
# et l'Union européenne (quitus fiscal, sans douane).
# « autre » = pays de l'Union non précisé dans un ancien relevé. Tout autre pays est écarté : le calcul ne sait pas le dédouaner.
PAYS_UE = {"AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "ES", "FI", "FR", "GR", "HR", "HU", "IE", "IT", "LT", "LU", "LV", "MT", "NL",
           "PL", "PT", "RO", "SE", "SI", "SK", "autre"}
PAYS_ALIAS = {"UK": "GB", "AUTRE": "autre", "COREE": "KR", "KOR": "KR", "JAPON": "JP", "JPN": "JP"}
PAYS_TIERS = set(DEFAUT["pays_tiers"])

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


class AnnonceEcartee(ValueError):
    """Annonce qu'on ne peut pas chiffrer (modèle inconnu, année ou repère manquant)."""


def date_fr(iso):
    """Date ISO (année-mois-jour) écrite en français, jour puis mois en lettres puis année. ValueError si la date n'existe pas."""
    d = date.fromisoformat(iso)
    return f"{d.day if d.day > 1 else '1er'} {MOIS[d.month - 1]} {d.year}"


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
        e = [("Acheter et récupérer les papiers", "Carte grise anglaise (V5C) originale, facture, et si possible le certificat de conformité (COC).", None)]
        if detail.get("prime_encheres"):
            e.append(("Payer la prime de la maison de ventes", detail["note_prime_encheres"][0].upper() + detail["note_prime_encheres"][1:].split(" ; ")[0] + ".", detail["prime_encheres"]))
        e += [
             ("Ramener la voiture", "Camion porte-voiture et ferry, ou par la route avec une assurance temporaire.", transport),
             ("Dédouaner", "Au bureau de douane, avec la voiture. " + douane + " Tu repars avec le certificat 846A.", detail["taxes_import"]),
             (("Attestation FFVE", "Demandée à la fédération des véhicules d'époque, 4 à 6 semaines. Elle remplace l'homologation.", homol) if collection
              else ("Homologation", "Certificat de conformité européen (e-COC) à demander au constructeur. Sans lui, réception à titre isolé, bien plus chère.", homol))]
        if droite:
            e.append(("Adapter au volant à droite", "Phares réglés pour la conduite à droite, compteur en km si besoin.", detail["adaptation_conduite_droite"]))
        e += [("Contrôle technique français", "Le contrôle anglais (MOT) n'est plus accepté depuis le Brexit.", detail.get("controle_technique")),
              ("Carte grise", "Plaque provisoire WW, puis carte grise " + ("collection" if collection else "normale") + " sur le site de l'ANTS, 3 à 6 semaines.", carte)]
        return e
    if pays == "KR":
        pct = lambda t: f"{t * 100:g}".replace(".", ",") + " %"
        douane = (f"Taux collection de {pct(conf['taxe_import_collection'])} ({conf['age_collection']} ans et plus, état d'origine)." if collection
                  else f"{pct(conf['droits_douane_normal'])} de droits (0 % pour une voiture fabriquée en Corée avec la déclaration d'origine) puis {pct(conf['tva_import_normale'])} de TVA.")
        e = [("Acheter et faire radier la voiture", "Le vendeur ou l'agent la radie en Corée (certificat de radiation) et fait la déclaration d'export.", None),
             ("Bateau jusqu'en Europe", "Roulier ou conteneur jusqu'à Anvers ou Bremerhaven, 6 à 10 semaines, puis camion jusqu'en France.", transport),
             ("Dédouaner", "Au port d'arrivée, souvent par le transitaire. " + douane + " Tu repars avec le certificat 846A.", detail["taxes_import"]),
             (("Attestation FFVE", "Demandée à la fédération des véhicules d'époque, 4 à 6 semaines. Elle remplace l'homologation.", homol) if collection
              else ("Réception à titre isolé", "Version du marché coréen, sans certificat de conformité européen : passage à la Dreal, avec essais.", homol)),
             ("Contrôle technique français", "Le contrôle coréen n'est pas reconnu en France.", detail.get("controle_technique")),
             ("Carte grise", "Plaque provisoire WW, puis carte grise " + ("collection" if collection else "normale") + " sur le site de l'ANTS, 3 à 6 semaines.", carte)]
        return e
    if pays == "JP":
        pct = lambda t: f"{t * 100:g}".replace(".", ",") + " %"
        douane = (f"Taux collection de {pct(conf['taxe_import_collection'])} ({conf['age_collection']} ans et plus, état d'origine)." if collection
                  else f"{pct(conf['droits_douane_normal'])} de droits (0 % possible pour une voiture fabriquée au Japon avec la preuve d'origine) puis {pct(conf['tva_import_normale'])} de TVA.")
        e = [("Enchérir par un exportateur", "Il lit la fiche d'inspection de l'enchère (note, schéma des défauts), achète, radie la voiture et fait l'export.", None),
             ("Bateau jusqu'en Europe", "Roulier jusqu'à Anvers, Bremerhaven ou Le Havre, 6 à 8 semaines, puis camion jusqu'en France.", transport)]
        if droite:
            e.append(("Adapter au volant à droite", "Phares réglés pour la conduite à droite, compteur en km si besoin.", detail["adaptation_conduite_droite"]))
        e += [("Dédouaner", "Au port d'arrivée, souvent par le transitaire. " + douane + " Tu repars avec le certificat 846A.", detail["taxes_import"]),
              (("Attestation FFVE", "Demandée à la fédération des véhicules d'époque, 4 à 6 semaines. Elle remplace l'homologation.", homol) if collection
               else ("Réception à titre isolé", "Version du marché japonais, sans certificat de conformité européen : passage à la Dreal, avec essais.", homol)),
              ("Contrôle technique français", "Le contrôle japonais (shaken) n'est pas reconnu en France.", detail.get("controle_technique")),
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


CHAMPS_REQUIS = ("id", "url", "titre", "prix", "devise", "pays")


def _nombre(valeur, nom):
    """Nombre strictement positif, ou AnnonceEcartee. Accepte un texte purement numérique."""
    if isinstance(valeur, bool) or not isinstance(valeur, (int, float, str)):
        raise AnnonceEcartee(f"{nom} illisible ({valeur!r}) : attendu un nombre")
    try:
        n = float(valeur)
    except ValueError:
        raise AnnonceEcartee(f"{nom} illisible ({valeur!r}) : attendu un nombre sans devise ni espace") from None
    if not n > 0 or n == float("inf"):
        raise AnnonceEcartee(f"{nom} nul, négatif ou infini ({valeur!r})")
    return n


def valider(a):
    """Vérifie la forme d'une annonce et renvoie une copie nettoyée. Lève AnnonceEcartee avec la raison."""
    if not isinstance(a, dict):
        raise AnnonceEcartee("annonce illisible : attendu un objet JSON")
    if a.get("_invalide"):
        raise AnnonceEcartee(a["_invalide"])
    manquants = [c for c in CHAMPS_REQUIS if a.get(c) in (None, "")]
    if manquants:
        raise AnnonceEcartee("champ manquant : " + ", ".join(manquants))
    for c in ("id", "url", "titre", "devise", "pays"):
        if not isinstance(a[c], str):
            raise AnnonceEcartee(f"champ {c} illisible ({a[c]!r}) : attendu du texte")
    b = dict(a)
    b["prix"] = _nombre(a["prix"], "prix")
    b["spec"] = a.get("spec") if isinstance(a.get("spec"), str) else ""
    b["lieu"] = a.get("lieu") if isinstance(a.get("lieu"), str) else ""
    b["devise"] = a["devise"].strip().upper()
    pays = a["pays"].strip().upper()
    b["pays"] = PAYS_ALIAS.get(pays, pays)
    if b["pays"] not in PAYS_TIERS and b["pays"] not in PAYS_UE:
        raise AnnonceEcartee(f"pays {a['pays']!r} non géré : seuls la France, l'Union européenne, le Royaume-Uni, la Corée du Sud et le Japon sont chiffrés")
    if a.get("annee") not in (None, ""):
        b["annee"] = int(_nombre(a["annee"], "année"))
        if not ANNEE_MIN <= b["annee"] <= ANNEE_MAX:
            raise AnnonceEcartee(f"année {b['annee']} hors des bornes {ANNEE_MIN}-{ANNEE_MAX}")
    if a.get("prov") not in (None, ""):
        b["prov"] = _nombre(a["prov"], "réserve de travaux (prov)")
    for c in ("plus", "moins"):
        v = a.get(c) or []
        b[c] = [str(x) for x in v] if isinstance(v, list) else [str(v)]
    return b


def _alertes(a, fiche, prix_eur=None, repere=None):
    """(alertes qui pèsent sur le coût, risque sur 100).

    Alertes de vroum_lib.signaux qui pèsent sur le coût : voiture modifiée (plus de régime collection)
    et défauts annoncés (rouille, non roulante…) qui gonflent la provision, comme dans l'outil.
    Risque : score.note_risque, comme `vroum.py score`, le repère de la fiche servant de valeur de marché à confiance faible."""
    texte = " . ".join([a["spec"], *a["plus"], *a["moins"], str(a.get("travaux_connus") or "")])
    annonce = {"titre": a["titre"], "description": texte, "annee": a.get("annee"), "pays": a["pays"], "prix_eur": prix_eur}
    alertes, forts = signaux.analyser(annonce, fiche, repere, confiance_forte=False)
    risque = score.note_risque(alertes, forts)
    return [x for x in alertes if x["code"] == "modifiee" or x["code"] in score.SURCOUTS], risque


# Points communs à toute visite (audit de jérém, liste « à vérifier sur place »), ajoutés après ceux du modèle.
VISITE_COMMUNE = [
    "Numéro de série (VIN) identique sur la caisse, la plaque constructeur et la carte grise",
    "Nom du vendeur identique à celui de la carte grise, ou mandat écrit",
    "Factures et carnet d'entretien cohérents avec le compteur",
]
VISITE_PAYS = {
    "GB": ["Historique MOT en ligne (gov.uk) : kilométrages qui montent sans trou, défauts déjà signalés",
           "V5C original au nom du vendeur, partie verte (new keeper) présente"],
    "ES": ["Informe DGT du véhicule : pas de charge, pas d'interdiction de transfert"],
    "KR": ["Historique des sinistres de l'assurance coréenne (rapport Carhistory) et rapport d'inspection de l'annonce",
           "Certificat d'immatriculation coréen au nom du vendeur, sans gage ni saisie (extrait du registre)",
           "Photos datées de la caisse par-dessous : tu ne verras pas la voiture avant son arrivée"],
    "JP": ["Fiche d'inspection de l'enchère traduite : note globale, note intérieure, schéma des défauts (A = rayure, U = bosse, C = rouille)",
           "Certificat de radiation pour l'export (輸出抹消仮登録証明書) et numéro de châssis identique sur la caisse",
           "Photos datées de la caisse par-dessous : les voitures du nord (Hokkaido, Tohoku) roulent sur routes salées"],
    "FR": ["Certificat de non-gage de moins de 15 jours (histovec.interieur.gouv.fr)"],
}


def liste_visite(fiche, version, pays, conf):
    """Liste « à vérifier sur place » de l'annonce : le point clé de la version, ceux de la fiche modèle, puis
    les contrôles communs et ceux du pays d'achat. Sans doublon, dans cet ordre."""
    rapide = score.champ(fiche, version, "verif_rapide")
    vus, liste = set(), []
    for p in ([rapide] if rapide else []) + list(fiche.get("a_verifier", [])) + VISITE_COMMUNE + VISITE_PAYS.get(pays, []):
        if p and p not in vus:
            vus.add(p)
            liste.append(p)
    return liste


OU = {"GB": "au Royaume-Uni", "KR": "en Corée du Sud", "JP": "au Japon", "ES": "en Espagne", "PT": "au Portugal", "FR": "en France", "HU": "en Hongrie",
      "DE": "en Allemagne", "BE": "en Belgique", "NL": "aux Pays-Bas", "IT": "en Italie"}


def pourquoi(prix_eur, revente, cout, tva, immo, benefice, pays, collection, raisons, marche, conf):
    """Bulle « Pourquoi un bénéfice » (demande de jérém) : le calcul en 3 ou 4 lignes chiffrées, puis ce qui le
    confirme. [] si pas de bénéfice. Chaque ligne : [titre, montant ou None, texte court]."""
    if benefice <= 0:
        return []
    ecart = revente - prix_eur
    ou = OU.get(pays, "à l'étranger")
    if pays == conf["marche_revente"]:
        texte = f"Le vendeur en demande {_eur(prix_eur)} €, une pareille se revend {_eur(revente)} € en France."
    else:
        texte = f"Achetée {_eur(prix_eur)} € {ou}, une pareille se revend {_eur(revente)} € en France : l'écart entre les deux marchés."
    lignes = [["Moins chère que le marché français", round(ecart), texte]]
    frais = round(cout - prix_eur)
    texte = "Déplacement et carte grise." if pays == conf["marche_revente"] else "Bateau, douane et papiers." if pays in ("KR", "JP") else "Transport, douane et papiers."
    if pays in PAYS_TIERS and collection:
        taux = f"{conf['taxe_import_collection'] * 100:g}".replace(".", ",")
        texte = f"Plus de {conf['age_collection']} ans : douane au taux collection de {taux} %, transport et papiers."
    lignes.append(["Frais pour la ramener", -frais, texte])
    if tva:
        lignes.append(["TVA à la revente", -round(tva), "Due par une société."])
    if immo:
        lignes.append(["Garde jusqu'à la vente", -round(immo), "Assurance pendant les mois avant la vente."])
    confirme = []
    if marche and marche.get("n", 0) >= 3:
        med = sorted(p for _, p, _ in marche["points"])[len(marche["points"]) // 2]
        if med >= revente:
            confirme.append(f"{marche['n']} ventes conclues de cette version, autour de {_eur(med)} € : notre prix en France est prudent.")
    confirme += [t for s, t in raisons if s == "+" and "marché français" not in t and "collection" not in t][:2]
    return {"lignes": lignes, "confirme": confirme[:3]}


_VENTES = []


def _ventes():
    """Ventes conclues (data/ventes/ventes.csv), lues une seule fois."""
    if not _VENTES:
        _VENTES.extend(ventes.charger_ventes() or [None])
    return [v for v in _VENTES if v]


def evaluer(a, fiches, conf):
    """Chiffre une annonce du site. Lève AnnonceEcartee (avec la raison) si elle n'est pas chiffrable.

    `a` : id, url, titre, prix, devise, pays ; en option spec, lieu, annee, prov, plus, moins, travaux_connus.

    Le coût est celui de `score.cout_rendu` (donc de `vroum.py score`) moins la provision de remise en
    état : règle du projet « bénéfice avant travaux », la réserve s'affiche à part (`travaux`, `net`).
    La revente part du repère de la fiche (`score.repere`) : le site a trop peu d'annonces par modèle
    pour la médiane de comparables que l'outil utilise quand il en a assez.
    """
    a = valider(a)
    fiche, version = extract.detecter_modele(a["titre"] + " · " + a["spec"], fiches)
    if not fiche:
        raise AnnonceEcartee("modèle inconnu des fiches (data/modeles.json)")
    cle = version["cle"] if version else None
    repere, source = score.repere(fiche, cle, conf)
    if not repere:
        raise AnnonceEcartee(f"pas de repère de prix pour {fiche['nom']}")
    annee = a.get("annee") or extract.parse_annee(a["titre"], mini=ANNEE_MIN, maxi=ANNEE_MAX)
    if not annee:
        raise AnnonceEcartee("année introuvable (ajouter le champ annee)")
    prix_eur = score.en_eur(a["prix"], a["devise"], conf)
    if prix_eur is None:
        raise AnnonceEcartee(f"devise {a['devise']} sans taux de change dans la configuration")
    if prix_eur < conf["prix_min_eur"]:
        raise AnnonceEcartee(f"prix de {round(prix_eur)} € trop bas pour une voiture entière (seuil prix_min_eur)")
    pays = a["pays"]
    droite = extract.conduite(a["spec"], pays) == "droite"
    auto = bool(re.search(r"\bautomati", extract.normaliser(a["spec"])))
    km = extract.parse_km(a["spec"], pays)[0]

    # --- Revente : repère de la fiche, ajusté par les règles du site
    raisons = []
    revente = repere
    if ventes.FRAGILE in source:
        raisons.append(("!", "Revente estimée sur un repère fragile (peu de ventes réelles, ou ventes britanniques) : à recouper avant d'acheter"))
    elif "estimation" in extract.normaliser(source):
        raisons.append(("!", "Prix en France non vérifié : c'est une estimation, pas une source chiffrée"))
    if droite:
        decote = conf["decote_conduite_droite"]
        revente *= 1 - decote
        raisons.append(("-", f"Volant à droite : environ {decote * 100:g} % de moins à la revente en France"))
    if km and km > KM_TRES_ELEVE:
        revente *= 1 - DECOTE_KM_TRES_ELEVE
        raisons.append(("-", f"{km // 1000} 000 km : kilométrage très élevé"))
    elif km and km < KM_FAIBLE:
        revente *= 1 + PRIME_KM_FAIBLE
        raisons.append(("+", f"{km // 1000} 000 km seulement"))
    if not km:
        raisons.append(("!", "Kilométrage non indiqué"))
    raisons += [("+", p) for p in a["plus"]] + [("-", p) for p in a["moins"]]
    if auto and fiche.get("decote_boite_auto"):
        revente *= 1 - fiche["decote_boite_auto"]
        raisons.append(("-", "Boîte auto : moins recherchée sur ce modèle"))
    debut, fin = fiche["annees"]
    if not debut - 1 <= annee <= fin + 1:
        raisons.append(("!", f"Année {annee} hors de la période de la fiche ({debut}-{fin}) : repère de prix peu fiable"))

    # --- Coût rendu : le calcul de l'outil, provision mise à part
    alertes, risque = _alertes(a, fiche, prix_eur, repere)
    modifiee = any(x["code"] == "modifiee" for x in alertes)
    voiture = {"prix_eur": prix_eur, "pays": pays, "annee": annee, "conduite": "droite" if droite else "gauche", "_alertes": alertes, "url": a.get("url"),
               "origine_preferentielle": bool(a.get("origine_preferentielle"))}
    total, detail = score.cout_rendu(voiture, fiche, conf)
    reserve_defaut = detail["provision_remise_en_etat"]
    cout = total - reserve_defaut
    collection = score.est_collection(voiture, conf) and not modifiee
    if modifiee:
        raisons.append(("!", "Voiture modifiée d'après l'annonce : pas de régime collection, et moins recherchée"))
    if pays in PAYS_TIERS:
        if collection:
            raisons.append(("+", f"Plus de {conf['age_collection']} ans : import en collection à {conf['taxe_import_collection'] * 100:g} %".replace(".", ",")))
        else:
            taux = round(detail["taxes_import"] / (prix_eur + detail["transport"]) * 100)
            cause = "Voiture modifiée" if modifiee and score.est_collection(voiture, conf) else f"Moins de {conf['age_collection']} ans"
            raisons.append(("-", f"{cause} : environ {taux} % de taxes d'import"))
        if pays in ("KR", "JP") and not collection:
            raisons.append(("-", f"Version {'coréenne' if pays == 'KR' else 'japonaise'} de moins de {conf['age_collection']} ans : réception à titre isolé, {_eur(detail['homologation'])} € comptés"))
    if pays == "KR":
        raisons.append(("!", "Achetée sans la voir : 6 à 10 semaines de bateau, fais-la inspecter sur place avant de payer"))
    elif pays == "JP":
        raisons.append(("!", "Achetée sans la voir : 6 à 8 semaines de bateau, la fiche d'inspection de l'enchère tient lieu de visite"))
    elif pays == conf["marche_revente"]:
        raisons.append(("=", f"Achat en France : {_eur(detail['transport'])} € de déplacement et {_eur(detail['immatriculation'])} € de carte grise comptés"))
    surcout = reserve_defaut - fiche.get("provision_eur", reserve_defaut)
    if surcout > 0 and "prov" not in a:
        raisons.append(("-", f"Réserve de travaux relevée de {_eur(surcout)} € : défaut signalé dans l'annonce"))
    etapes = _etapes(pays, collection, droite, detail, conf)
    # Tout frais que l'outil compte doit apparaître dans les étapes, même un poste ajouté plus tard à score.cout_rendu.
    reste = round(cout - prix_eur - sum(c or 0 for _, _, c in etapes))
    if etapes and reste > 0:
        titre = "Démarches en Espagne" if "demarches_espagne" in detail else "Autres frais comptés"
        etapes.insert(len(etapes) - 1, (titre, "Frais administratifs du pays d'achat, comptés comme dans l'outil.", reste))

    tva, note_tva = score.tva_revente(voiture, revente, conf)
    if note_tva:
        raisons.append(("-", note_tva[0].upper() + note_tva[1:] + f" : {_eur(tva)} €"))
    immo = score.immobilisation(fiche, conf)
    benefice = revente - cout - tva - immo["cout"]
    if immo["cout"]:
        raisons.append(("=", f"Immobilisation : {immo['mois']} mois avant la vente × {_eur(immo['par_mois'])} € (assurance), {_eur(immo['cout'])} € déduits"))
    # Hypothèse affichée : le même achat fait par une société assujettie à la TVA (règles et sources : config.py,
    # statut_acheteur, qui dit aussi pourquoi l'option pour la marge d'un objet de collection importé ne vaut plus).
    societe = None
    if conf.get("statut_acheteur") != "societe":
        conf_s = dict(conf, statut_acheteur="societe")
        total_s, detail_s = score.cout_rendu(voiture, fiche, conf_s)
        tva_s, note_s = score.tva_revente(voiture, revente, conf_s)
        societe = dict(marge=round(revente - (total_s - detail_s["provision_remise_en_etat"]) - tva_s - immo["cout"]), tva=tva_s, note=note_s)
        if note_s:
            raisons.append(("!", f"En société : bénéfice {_eur(societe['marge'])}\u00a0€ au lieu de {_eur(benefice)}\u00a0€ ({note_s.removeprefix("société : ")}, {_eur(tva_s)}\u00a0€)"))
    ecart = (prix_eur - repere) / repere * 100
    if round(ecart) == 0:
        raisons.insert(0, ("=", f"Prix d'achat au niveau du marché français ({_eur(repere)}\u00a0€)"))
    else:
        signe = "+" if ecart < -SOUS_LE_MARCHE_PCT else "-" if ecart > 0 else "="
        raisons.insert(0, (signe, f"Prix d'achat {abs(round(ecart))} % {'sous le' if ecart < 0 else 'au-dessus du'} marché français ({_eur(repere)}\u00a0€)"))
    reserve = a.get("prov", reserve_defaut)
    net = benefice - reserve
    verdict = "a-creuser" if net >= 0 else "neutre" if benefice >= 0 else "trop-cher"
    if net >= 0:
        phrase = f"{'Achetée' if pays == conf['marche_revente'] else 'Rendue'} en France pour {_eur(cout)} € tout compris, revendable vers {_eur(revente)} € : bénéfice même en gardant {_eur(reserve)} € de côté par précaution."
    elif benefice >= 0:
        phrase = "Bénéfice possible si le contrôle technique ne révèle rien. S'il faut réparer, la marge peut disparaître."
    else:
        phrase = f"{'Achetée' if pays == conf['marche_revente'] else 'Rendue'} en France elle coûte {_eur(cout)} €, plus que ce qu'elle vaut ici ({_eur(revente)} €)."
    if not etapes:
        imp = None
    elif benefice >= 0:
        imp = (f"Oui, l'import est couvert : il reste {_eur(benefice)}\u00a0€ une fois la voiture immatriculée en France"
               + ("." if benefice >= reserve else ", mais peu de marge si le contrôle technique demande des réparations."))
    else:
        imp = f"Non, l'import ne couvre pas : la voiture coûte {_eur(-benefice)}\u00a0€ de plus que ce qu'elle vaut en France."
    verifier = liste_visite(fiche, cle, pays, conf)
    return dict(
        id=a["id"], modele=fiche.get("nom_court", fiche["nom"]), modele_id=fiche["id"], titre=a["titre"], annee=annee, km=km, pays=pays,
        lieu=a["lieu"], prix=a["prix"], devise=a["devise"], prix_eur=round(prix_eur), cout=round(cout), revente=round(revente),
        marge=round(benefice), marche=repere, source=source, verdict=verdict, phrase=phrase, raisons=raisons, verifier=verifier,
        url=a["url"], volant="droite" if droite else "gauche", travaux=reserve, risque=risque,
        reserve=score.champ(fiche, cle, "reserve") or [p["texte"] for p in fiche.get("problemes", [])][:3],
        connus=a.get("travaux_connus") or "L'annonce ne signale aucun travaux.", net=round(net),
        frais=dict(transport=detail["transport"], taxes=detail.get("taxes_import", 0), encheres=detail.get("prime_encheres", 0),
                   immat=round(cout - prix_eur - detail["transport"] - detail.get("taxes_import", 0) - detail.get("prime_encheres", 0))),
        etapes=[[titre, texte, round(c) if c else None] for titre, texte, c in etapes], imp=imp, immo=immo,
        ventes_modele=ventes.marche_modele(fiche["id"], _ventes(), conf, cle),
        pourquoi=pourquoi(prix_eur, revente, cout, tva, immo["cout"], benefice, pays, collection, raisons, ventes.marche_modele(fiche["id"], _ventes(), conf, cle), conf),
        societe=societe, ramener=rapatriement.options(pays, detail["transport"], revente, conf["marche_revente"]), paiement=rapatriement.PAIEMENT)
