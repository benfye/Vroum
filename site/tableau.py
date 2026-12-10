#!/usr/bin/env python3
"""Génère l'accueil du tableau de bord : site/tableau.html.

    python3 site/tableau.py              taux GBP du jour (BCE)
    python3 site/tableau.py --hors-ligne taux de la configuration, sans réseau

Page publique : annonces, classement et risques seulement. Rien sur nos voitures, nos vendeurs ou nos comptes.
Aucun chiffre défini ici : offres chiffrées par build.py (vroum_lib/offres.py), classement par vroum_lib/priorite.py.
"""
import argparse
import html
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
sys.path.insert(0, ICI)

import build  # noqa: E402
from vroum_lib import offres, priorite  # noqa: E402
from vroum_lib.config import charger_config, charger_fiches, maj_taux_bce  # noqa: E402

PAYS = {"FR": "France", "GB": "Royaume-Uni", "ES": "Espagne", "PT": "Portugal", "HU": "Hongrie", "DE": "Allemagne",
        "IT": "Italie", "BE": "Belgique", "NL": "Pays-Bas", "autre": "autre pays"}
SYMBOLE = {"EUR": "€", "GBP": "£"}
PIED_RISQUE = {"-": ("moins", "Défaut connu"), "!": ("alerte", "Information manquante")}
A_FAIRE = ("Demande au vendeur le numéro de série, une photo de la carte grise à son nom et les factures d'entretien. "
           "Ne verse rien, même un acompte, avant d'avoir vu la voiture et ces papiers.")

e = html.escape


def nombre(x):
    return f"{abs(round(x)):,}".replace(",", " ")


def eur(x):
    return nombre(x) + " €"


def signe(x):
    return ("−" if x < 0 else "+") + eur(x)


def montant(x, devise):
    return nombre(x) + " " + SYMBOLE.get(devise, devise)


def releve_precedent(dossier=ICI):
    """Relevé précédent (data_v2.json) ramené à {id, prix, devise}."""
    with open(os.path.join(dossier, "data_v2.json"), encoding="utf-8") as f:
        return [dict(id=d["url"].rstrip("/").split("/")[-1], prix=d["prix"], devise=d["devise"]) for d in json.load(f)]


def releve_courant(dossier=ICI):
    with open(os.path.join(dossier, "listings.jsonl"), encoding="utf-8") as f:
        return [json.loads(ligne) for ligne in f if ligne.strip()]


def preparer(annonces, fiches, conf, avant, apres):
    """Renvoie (à traiter d'abord, les autres, écarts) ; chaque offre porte `priorite` et `prix_max`."""
    chiffrees, _ = build.construire(annonces, fiches, conf)
    ecarts = priorite.changements(avant, apres)
    devant, reste = priorite.classer(chiffrees, ecarts)
    brutes = {a["id"]: a for a in annonces}
    for o in devant:
        o["prix_max"] = priorite.prix_max(brutes[o["id"]], fiches, conf)
    return devant, reste, ecarts


def lien(o, texte=None):
    t = e(texte or o["titre"])
    return f'<a href="{e(o["url"], quote=True)}" target="_blank" rel="noopener">{t}</a>' if o["url"].startswith(("http://", "https://")) else t


