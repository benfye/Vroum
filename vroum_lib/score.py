"""Valeur de marché, coût rendu en France, marge, scores et verdict."""
import re
import json
from datetime import date
from statistics import median

from . import espagne, signaux, ventes
from .db import lignes


def en_eur(montant, devise, conf):
    if montant is None:
        return None
    taux = conf["taux_change"].get((devise or "EUR").upper())
    return round(montant * taux, 0) if taux else None


def _version_cle(a):
    return a.get("version") or "base"


def _bonus(fiche, cle):
    for v in (fiche or {}).get("versions", []):
        if v["cle"] == cle:
            return v["bonus"]
    return 0.0


def valeur_marche(a, toutes, fiche, conf):
    """Valeur de revente estimée d'une voiture équivalente à conduite à gauche (EUR).

    Ordre : annonces comparables à gauche (même modèle et version) ; sinon même modèle
    ajusté de l'écart de version ; sinon annonces UK ; sinon repère calé sur les ventes réelles (vroum_lib/ventes.py).
    """
    mini = conf["comparables_min"]
    pairs = [b for b in toutes if b["id"] != a["id"] and b.get("modele_id") == a.get("modele_id")
             and b.get("prix_eur") and b.get("statut") != "ecartee" and not _bloquee(b) and not _modifiee(b)]
    cle = _version_cle(a)
    gauche = [b for b in pairs if b.get("conduite") == "gauche"]
    meme = [b for b in gauche if _version_cle(b) == cle]
    base = None
    if len(meme) >= mini:
        echant, base = meme, f"médiane de {len(meme)} annonces comparables (conduite à gauche)"
        facteur = 1.0
    elif len(gauche) >= mini:
        echant = gauche
        facteur = (1 + _bonus(fiche, cle)) / (1 + median([_bonus(fiche, _version_cle(b)) for b in gauche]))
        base = f"médiane de {len(gauche)} annonces du modèle, ajustée de la version"
    elif len(pairs) >= mini:
        echant = pairs
        facteur = (1 + _bonus(fiche, cle)) / (1 + median([_bonus(fiche, _version_cle(b)) for b in pairs]))
        base = f"médiane de {len(pairs)} annonces du modèle (dont UK)"
    else:
        echant, facteur = [], 1.0
    if echant:
        valeur = median([b["prix_eur"] for b in echant]) * facteur
        kms = [b["km"] for b in echant if b.get("km")]
        if a.get("km") and len(kms) >= 3:
            valeur *= facteur_km(a["km"], median(kms))
        return round(valeur * conf["decote_negociation"], 0), base
    valeur, note = repere(fiche, cle, conf)
    if valeur:
        km_ref = ventes.km_repere(fiche, cle, note)
        if a.get("km") and km_ref:
            # même ajustement que pour les annonces comparables : km de l'annonce contre km médian des ventes
            valeur = round(valeur * facteur_km(a["km"], km_ref), 0)
            note += ", ajustée du kilométrage (médiane des ventes : " + f"{km_ref:,}".replace(",", " ") + " km)"
        return valeur, "repère de la fiche modèle (" + note + ")"
    devise = ((fiche or {}).get("prix_repere") or {}).get("devise") or "EUR"
    if devise.upper() not in conf["taux_change"]:
        return None, f"pas assez de données : repère de la fiche en {devise}, devise sans taux de change"
    return None, "pas assez de données : ajouter des annonces de ce modèle"


