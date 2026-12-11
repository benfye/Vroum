#!/usr/bin/env python3
"""Dernier contrôle avant de mettre la page en ligne : le dossier à publier est PUBLIC.

Usage :
    python3 site/verifier_public.py _site            refuse toute photo intégrée
    python3 site/verifier_public.py _site --photos   accepte les vignettes (variable PAGES_PHOTOS=1)

Sort avec le code 1 et la liste des défauts si quelque chose ne doit pas partir en ligne.
"""
import argparse
import os
import re
import sys

# Seuls fichiers qui ont le droit d'être publiés (liste blanche).
AUTORISES = {"index.html", "tableau.html", "gestion.html", "dossiers.html", "encheres.html", "robots.txt", ".nojekyll"}
AUTRES_PAGES = ("tableau.html", "gestion.html", "dossiers.html", "encheres.html")  # contrôlées si présentes
TAILLE_MIN = 5000  # octets : une page plus petite n'a pas ses annonces
COURRIEL = re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]{1,64}\s*(?:@|\[at\]|\(at\))\s*[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
# Numéros français (06 12 34 56 78, 06-12-34-56-78, 0612 345 678, +33 (0)6 12 34 56 78)
# et anglais (+44 7911 123456, 07911 123456, 07911123456).
_SEP = r"[ .-]?"
TELEPHONE = re.compile(
    r"(?<![\d.,])(?:"
    r"(?:\+33|0033)" + _SEP + r"(?:\(0\))?" + _SEP + r"[1-9](?:" + _SEP + r"\d{2}){4}"
    r"|0[1-9](?:[ .-]\d{2}){4}"
    r"|0[67]\d{2}[ .-]\d{3}[ .-]\d{3}"
    r"|0[67]\d{8}"
    r"|(?:\+44|0044)" + _SEP + r"(?:\(0\))?" + _SEP + r"7\d{3}" + _SEP + r"\d{6}"
    r"|07\d{3}[ .-]?\d{6}"
    r")(?!\d)"
)
PHOTO_DISTANTE = re.compile(r'"photo"\s*:\s*"https?:')
OFFRE = re.compile(r'"marge"\s*:')


def defauts(dossier, photos=False):
    """Liste des raisons de ne pas publier `dossier` (vide = tout va bien)."""
    d = []
    if not os.path.isdir(dossier):
        return [f"dossier absent : {dossier}"]
    for racine, _, fichiers in os.walk(dossier):
        for nom in fichiers:
            rel = os.path.relpath(os.path.join(racine, nom), dossier)
            if rel not in AUTORISES:
                d.append(f"fichier non prévu dans le dossier public : {rel}")
    page = os.path.join(dossier, "index.html")
    if not os.path.exists(page):
        return d + ["index.html absent"]
    with open(page, encoding="utf-8") as f:
        html = f.read()
    if len(html.encode("utf-8")) < TAILLE_MIN:
        d.append(f"page trop petite ({len(html.encode('utf-8'))} octets) : construction ratée ?")
    if "__DATA__" in html or "__MAJ__" in html:
        d.append("gabarit non rempli (__DATA__ ou __MAJ__ encore présent)")
    n = len(OFFRE.findall(html))
    if n == 0:
        d.append("aucune offre dans la page")
    if not re.search(r'<meta name="robots" content="noindex', html):
        d.append("balise noindex absente")
    if not photos and "data:image/" in html:
        d.append("photos intégrées alors qu'elles ne doivent pas être publiées")
    if not photos and PHOTO_DISTANTE.search(html):
        d.append("photos des annonces appelées par adresse alors qu'elles ne doivent pas être publiées")
    # Les photos intégrées (base64) ne sont pas du texte : on les retire avant de chercher des coordonnées.
    texte = re.sub(r"data:image/[a-z]+;base64,[A-Za-z0-9+/=]+", "", html)
    for m in sorted(set(COURRIEL.findall(texte))):
        d.append(f"adresse e-mail dans la page : {m}")
    for m in sorted(set(TELEPHONE.findall(texte))):
        d.append(f"numéro de téléphone dans la page : {m}")
    # Pages du tableau de bord : mêmes interdits (coordonnées, photos, gabarit non rempli), et jamais de données de gestion.
    for nom in AUTRES_PAGES:
        chemin = os.path.join(dossier, nom)
        if not os.path.exists(chemin):
            continue
        with open(chemin, encoding="utf-8") as f:
            autre = f.read()
        if not re.search(r'<meta name="robots" content="noindex', autre):
            d.append(f"{nom} : balise noindex absente")
        if re.search(r"__[A-Z]+__", autre.split("<script>")[0]):
            d.append(f"{nom} : gabarit non rempli")
        if not photos and "data:image/" in autre:
            d.append(f"{nom} : photo intégrée")
        if re.search(r'"(depenses|journal)"\s*:', autre):
            d.append(f"{nom} : données de gestion (dépenses ou journal) dans la page publique")
        for m in sorted(set(COURRIEL.findall(autre)) | set(TELEPHONE.findall(autre))):
            d.append(f"{nom} : coordonnées dans la page : {m}")
    robots = os.path.join(dossier, "robots.txt")
    ferme = False
    if os.path.exists(robots):
        with open(robots, encoding="utf-8") as f:
            ferme = "Disallow: /\n" in f.read() + "\n"
    if not ferme:
        d.append("robots.txt absent ou ouvert")
    return d


def nb_offres(dossier):
    with open(os.path.join(dossier, "index.html"), encoding="utf-8") as f:
        return len(OFFRE.findall(f.read()))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dossier")
    p.add_argument("--photos", action="store_true", help="accepter les vignettes intégrées")
    a = p.parse_args(argv)
    d = defauts(a.dossier, photos=a.photos)
    if d:
        print("Publication refusée :", file=sys.stderr)
        for x in d:
            print(" - " + x, file=sys.stderr)
        return 1
    print(f"Dossier public conforme : {nb_offres(a.dossier)} offres, {'avec' if a.photos else 'sans'} photos.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