def carte(rang, o):
    p = o["priorite"]
    R = priorite.risques(o)
    meta = " · ".join(str(x) for x in [o["annee"], f"{nombre(o['km'])} km" if o.get("km") else None,
                                        "volant à droite" if o["volant"] == "droite" else None, o.get("lieu")] if x)
    pays = "France" if o["pays"] == "FR" else "Import " + PAYS.get(o["pays"], o["pays"])
    if o.get("prix_max") is None:
        maxi = "Aucun prix d'achat ne laisse la réserve de travaux intacte : à prendre seulement si elle est saine."
    elif o["prix_max"] >= o["prix"]:
        maxi = f"Prix d'achat maximum : {montant(o['prix_max'], o['devise'])}. Le prix affiché ({montant(o['prix'], o['devise'])}) passe déjà."
    else:
        maxi = (f"Prix d'achat maximum : {montant(o['prix_max'], o['devise'])}, soit {montant(o['prix'] - o['prix_max'], o['devise'])} "
                f"à négocier sur les {montant(o['prix'], o['devise'])} affichés.")
    parts = "".join(f'<li><span class="pts">{pts}<small>/{mx}</small></span><span><b>{e(lib)}</b> : {e(pq)}</span></li>' for lib, pts, mx, pq in p["parts"])
    risq = "".join(f'<li class="{PIED_RISQUE[s][0]}"><span class="pic" aria-hidden="true">{"!" if s == "!" else "−"}</span>'
                   f'<span><span class="vh">{PIED_RISQUE[s][1]} : </span>{e(t)}</span></li>' for s, t in R) or "<li>Aucune alerte dans l'annonce. Ça ne remplace pas une visite.</li>"
    verif = f'<p class="verif"><b>À vérifier sur place :</b> {e(o["verifier"][0])}</p>' if o.get("verifier") else ""
    return f"""<article class="carte">
 <div class="tete"><span class="rang">{rang}</span>
  <div class="qui"><h3>{lien(o)}</h3><p class="meta"><span class="tag">{e(pays)}</span>{e(meta)}</p></div>
  <div class="note"><b>{p['total']}</b><small>/100</small><span>priorité</span></div></div>
 <p class="phrase">{e(o['phrase'])}</p>
 <dl class="chiffres">
  <div><dt>Achat</dt><dd>{eur(o['prix_eur'])}</dd></div>
  <div><dt>Rendue en France</dt><dd>{eur(o['cout'])}</dd></div>
  <div><dt>Revente estimée</dt><dd>{eur(o['revente'])}</dd></div>
  <div class="fort"><dt>Bénéfice avant travaux</dt><dd class="{'pos' if o['marge'] >= 0 else 'neg'}">{signe(o['marge'])}</dd></div>
  <div><dt>Après réserve de {eur(o['travaux'])}</dt><dd class="{'pos' if o['net'] >= 0 else 'neg'}">{signe(o['net'])}</dd></div>
 </dl>
 <p class="maxi">{e(maxi)}</p>
 <div class="deux">
  <section><h4>Risques</h4><ul class="risques">{risq}</ul>{verif}</section>
  <section><h4>Pourquoi cette place</h4><ul class="parts">{parts}</ul></section>
 </div>
 <p class="suite"><b>À faire maintenant :</b> {e(A_FAIRE)}</p>
 <p class="src">Revente : {e(o['source'])}</p>
</article>"""


def ligne(o, extra=""):
    return (f'<li><span class="l1">{lien(o)}</span><span class="l2">{e(PAYS.get(o["pays"], o["pays"]))} · {montant(o["prix"], o["devise"])}{extra}</span>'
            f'<span class="l3 {"pos" if o["marge"] >= 0 else "neg"}">{signe(o["marge"])}</span></li>')


def bloc(titre, aide, items, vide):
    corps = f'<ul class="lignes">{"".join(items)}</ul>' if items else f'<p class="vide">{e(vide)}</p>'
    return f'<section class="bloc"><h3>{e(titre)} <span>{len(items)}</span></h3><p class="aide">{e(aide)}</p>{corps}</section>'


