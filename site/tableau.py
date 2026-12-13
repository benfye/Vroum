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
import re
import sys
from urllib.parse import quote

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
sys.path.insert(0, ICI)

import build  # noqa: E402
from vroum_lib import preferences, priorite  # noqa: E402
from vroum_lib.config import charger_config, charger_fiches, maj_taux_bce  # noqa: E402

PAYS = {"FR": "France", "GB": "Royaume-Uni", "KR": "Corée du Sud", "JP": "Japon", "ES": "Espagne", "PT": "Portugal", "HU": "Hongrie", "DE": "Allemagne",
        "IT": "Italie", "BE": "Belgique", "NL": "Pays-Bas", "autre": "autre pays"}
SYMBOLE = {"EUR": "€", "GBP": "£", "KRW": "₩", "JPY": "¥"}
PIED_RISQUE = {"-": ("moins", "Point négatif"), "!": ("alerte", "Information manquante")}
PAPIERS = {
    "FR": "une photo de la carte grise au nom du vendeur et le certificat de situation administrative (non-gage) de moins de 15 jours",
    "GB": "une photo du V5C (la carte grise anglaise) au nom du vendeur et le numéro de plaque, pour lire l'historique des contrôles (MOT) sur gov.uk",
    "KR": "une photo du certificat d'immatriculation coréen au nom du vendeur et le rapport d'historique des sinistres (Carhistory), puis des photos datées du dessous de caisse",
    "JP": "la fiche d'inspection de l'enchère traduite (note et schéma des défauts) et le certificat de radiation pour l'export, puis des photos datées du dessous de caisse",
}
PAPIERS_AUTRES = "une photo du certificat d'immatriculation au nom du vendeur"
GLOSSAIRE = [
    ("Relevé", "la liste des annonces notée à une date donnée. Entre deux relevés, des annonces arrivent, baissent ou disparaissent."),
    ("Rendue en France", "tout ce que la voiture coûte une fois immatriculée en France : achat, transport, taxes d'import, papiers."),
    ("Revente estimée", "le prix auquel elle devrait se vendre en France, d'après un repère du marché ajusté à cette voiture."),
    ("Bénéfice avant travaux", "revente estimée moins coût rendu en France. Aucun travaux compté."),
    ("Réserve de travaux", "une somme gardée de côté par précaution, fixée par modèle. Ce n'est pas un devis."),
    ("Prix d'achat maximum", "le prix au-dessus duquel le bénéfice ne couvre plus la réserve de travaux."),
    ("Priorité", "une note sur 100 qui range les annonces. Elle sert à choisir qui appeler en premier, pas à décider d'acheter."),
    ("Pas revue", "annonce du relevé précédent, absente du dernier. Peut-être vendue."),
]

e = html.escape


def nombre(x):
    return f"{abs(round(x)):,}".replace(",", " ")


def eur(x):
    return nombre(x) + " €"


def signe(x):
    return ("−" if x < 0 else "+") + eur(x)


def montant(x, devise):
    return nombre(x) + " " + SYMBOLE.get(devise, devise)


def cle(a):
    """Identifiant commun aux deux relevés : la fin de l'adresse de l'annonce."""
    return a["url"].rstrip("/").split("/")[-1]


def releve_precedent(dossier=ICI):
    """Relevé précédent (data_v2.json) ramené à {id, prix, devise}."""
    with open(os.path.join(dossier, "data_v2.json"), encoding="utf-8") as f:
        return [dict(id=cle(d), prix=d["prix"], devise=d["devise"]) for d in json.load(f)]


def releve_courant(dossier=ICI):
    """Dernier relevé (listings.jsonl) ramené à {id, prix, devise}, avec la même clé que le précédent."""
    with open(os.path.join(dossier, "listings.jsonl"), encoding="utf-8") as f:
        return [dict(id=cle(a), prix=a["prix"], devise=a["devise"]) for a in map(json.loads, filter(str.strip, f))]