def repere(fiche, version, conf):
    """Repère de prix de la fiche : (valeur de revente en EUR, note de source) ou (None, None).

    Seule source des repères, pour l'outil comme pour le site. Ordre sur le marché français :
    1. `prix_repere` calé sur des ventes réelles et solide (vroum_lib/ventes.py : au moins 5 ventes en France
       ou en Europe à conduite à gauche, version non mélangée) ;
    2. `repere_fr` de la version ;
    3. ventes réelles de cette version en France ou en Europe à gauche, même peu nombreuses (mieux qu'un écart
       de version estimé) ;
    4. `repere_fr` de la fiche × écart de version ;
    5. `prix_repere` fragile (peu de ventes, ventes britanniques) : la note le dit et le verdict est bridé.
    La décote de négociation est retirée d'un `prix_repere` écrit à la main (cote, prix affichés), pas d'un
    repère calculé sur des ventes conclues ni de `repere_fr`.
    `version` : clé de version ou None.
    """
    fiche = fiche or {}
    v = next((x for x in fiche.get("versions", []) if x["cle"] == version), None) or {}
    bonus = v.get("bonus", 0.0)
    rep = fiche.get("prix_repere") or {}
    des_ventes = "versions" in rep  # repère calculé par vroum_lib/ventes.py, pas écrit à la main dans la fiche
    brut, note = ventes.valeur_repere(fiche, version or "base")
    valeur = en_eur(brut, rep.get("devise") or "EUR", conf) if brut else None
    if valeur:
        # prix conclus : pas de décote de négociation (biais mesuré −10 % avec, −2 % sans : data/ventes/README.md)
        valeur = round(valeur * (1 if des_ventes else conf["decote_negociation"]), 0)
    solide = bool(valeur) and des_ventes and ventes.FRAGILE not in note
    ventes_de_la_version = (bool(valeur) and bool(version)
                            and rep.get("versions", {}).get(version, {}).get("niveau", ventes.NIVEAUX[3]) != ventes.NIVEAUX[3])
    if conf["marche_revente"] == "FR" and not solide:
        if v.get("repere_fr"):
            return round(v["repere_fr"]["valeur"]), v["repere_fr"]["note"]
        if fiche.get("repere_fr") and not ventes_de_la_version:
            return round(fiche["repere_fr"]["valeur"] * (1 + bonus)), fiche["repere_fr"]["note"]
    if valeur:
        return valeur, note
    return None, None


def champ(fiche, version, nom, defaut=None):
    """Champ de la fiche, redéfini par la version si elle le porte (repere_fr, reserve, verif_rapide)."""
    v = next((x for x in (fiche or {}).get("versions", []) if x["cle"] == version), None) or {}
    return v.get(nom, (fiche or {}).get(nom, defaut))


def est_collection(a, conf, aujourdhui=None):
    """Vrai si la voiture a l'âge du régime collection (30 ans). L'année courante ne se lit qu'ici."""
    if not a.get("annee"):
        return False
    return (aujourdhui or date.today()).year - a["annee"] >= conf["age_collection"]


def facteur_km(km, km_reference):
    """Ajustement de la valeur selon le kilométrage : −15 % par doublement, borné à ±15 %."""
    return max(0.85, min(1.15, 1 - 0.15 * (km / km_reference - 1)))


def _modifiee(b):
    return '"modifiee"' in (b.get("alertes") or "")


def _bloquee(b):
    try:
        return any(x["gravite"] == "bloquant" for x in json.loads(b.get("alertes") or "[]"))
    except ValueError:
        return False


# Provisions supplémentaires (EUR) quand l'annonce évoque un problème : hypothèses à ajuster.
SURCOUTS = {"non-roulante": 3000, "joint-culasse": 1500, "rouille": 1000, "accident": 1000, "ct-defavorable": 600, "mot-rouille": 1000}


def frais_carte_grise(cv, age, conf):
    """Carte grise : tarif régional x chevaux fiscaux, moitié prix à partir de 10 ans, plus les taxes fixes.

    Sources et dates dans vroum_lib/config.py. Pas de malus CO2 avant 2015.
    """
    if conf.get("frais_immatriculation_eur") is not None:
        return conf["frais_immatriculation_eur"]
    regionale = cv * conf["tarif_cheval_fiscal_eur"]
    if age is not None and age >= conf["age_demi_tarif_carte_grise"]:
        regionale /= 2
    return round(regionale + conf["taxes_fixes_carte_grise_eur"])


def immobilisation(fiche, conf):
    """Coût de garder la voiture jusqu'à sa vente : {"mois", "par_mois", "cout"} (réglage « immobilisation » de config.py ;
    une fiche modèle peut donner son propre délai « mois_vente »)."""
    r = conf.get("immobilisation") or {}
    mois = fiche.get("mois_vente", r.get("mois_vente", 0)) or 0
    par_mois = r.get("cout_mois_eur", 0) or 0
    return {"mois": mois, "par_mois": par_mois, "cout": round(mois * par_mois)}