def rendre(devant, reste, ecarts, conf, maj, gabarit):
    tous = devant + reste
    par_id = {o["id"]: o for o in tous}
    nouvelles = sorted((par_id[i] for i in ecarts["nouvelles"] if i in par_id), key=lambda o: -o["marge"])
    disparues = sorted((par_id[i] for i in ecarts["disparues"] if i in par_id), key=lambda o: -o["marge"])
    baisses = [(par_id[b["id"]], b) for b in ecarts["baisses"] if b["id"] in par_id]
    pays = {}
    for o in tous:
        pays[o["pays"]] = pays.get(o["pays"], 0) + 1
    tuiles = [(len(tous), "annonces suivies", " · ".join(f"{PAYS.get(k, k)} {v}" for k, v in sorted(pays.items(), key=lambda kv: -kv[1]))),
              (len(devant), "à traiter d'abord", "bénéfice possible avant travaux"),
              (len(nouvelles), "nouvelles", "depuis le relevé précédent"),
              (len(baisses), "baisses de prix", "depuis le relevé précédent"),
              (len(disparues), "pas revues", "à revérifier avant d'appeler")]
    h_tuiles = "".join(f'<div class="tuile"><b>{n}</b><span>{e(t)}</span><small>{e(d)}</small></div>' for n, t, d in tuiles)
    h_devant = "".join(carte(i + 1, o) for i, o in enumerate(devant)) or '<p class="vide">Aucune annonce ne laisse de bénéfice avant travaux dans ce relevé.</p>'
    h_bouge = (bloc("Baisses de prix", "Le vendeur a baissé son prix : bon moment pour appeler.",
                    [ligne(o, f" (était {montant(b['avant'], o['devise'])})") for o, b in baisses], "Aucune baisse entre les deux relevés.")
               + bloc("Nouvelles annonces", "Absentes du relevé précédent. Classées par bénéfice avant travaux.",
                      [ligne(o) for o in nouvelles], "Aucune nouvelle annonce.")
               + bloc("Pas revues au dernier relevé", "Peut-être vendues ou retirées. Elles restent affichées tant qu'on ne l'a pas vérifié.",
                      [ligne(o) for o in disparues], "Toutes les annonces ont été revues."))
    bareme = (f"Sur 100 : bénéfice après réserve de travaux ({priorite.POINTS_MARGE} points, tous acquis à "
              f"{round(priorite.MARGE_PLEINE * 100)} % du coût rendu), confiance dans le prix de revente ({priorite.POINTS_CONFIANCE}), "
              f"risque ({priorite.POINTS_RISQUE}, moins {priorite.PENALITE['-']} par défaut connu et {priorite.PENALITE['!']} par information manquante), "
              f"fraîcheur ({priorite.POINTS_FRAICHEUR}). Une annonce sans bénéfice avant travaux n'est jamais mise en avant. "
              "Ce barème est une hypothèse de travail : il sera recalé sur nos achats réels.")
    plafond = nombre(offres.PLAFOND_EUR)
    taux = f"{conf['taux_change']['GBP']:g}".replace(".", ",")
    for cle, val in (("__TUILES__", h_tuiles), ("__DEVANT__", h_devant), ("__BOUGE__", h_bouge), ("__BAREME__", e(bareme)),
                     ("__MAJ__", e(maj or "date non renseignée")), ("__PLAFOND__", plafond), ("__TAUX__", taux), ("__N__", str(len(tous)))):
        gabarit = gabarit.replace(cle, val)
    return gabarit


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", help="chemin de config.json")
    p.add_argument("--hors-ligne", action="store_true", help="ne pas demander le taux GBP du jour à la BCE")
    args = p.parse_args(argv)
    conf = charger_config(args.config)
    if not args.hors_ligne:
        conf = maj_taux_bce(conf)
    annonces = build.charger_annonces()
    devant, reste, ecarts = preparer(annonces, charger_fiches(), conf, releve_precedent(), releve_courant())
    with open(os.path.join(ICI, "tableau_page.html"), encoding="utf-8") as f:
        gabarit = f.read()
    page = rendre(devant, reste, ecarts, conf, build.date_releve(annonces), gabarit)
    with open(os.path.join(ICI, "tableau.html"), "w", encoding="utf-8") as f:
        f.write(page)
    for o in devant:
        print(f"{o['priorite']['total']:>3}/100 {o['marge']:>6} {o['net']:>6} {o['titre'][:44]}")
    print(f"{len(devant)} à traiter d'abord sur {len(devant) + len(reste)} annonces")
    return devant, reste, ecarts


if __name__ == "__main__":
    main()