def preparer(annonces, fiches, conf, avant, apres):
    """Renvoie (à traiter d'abord, les autres, écarts) ; chaque offre porte `priorite`, et `prix_max` si elle est mise en avant.

    Les écarts sont calculés sur la clé d'adresse puis ramenés aux identifiants des offres.
    """
    chiffrees, _ = build.construire(annonces, fiches, conf)
    ids = {cle(a): a["id"] for a in annonces}
    ecarts = priorite.changements(avant, apres)
    ecarts = {"nouvelles": [ids[i] for i in ecarts["nouvelles"] if i in ids],
              "disparues": [ids[i] for i in ecarts["disparues"] if i in ids],
              "baisses": [dict(b, id=ids[b["id"]]) for b in ecarts["baisses"] if b["id"] in ids],
              "hausses": [dict(b, id=ids[b["id"]]) for b in ecarts["hausses"] if b["id"] in ids]}
    devant, reste = priorite.classer(chiffrees, ecarts)
    brutes = {a["id"]: a for a in annonces}
    for o in devant:
        o["prix_max"] = priorite.prix_max(brutes[o["id"]], fiches, conf)
    return devant, reste, ecarts


CHAMPS_PREFS = ("prix_eur", "annee", "pays", "modele_id", "km", "marge")


def attr_prefs(o):
    """Attribut lu par site/preferences.js pour filtrer la carte selon les préférences."""
    return f' data-prefs="{e(json.dumps({k: o.get(k) for k in CHAMPS_PREFS}), quote=True)}"'


def barre_filtres(prefs, pays_presents):
    """Une seule barre (fye, 11/12/2026 : « compliqué pour rien ») : recherche, budget, pays, tri ;
    le reste replié sous « Plus de filtres ». Le filtre reste dans ce navigateur (site/preferences.js)."""
    plafond = prefs["budget_max_eur"]
    budgets = [plafond] + [b for b in (7000, 5000, 3000) if b < plafond]
    o_budget = "".join(f'<option value="{b}">Max {nombre(b)} €</option>' for b in budgets)
    o_pays = '<option value="">Tous pays</option>' + "".join(
        f'<option value="{e(k, quote=True)}">{e(PAYS.get(k, k))}</option>' for k in pays_presents)
    def nb(id_, libelle, aide):
        return f'<label><span>{e(libelle)}</span><input id="{id_}" type="number" inputmode="numeric" placeholder="{e(aide)}"></label>'
    return f"""<div class="filtres" role="search" aria-label="Chercher et trier les annonces">
 <label class="cherche"><span class="vh">Chercher une annonce</span><input type="search" id="q" placeholder="Chercher : 190, MX-5…" autocomplete="off"></label>
 <label class="vh" for="f-budget">Budget d'achat</label><select id="f-budget">{o_budget}</select>
 <label class="vh" for="f-pays">Pays</label><select id="f-pays">{o_pays}</select>
 <label class="vh" for="f-tri">Ordre</label><select id="f-tri"><option value="">Tri : priorité</option><option value="marge">Tri : bénéfice</option><option value="prix">Tri : prix bas</option></select>
 <details class="plus" id="f-plus"><summary class="puce">Plus de filtres<span id="f-actifs"></span></summary>
  <div class="plus-corps">
   {nb("f-annee-min", "Année mini", str(prefs["annee_min"]))}{nb("f-annee-max", "Année maxi", str(prefs["annee_max"]))}
   {nb("f-km", "Kilométrage maxi", "sans limite")}{nb("f-marge", "Bénéfice mini (€)", "sans limite")}
   <label class="case"><input type="checkbox" id="f-suivies"> Cacher celles déjà suivies</label>
   <button type="button" class="puce" id="f-raz">Tout effacer</button>
  </div></details>
 <p class="compte" id="compte" role="status"></p>
</div>"""


def lien(o, texte=None):
    t = e(texte or o["titre"])
    return f'<a href="{e(o["url"], quote=True)}" target="_blank" rel="noopener">{t}</a>' if o["url"].startswith(("http://", "https://")) else t


def phrase_prix_max(o):
    m, prix, d = o.get("prix_max"), o["prix"], o["devise"]
    if m is None:
        return "Aucun prix d'achat ne laisse la réserve de travaux intacte : à prendre seulement si elle est saine."
    if m >= prix:
        return f"Prix d'achat maximum : {montant(m, d)}. Le prix affiché ({montant(prix, d)}) passe déjà. Au-dessus, le bénéfice ne couvre plus la réserve de travaux."
    rabais = (prix - m) / prix
    fin = " : peu réaliste, à garder comme plafond de négociation." if rabais > priorite.RABAIS_REALISTE else "."
    return (f"Prix d'achat maximum pour que le bénéfice couvre la réserve de travaux : {montant(m, d)}, "
            f"soit {montant(prix - m, d)} de rabais ({round(rabais * 100)} %) sur les {montant(prix, d)} affichés{fin}")