def tva_revente(a, revente, conf):
    """TVA qu'une société assujettie doit sur la revente (0 pour un particulier). Sources dans config.py.

    Import hors UE : TVA sur tout le prix de vente, 5,5 % en collection, sinon 20 %.
    Achat en France ou dans l'UE à un particulier : TVA sur la marge seulement.
    Renvoie (montant, explication).
    """
    if conf.get("statut_acheteur") != "societe" or not revente:
        return 0, None
    pct = lambda t: f"{t * 100:g}".replace(".", ",") + " %"
    if a.get("pays") in conf.get("pays_tiers", ["GB"]):
        modifiee = any(x["code"] == "modifiee" for x in a.get("_alertes", []))
        taux = conf["taxe_import_collection"] if est_collection(a, conf) and not modifiee else conf["tva_revente_normale"]
        return round(revente * taux / (1 + taux)), f"société : TVA de {pct(taux)} due sur tout le prix de revente (bien importé)"
    if not a.get("prix_eur"):
        return 0, None  # prix d'achat inconnu : marge inconnue, rien à calculer
    # Tout autre pays est traité comme la France ou l'UE, comme dans cout_rendu (douane comptée pour les pays tiers seulement).
    taux = conf["tva_revente_normale"]
    marge = max(0, revente - a["prix_eur"])
    return round(marge * taux / (1 + taux)), f"société : TVA de {pct(taux)} due sur la marge (achat à un particulier, hypothèse)"


def prime_encheres(url, prix_eur, conf):
    """Prime acheteur d'une maison de ventes (réglage primes_encheres), TVA comprise : {"cout", "nom", "note"} ou None.

    Réglage par site : taux (ou paliers [[plafond_gbp, taux], ...] choisis selon le prix, taux_au_dela sur la part
    au-dessus du dernier plafond), min_gbp, fixe_eur, tva (0 si la prime est déjà TTC), source datée.
    """
    host = re.sub(r"^https?://", "", (url or "").lower()).split("/")[0]
    host = re.sub(r"^(www|classic|online|auction)\.", "", host)
    m = (conf.get("primes_encheres") or {}).get(host)
    if not m or not prix_eur:
        return None
    if m.get("paliers"):
        taux_gbp = conf["taux_change"].get("GBP") or 1
        prix_gbp = prix_eur / taux_gbp
        plafond_max, taux_max = m["paliers"][-1]
        taux = next((t for plafond, t in m["paliers"] if prix_gbp <= plafond), taux_max)
        if prix_gbp <= plafond_max:
            hors_tva = prix_eur * taux
        else:
            hors_tva = en_eur(plafond_max, "GBP", conf) * taux_max + (prix_eur - en_eur(plafond_max, "GBP", conf)) * m["taux_au_dela"]
        bareme = " / ".join(f"{t * 100:g} % jusqu'à {pl:,} £".replace(",", " ") for pl, t in m["paliers"])
        if m.get("taux_au_dela") is not None:
            bareme += f" / {m['taux_au_dela'] * 100:g} % au-delà"
    else:
        hors_tva = prix_eur * m["taux"]
        bareme = f"{m['taux'] * 100:g} %"
    if m.get("min_gbp"):
        hors_tva = max(hors_tva, en_eur(m["min_gbp"], "GBP", conf))
        bareme += f" (au moins {m['min_gbp']} £)"
    hors_tva += m.get("fixe_eur", 0)
    if m.get("fixe_eur"):
        bareme += f" + {m['fixe_eur']} €"
    tva = m.get("tva", 0)
    cout = round(hors_tva * (1 + tva))
    tva_txt = f" + TVA {tva * 100:g} %" if tva else ""
    return {"cout": cout, "nom": m["nom"], "note": f"prime acheteur {m['nom']} : {bareme}{tva_txt} ; {m['source']}"}


