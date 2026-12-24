"""Chargement des jeux et plis de validation croisée."""

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from moderation.config import DONNEES, GRAINE


def charger_jeu(nom: str) -> pd.DataFrame:
    return pd.read_csv(DONNEES / f"{nom}.csv", keep_default_na=False)


def plis(train: pd.DataFrame, n: int = 5) -> list:
    """Plis stratifiés par classe et écriture, groupés par thème.

    Dans train.csv, un même thème existe souvent en français, en arabe et en arabizi. Grouper évite
    qu'une quasi-traduction d'un texte de validation se trouve dans les textes d'apprentissage.
    """
    strates = train["etiquette"] + "_" + train["ecriture"]
    decoupage = StratifiedGroupKFold(n_splits=n, shuffle=True, random_state=GRAINE)
    return list(decoupage.split(train, strates, groups=train["groupe"]))