def a_faire(o):
    """Les trois gestes suivants, dans l'ordre, adaptés au pays de l'annonce."""
    etapes = [f"Demande au vendeur le numéro de série, {PAPIERS.get(o['pays'], PAPIERS_AUTRES)}, et les factures d'entretien."]
    if any(s == "!" for s, _ in priorite.risques(o)):
        etapes.append("Fais lever chaque information manquante de la liste des risques avant de te déplacer.")
    etapes.append("Va voir la voiture" + (f" et contrôle : {o['verifier'][0]}." if o.get("verifier") else "."))
    etapes.append("Ne verse rien, même un acompte, avant d'avoir vu la voiture et ces papiers.")
    return "".join(f"<li>{e(x)}</li>" for x in etapes)


def phrase_revente(o):
    estime = priorite.revente_estimee(o)
    base = f"Repère du marché français : {eur(o['marche'])}" + (" (estimation sans vente comparable, non vérifiée)" if estime else "") + f". Source : {o['source']}."
    if round(o["revente"]) != round(o["marche"]):
        base += f" Ramené à {eur(o['revente'])} pour cette voiture (volant, kilométrage ou boîte : voir les risques)."
    return base


# Pictos au trait des chiffres clés, même famille que la page de gestion (site/gestion_ui.js).
PICTOS = {
    "tel": '<path d="M5 3h4l2 5-3 2a11 11 0 0 0 6 6l2-3 5 2v4a2 2 0 0 1-2 2A17 17 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
    "loupe": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/>',
    "etoile": '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>',
    "baisse": '<path d="M3 5l7 7 4-4 7 7"/><path d="M21 10v5h-5"/>',
    "oeil": '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
}


def picto(nom):
    return ('<svg class="picto" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">{PICTOS[nom]}</svg>')


def carte(rang, o):
    p = o["priorite"]
    R = priorite.risques(o)
    meta = " · ".join(str(x) for x in [o["annee"], f"{nombre(o['km'])} km" if o.get("km") else None,
                                        "volant à droite" if o["volant"] == "droite" else None] if x)
    pays = "France" if o["pays"] == "FR" else "Import " + PAYS.get(o["pays"], o["pays"])
    fx = o.get("frais") or {}
    detail = " · ".join(f"{lib} {eur(v)}" for lib, v in (("transport", fx.get("transport")), ("taxes d'import", fx.get("taxes")), ("papiers", fx.get("immat"))) if v)
    parts = "".join(f'<li><span class="pts" style="--w:{round(100 * pts / mx) if mx else 0}">{pts}<small>/{mx}</small></span><span><b>{e(lib)}</b> : {e(pq)}</span></li>' for lib, pts, mx, pq in p["parts"])
    risq = "".join(f'<li class="{PIED_RISQUE[s][0]}"><span class="pic" aria-hidden="true">{"!" if s == "!" else "−"}</span>'
                   f'<span><span class="vh">{PIED_RISQUE[s][1]} : </span>{e(t)}</span></li>' for s, t in R) or "<li>Rien de signalé dans l'annonce. Ce n'est pas une voiture sans risque : seule la visite le dira.</li>"
    return f"""<article class="carte {e(o.get('palier', ''))}"{attr_prefs(o)}{attr_suivi(o)}>
 <div class="tete"><span class="rang">{rang}</span>
  <div class="qui"><h3>{lien(o)}</h3><p class="meta"><span class="tag">{e(pays)}</span>{e(meta)}</p></div>
  <div class="note anneau-note" style="--p:{p['total']}" role="img" aria-label="priorité {p['total']} sur 100"><b>{p['total']}</b><span>/100</span></div></div>
 <dl class="chiffres">
  <div class="fort"><dt>Bénéfice avant travaux</dt><dd class="{'pos' if o['marge'] >= 0 else 'neg'}">{signe(o['marge'])}</dd></div>
  <div class="fort"><dt>Après réserve de {eur(o['travaux'])}</dt><dd class="{'pos' if o['net'] >= 0 else 'neg'}">{signe(o['net'])}</dd></div>
  <div><dt>Achat</dt><dd>{eur(o['prix_eur'])}</dd></div>
  <div><dt>Rendue en France</dt><dd>{eur(o['cout'])}</dd></div>
  <div><dt>Revente estimée</dt><dd>{eur(o['revente'])}</dd></div>
 </dl>
 <p class="gestes"><a class="suivre" href="gestion.html#suivre={e(quote(o['id'], safe=''), quote=True)}">Suivre dans Gestion</a><span class="deja" hidden></span></p>
 <p class="phrase">{e(o['phrase'])}</p>
 <div class="suite"><h4>À faire maintenant</h4><ol>{a_faire(o)}</ol></div>
 <p class="maxi">{e(phrase_prix_max(o))}</p>
 <div class="deux">
  <section><h4>Risques</h4><ul class="risques">{risq}</ul></section>
  <section><h4>Pourquoi cette place</h4><ul class="parts">{parts}</ul></section>
 </div>
 <p class="src">{e('En plus du prix : ' + detail + '. ') if detail else ''}{e(phrase_revente(o))}</p>
</article>"""