def cout_rendu(a, fiche, conf):
    """Coût total pour avoir la voiture immatriculée en France, provision de remise en état comprise."""
    prix = a.get("prix_eur") or 0
    pays = a.get("pays") or "autre"
    transport = conf["transport_eur"].get(pays, conf["transport_eur"]["autre"]) if pays != conf["marche_revente"] else conf["transport_eur"].get(pays, 0)
    detail = {"prix": prix, "transport": transport}
    p = prime_encheres(a.get("url"), prix, conf)
    if p:
        detail["prime_encheres"] = p["cout"]
        detail["note_prime_encheres"] = p["note"]
    if not prix:
        detail["note_prix"] = "prix absent de l'annonce : coût calculé hors prix d'achat, marge non calculée"
    if pays == "ES" and pays != conf["marche_revente"]:
        detail.update(espagne.couts(a, conf, transport))
        transport = detail["transport"]
    collection = est_collection(a, conf)
    modifiee = any(x["code"] == "modifiee" for x in a.get("_alertes", []))
    pct = lambda t: f"{t * 100:g}".replace(".", ",") + " %"
    if pays in conf.get("pays_tiers", ["GB"]):
        assiette = prix + detail.get("prime_encheres", 0) + transport  # la prime fait partie du prix payé
        societe = conf.get("statut_acheteur") == "societe"  # la TVA d'import se déduit : seuls les droits restent
        if collection and not modifiee:
            detail["taxes_import"] = 0 if societe else round(assiette * conf["taxe_import_collection"])
            detail["note_taxes"] = f"véhicule de collection ({conf['age_collection']} ans ou plus, d'origine) : {pct(conf['taxe_import_collection'])}"
            if a.get("annee") and date.today().year - a["annee"] == conf["age_collection"]:
                detail["note_taxes"] += f" ; attention : les {conf['age_collection']} ans se comptent à la date de 1re immatriculation, à vérifier avant d'acheter"
        else:
            pref = bool(a.get("origine_preferentielle"))  # déclaration d'origine de l'exportateur (accord UE-Corée)
            taux_droits = conf["droits_douane_preferentiel"] if pref else conf["droits_douane_normal"]
            droits = assiette * taux_droits
            detail["taxes_import"] = round(droits if societe else droits + (assiette + droits) * conf["tva_import_normale"])
            detail["note_taxes"] = (f"moins de {conf['age_collection']} ans ou modifiée : {pct(taux_droits)} de droits"
                                    f"{' (origine préférentielle prouvée)' if pref else ''} + {pct(conf['tva_import_normale'])} de TVA")
            if pays == "KR" and not pref:
                detail["note_taxes"] += " ; 0 % de droits possible pour une voiture fabriquée en Corée avec la déclaration d'origine de l'exportateur"
            if pays == "JP" and not pref:
                detail["note_taxes"] += " ; 0 % de droits possible pour une voiture fabriquée au Japon avec la preuve d'origine (accord UE-Japon)"
        if societe:
            detail["note_taxes"] += " ; société : TVA d'import déduite, non comptée"
    # Carte grise à refaire dans tous les cas (même achat en France) ; à l'import s'ajoute
    # l'attestation FFVE (collection) ou le certificat de conformité (homologation).
    age = date.today().year - a["annee"] if a.get("annee") else None
    cv = a.get("cv") or (fiche or {}).get("cv") or conf["cv_fiscaux_defaut"]
    detail["immatriculation"] = frais_carte_grise(cv, age, conf)
    if conf.get("frais_immatriculation_eur") is None:
        detail["note_immatriculation"] = f"carte grise pour {cv} CV"
    if a.get("annee") and a["annee"] >= conf["annee_fin_exoneration_malus"] and pays != conf["marche_revente"]:
        detail["note_malus"] = "malus CO2 possible (1re immatriculation en 2015 ou après) : non compté"
    if pays != conf["marche_revente"]:
        # Voiture modifiée : pas d'attestation FFVE (elle exige l'état d'origine), donc homologation classique.
        detail["homologation"] = conf["frais_ffve_eur"] if collection and not modifiee else conf["frais_homologation_eur"]
        if not (collection and not modifiee) and pays in conf.get("pays_sans_coc", []):
            detail["homologation"] = conf["frais_reception_isolee_eur"]
            detail["note_homologation"] = "modèle du marché local sans certificat de conformité européen : réception à titre isolé à la Dreal"
        if pays in conf["pays_ct_a_refaire"]:
            detail["controle_technique"] = conf["frais_controle_technique_eur"]
    if a.get("conduite") == "droite":
        detail["adaptation_conduite_droite"] = conf["adaptation_conduite_droite_eur"]
    provision = (fiche or {}).get("provision_eur", 2000)
    codes = {x["code"] for x in a.get("_alertes", [])}
    provision += sum(v for c, v in SURCOUTS.items() if c in codes)
    detail["provision_remise_en_etat"] = provision
    total = sum(v for k, v in detail.items() if isinstance(v, (int, float)))
    return round(total), detail


def _alertes_ajoutees(con, a):
    """Alertes qui ne viennent pas du texte ni du prix : Espagne, dernière vérification."""
    alertes = espagne.alertes(a) if a.get("pays") == "ES" else []
    verif = con.execute("SELECT alertes FROM verifications WHERE annonce_id=? ORDER BY id DESC LIMIT 1", (a["id"],)).fetchone()
    return alertes + (json.loads(verif[0] or "[]") if verif else [])


def note_risque(alertes, forts):
    """Risque sur 100 : poids des alertes moins bonus des points forts (vroum_lib.signaux), borné à 0-100."""
    return max(0, min(100, sum(x["poids"] for x in alertes) - sum(f["bonus"] for f in forts)))


