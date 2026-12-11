#!/usr/bin/env python3
"""Page « Dossiers » du site (issue #143) : vitrine de l'onglet de vérification des papiers.

Sur GitHub Pages, l'envoi est coupé : aucune pièce ne part tant que le site n'est pas protégé.
La vraie vérification se fait sur le PC (onglet /dossier du serveur local, vroum_lib/dossier.py).
Usage : python3 site/dossiers.py   (écrit site/dossiers.html)
"""
import os

ICI = os.path.dirname(os.path.abspath(__file__))


def rendre(gabarit, theme):
    return gabarit.replace("__THEME__", theme, 1)


def main():
    with open(os.path.join(ICI, "dossiers_page.html"), encoding="utf-8") as f:
        gabarit = f.read()
    with open(os.path.join(ICI, "theme.css"), encoding="utf-8") as f:
        theme = f.read()
    with open(os.path.join(ICI, "dossiers.html"), "w", encoding="utf-8") as f:
        f.write(rendre(gabarit, theme))
    print("site/dossiers.html écrit.")


if __name__ == "__main__":
    main()