def attr_suivi(o):
    """Attributs lus par le script de la page : recherche (titre, modèle, pays) et « déjà suivie » (lien de l'annonce)."""
    texte = " ".join(str(x) for x in (o.get("titre"), o.get("modele"), PAYS.get(o.get("pays"), o.get("pays")), o.get("annee")) if x)
    return f' data-texte="{e(texte, quote=True)}" data-url="{e(o.get("url") or "", quote=True)}"'


def ligne(o, extra=""):
    return (f'<li{attr_prefs(o)}{attr_suivi(o)}><span class="l1">{lien(o)}</span><span class="l2">{e(PAYS.get(o["pays"], o["pays"]))} · {montant(o["prix"], o["devise"])}{extra}</span>'
            f'<span class="l3 {"pos" if o["marge"] >= 0 else "neg"}">{signe(o["marge"])}</span></li>')


def bloc(titre, aide, items, vide, ouvert=False):
    if not items:
        return f'<section class="bloc"><h3>{e(titre)} <span>0</span></h3><p class="vide">{e(vide)}</p></section>'
    return (f'<details class="bloc"{" open" if ouvert else ""}><summary><h3>{e(titre)} <span>{len(items)}</span></h3></summary>'
            f'<p class="aide">{e(aide)}</p><ul class="lignes">{"".join(items)}</ul></details>')