def _analyser(a, toutes, fiche, conf):
    valeur, base = valeur_marche(a, toutes, fiche, conf)
    alertes, forts = signaux.analyser(a, fiche, valeur, confiance_forte=bool(base) and base.startswith("médiane"))
    return valeur, base, alertes, forts


def evaluer_tout(con, fiches, conf):
    """Note toutes les annonces. Le résultat ne dépend que des données, pas d'un calcul précédent.

    Les comparables excluent les annonces modifiées ou bloquantes. Ces exclusions se recalculent ici, en deux
    temps : d'abord sur les alertes hors prix, ce qui donne des valeurs provisoires et désigne les prix irréels ;
    puis les prix irréels sortent à leur tour des comparables pour le calcul définitif.
    """
    par_id = {f["id"]: f for f in fiches}
    toutes = lignes(con)
    ajoutees, hors_prix = {}, {}
    for a in toutes:
        ajoutees[a["id"]] = _alertes_ajoutees(con, a)
        hors_prix[a["id"]] = signaux.analyser(a, par_id.get(a.get("modele_id")))[0] + ajoutees[a["id"]]
        a["alertes"] = json.dumps(hors_prix[a["id"]], ensure_ascii=False)
    irreels = [a for a in toutes
               if any(x["code"] == "prix-irreel" for x in _analyser(a, toutes, par_id.get(a.get("modele_id")), conf)[2])]
    for a in irreels:
        a["alertes"] = json.dumps(hors_prix[a["id"]] + [{"code": "prix-irreel", "gravite": "bloquant"}], ensure_ascii=False)
    for a in toutes:
        fiche = par_id.get(a.get("modele_id"))
        valeur, base, alertes, forts = _analyser(a, toutes, fiche, conf)
        alertes += ajoutees[a["id"]]
        a["_alertes"] = alertes
        cout, detail = cout_rendu(a, fiche, conf)
        revente = valeur
        if valeur and a.get("conduite") == "droite" and conf["marche_revente"] == "FR":
            revente = round(valeur * (1 - conf["decote_conduite_droite"]))
            detail["note_revente"] = f"décote conduite à droite de {conf['decote_conduite_droite'] * 100:g} % appliquée à la revente en France"
        if revente and any(x["code"] == "modifiee" for x in alertes):
            revente = round(revente * 0.75)
            detail["note_revente"] = (detail.get("note_revente", "") + " ; décote de 25 % : voiture modifiée, moins recherchée par les collectionneurs").strip(" ;")
        tva, note_tva = tva_revente(a, revente, conf)
        if note_tva:
            detail["note_tva_revente"] = f"{note_tva} : {tva} EUR retirés de la marge"
        immo = immobilisation(fiche or {}, conf)
        if immo["cout"]:
            detail["note_immobilisation"] = f"{immo['mois']} mois avant la vente × {immo['par_mois']} EUR (assurance) retirés de la marge"
        marge = round(revente - cout - tva - immo["cout"]) if revente and a.get("prix_eur") else None

        risque = note_risque(alertes, forts)
        if marge is not None and cout:
            opp = 50 + 120 * (marge / cout) + ((fiche or {}).get("demande", 3) - 3) * 5
            if base and base.startswith("repère"):
                opp = min(opp, 70)  # estimation fragile : jamais « excellente » sans annonces comparables
                if ventes.FRAGILE in base:
                    opp = min(opp, 59)  # repère fragile : jamais « à creuser » sur ce seul repère
                base += " · confiance faible, ajoute des annonces de ce modèle"
            opp = round(max(0, min(100, opp)))
        else:
            opp = None
        if any(x["gravite"] == "bloquant" for x in alertes) or a.get("statut") == "ecartee":
            verdict = "ecarter"
        elif risque >= 50:
            verdict = "prudence"
        elif opp is None:
            verdict = "a-estimer"
        elif opp >= 60 and risque < 30:
            verdict = "a-creuser"
        elif opp < 40:
            verdict = "trop-cher"
        else:
            verdict = "neutre"
        con.execute("""UPDATE annonces SET valeur_marche_eur=?, base_valeur=?, cout_rendu_eur=?, detail_cout=?,
                       marge_eur=?, score_opportunite=?, score_risque=?, verdict=?, alertes=?, points_forts=? WHERE id=?""",
                    (revente, base, cout, json.dumps(detail, ensure_ascii=False), marge, opp, risque, verdict,
                     json.dumps(alertes, ensure_ascii=False), json.dumps(forts, ensure_ascii=False), a["id"]))
    con.commit()
    return len(toutes)
