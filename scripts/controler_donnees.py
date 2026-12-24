"""Contrôle des données. Code de sortie 1 au moindre problème (bloquant en CI)."""

import re
import sys

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from moderation.config import CLASSES, ECRITURES, RAPPORTS
from moderation.donnees import charger_jeu
from moderation.normalisation import MOTIF_LIEN, normaliser

SEUIL_QUASI_DOUBLON = 0.70  # cosinus TF-IDF sur 3 à 5-grammes de caractères
MINIMUM = {"test": (240, 20), "train": (500, 20)}
# Volontairement plus large que le motif du service : tout ce qui ressemble à un numéro.
SUITE_DE_CHIFFRES = re.compile(r"\+?\d(?:[ .()/-]{0,2}\d){7,}")


def problemes_fictif(jeu: pd.DataFrame, nom: str) -> list[str]:
    erreurs = []
    for ligne in jeu.itertuples():
        texte = normaliser(ligne.texte)
        for numero in SUITE_DE_CHIFFRES.findall(texte):
            if not re.sub(r"\D", "", numero).startswith("00"):
                erreurs.append(f"{nom} {ligne.id} : numéro qui ne commence pas par 00")
        for lien in MOTIF_LIEN.findall(texte):
            domaine = re.sub(r"^https?://", "", lien).split("/")[0].rstrip(".,;:!?)»")
            if not domaine.endswith(".example"):
                erreurs.append(f"{nom} {ligne.id} : domaine hors .example")
        if re.search(r"\S+@\S+\.\S+", texte):
            erreurs.append(f"{nom} {ligne.id} : adresse électronique")
    return erreurs


def paires_proches(gauche: pd.DataFrame, droite: pd.DataFrame, meme_jeu: bool) -> list[tuple]:
    """Paires au-dessus du seuil, ou à défaut la paire la plus proche."""
    a, b = gauche["texte"].map(normaliser), droite["texte"].map(normaliser)
    vecteurs = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)).fit(pd.concat([a, b]))
    similarites = (vecteurs.transform(a) @ vecteurs.transform(b).T).toarray()
    if meme_jeu:
        similarites = np.triu(similarites, k=1)  # chaque paire une fois, sans la diagonale
    lignes, colonnes = np.nonzero(similarites >= min(SEUIL_QUASI_DOUBLON, similarites.max()))
    paires = [
        (float(similarites[i, j]), gauche["id"].iloc[i], droite["id"].iloc[j])
        for i, j in zip(lignes, colonnes, strict=True)
    ]
    return sorted(paires, reverse=True)


def controler(train: pd.DataFrame, test: pd.DataFrame) -> tuple[list[str], dict]:
    erreurs, maxima = [], {}
    for nom, jeu in (("train", train), ("test", test)):
        total, par_case = MINIMUM[nom]
        if len(jeu) < total:
            erreurs.append(f"{nom} : {len(jeu)} textes, minimum {total}")
        if not jeu["id"].is_unique:
            erreurs.append(f"{nom} : identifiants en double")
        if (jeu["texte"].str.strip() == "").any():
            erreurs.append(f"{nom} : texte vide")
        if inconnues := set(jeu["etiquette"]) - set(CLASSES):
            erreurs.append(f"{nom} : étiquettes inconnues {inconnues}")
        for classe in CLASSES:
            for ecriture in ECRITURES:
                n = int(((jeu["etiquette"] == classe) & (jeu["ecriture"] == ecriture)).sum())
                if n < par_case:
                    erreurs.append(f"{nom} : case {classe} x {ecriture} = {n}, minimum {par_case}")
        erreurs += problemes_fictif(jeu, nom)
    comparaisons = {
        "train/test": paires_proches(train, test, False),
        "train/train": paires_proches(train, train, True),
        "test/test": paires_proches(test, test, True),
    }
    for nom, paires in comparaisons.items():
        maxima[nom] = round(paires[0][0], 3)
        erreurs += [
            f"{nom} : {x} et {y} trop proches ({s:.2f})" for s, x, y in paires if s >= SEUIL_QUASI_DOUBLON
        ]
    return erreurs, maxima


def tableau(jeu: pd.DataFrame) -> str:
    t = pd.crosstab(jeu["etiquette"], jeu["ecriture"], margins=True, margins_name="Total")
    colonnes = [c for c in [*ECRITURES, "anglais", "mixte", "Total"] if c in t.columns]
    lignes = ["| Classe | " + " | ".join(colonnes) + " |", "|---|" + "---:|" * len(colonnes)]
    lignes += [
        f"| {classe} | " + " | ".join(str(t.loc[classe, c]) for c in colonnes) + " |"
        for classe in [*CLASSES, "Total"]
    ]
    return "\n".join(lignes)


def main() -> int:
    train, test = charger_jeu("train"), charger_jeu("test")
    erreurs, maxima = controler(train, test)
    texte = ["# Répartition des données", "", "Fichier généré par `scripts/controler_donnees.py`.", ""]
    for nom, jeu in (("test", test), ("train", train)):
        difficiles = int((jeu["difficile"] == "oui").sum())
        texte += [f"## {nom}.csv", "", tableau(jeu), "", f"Cas difficiles : {difficiles}.", ""]
    texte += ["## Similarité maximale", "", "Cosinus TF-IDF, 3 à 5-grammes de caractères ; "]
    texte[-1] += f"échec à partir de {SEUIL_QUASI_DOUBLON:.2f}."
    texte += ["", "| Comparaison | Maximum |", "|---|---:|"]
    texte += [f"| {nom} | {valeur:.3f} |" for nom, valeur in maxima.items()]
    RAPPORTS.mkdir(exist_ok=True)
    (RAPPORTS / "repartition.md").write_text("\n".join(texte) + "\n", encoding="utf-8")
    print(f"train : {len(train)} textes, test : {len(test)} textes, similarités max : {maxima}")
    for e in erreurs:
        print("ÉCHEC", e)
    print("Contrôle des données : " + ("ÉCHEC" if erreurs else "OK"))
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