def rendre(devant, reste, ecarts, conf, maj, gabarit, fiches=None):
    tous = devant + reste
    par_id = {o["id"]: o for o in tous}
    nouvelles = sorted((par_id[i] for i in ecarts["nouvelles"] if i in par_id), key=lambda o: -o["marge"])
    disparues = sorted((par_id[i] for i in ecarts["disparues"] if i in par_id), key=lambda o: -o["marge"])
    baisses = [(par_id[b["id"]], b) for b in ecarts["baisses"] if b["id"] in par_id]
    appeler = [o for o in devant if o.get("palier") == "appeler"]
    saines = [o for o in devant if o.get("palier") != "appeler"]
    pays = {}
    for o in tous:
        pays[o["pays"]] = pays.get(o["pays"], 0) + 1
    tuiles = [(len(appeler), "à appeler", "le bénéfice couvre la réserve de travaux"),
              (len(saines), "si elles sont saines", "bénéfice avant travaux seulement"),
              (len(nouvelles), "nouvelles", "depuis le relevé précédent"),
              (len(baisses), "baisses de prix", "depuis le relevé précédent"),
              (len(disparues), "pas revues", "à revérifier avant d'appeler")]
    h_tuiles = "".join(f'<div class="tuile"><span class="ico">{picto(i)}</span><b>{n}</b><span>{e(t)}</span><small>{e(d)}</small></div>'
                       for i, (n, t, d) in zip(("tel", "loupe", "etoile", "baisse", "oeil"), tuiles))
    h_appeler = "".join(carte(i + 1, o) for i, o in enumerate(appeler)) or '<p class="vide">Aucune annonce de ce relevé ne laisse un bénéfice qui couvre la réserve de travaux.</p>'
    h_saines = "".join(carte(len(appeler) + i + 1, o) for i, o in enumerate(saines)) or '<p class="vide">Aucune autre annonce ne laisse de bénéfice avant travaux.</p>'
    h_bouge = (bloc("Baisses de prix", "Le vendeur a baissé son prix : bon moment pour appeler.",
                    [ligne(o, f" (était {montant(b['avant'], o['devise'])})") for o, b in baisses], "Aucune baisse entre les deux relevés.", ouvert=True)
               + bloc("Nouvelles annonces", "Absentes du relevé précédent. À droite, le bénéfice avant travaux.",
                      [ligne(o) for o in nouvelles], "Aucune nouvelle annonce.")
               + bloc("Pas revues au dernier relevé", "Peut-être vendues ou retirées. Elles restent affichées tant qu'on ne l'a pas vérifié.",
                      [ligne(o) for o in disparues], "Toutes les annonces ont été revues."))
    bareme = (f"Priorité sur 100 : bénéfice après réserve de travaux ({priorite.POINTS_MARGE} points, tous acquis à "
              f"{round(priorite.MARGE_PLEINE * 100)} % du coût rendu), confiance dans le prix de revente ({priorite.POINTS_CONFIANCE}), "
              f"risque ({priorite.POINTS_RISQUE}, moins {priorite.PENALITE['-']} par point négatif et {priorite.PENALITE['!']} par information manquante), "
              f"fraîcheur ({priorite.POINTS_FRAICHEUR}). Les annonces dont le bénéfice couvre la réserve passent toujours devant ; "
              "une annonce sans bénéfice avant travaux n'est jamais mise en avant. Ce barème est une hypothèse de travail : il sera recalé sur nos achats réels.")
    glossaire = "".join(f"<div><dt>{e(m)}</dt><dd>{e(d)}</dd></div>" for m, d in GLOSSAIRE)
    with open(os.path.join(ICI, "theme.css"), encoding="utf-8") as f:
        theme = f.read()
    prefs = preferences.de_conf(conf)
    with open(os.path.join(ICI, "preferences.js"), encoding="utf-8") as f:
        script = f.read()
    # Données injectées dans un <script> : « </ » échappé pour qu'aucun texte ne ferme la balise.
    donnees = json.dumps({"enregistre": prefs, "possibles": preferences.PAYS_POSSIBLES}).replace("</", "<\\/")
    with open(os.path.join(ICI, "relief.js"), encoding="utf-8") as f:
        relief = f.read()
    with open(os.path.join(ICI, "menu.js"), encoding="utf-8") as f:
        relief += "\n" + f.read()  # menu repliable sur téléphone, commun aux pages
    with open(os.path.join(ICI, "mouvement.js"), encoding="utf-8") as f:
        relief += "\n" + f.read()  # micro-animations (#185), communes avec Gestion
    valeurs = {"RELIEF": relief, "THEME": theme, "BARRE": barre_filtres(prefs, [k for k, _ in sorted(pays.items(), key=lambda kv: (-kv[1], kv[0]))]),
               "PREFSJS": script + "\nvar P = " + donnees + ";\nPrefs.installer(document, P.enregistre, P.possibles);", "TUILES": h_tuiles, "APPELER": h_appeler, "SAINES": h_saines, "BOUGE": h_bouge, "BAREME": e(bareme), "GLOSSAIRE": glossaire,
               "MAJ": e(maj or "date non renseignée"), "PLAFOND": nombre(preferences.de_conf(conf)["budget_max_eur"]),
               "TAUX": f"{conf['taux_change']['GBP']:g}".replace(".", ","), "N": str(len(tous)),
               "PAYS": e(" · ".join(f"{PAYS.get(k, k)} {v}" for k, v in sorted(pays.items(), key=lambda kv: (-kv[1], kv[0]))))}
    # Une seule passe sur le gabarit : un texte d'annonce qui contient « __TAUX__ » reste tel quel.
    return re.sub(r"__([A-Z]+)__", lambda m: valeurs.get(m.group(1), m.group(0)), gabarit)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", help="chemin de config.json")
    p.add_argument("--hors-ligne", action="store_true", help="ne pas demander le taux GBP du jour à la BCE")
    args = p.parse_args(argv)
    conf = charger_config(args.config)
    if not args.hors_ligne:
        conf = maj_taux_bce(conf)
    annonces = build.charger_annonces()
    fiches = charger_fiches(conf)
    devant, reste, ecarts = preparer(annonces, fiches, conf, releve_precedent(), releve_courant())
    with open(os.path.join(ICI, "tableau_page.html"), encoding="utf-8") as f:
        gabarit = f.read()
    page = rendre(devant, reste, ecarts, conf, build.date_releve(annonces), gabarit, fiches)
    with open(os.path.join(ICI, "tableau.html"), "w", encoding="utf-8") as f:
        f.write(page)
    for o in devant:
        print(f"{o['priorite']['total']:>3}/100 {o['marge']:>6} {o['net']:>6} {o['titre'][:44]}")
    print(f"{len(devant)} à traiter d'abord sur {len(devant) + len(reste)} annonces")
    return devant, reste, ecarts


if __name__ == "__main__":
    main()
