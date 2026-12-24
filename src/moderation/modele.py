"""Modèle statistique : TF-IDF + régression logistique."""

import re
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

from moderation.config import GRAINE
from moderation.normalisation import masquer, normaliser


def preparer(texte: str) -> str:
    return masquer(normaliser(texte))


def _mots() -> TfidfVectorizer:
    return TfidfVectorizer(
        analyzer="word", ngram_range=(1, 2), token_pattern=r"(?u)\b\w+\b", sublinear_tf=True
    )


def _caracteres() -> TfidfVectorizer:
    return TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True)


def regression(c: float) -> LogisticRegression:
    # scikit-learn 1.10 remplace C par alpha = 1 / C.
    return LogisticRegression(alpha=1 / c, max_iter=3000, random_state=GRAINE)


def construire(variante: str = "caracteres", c: float = 10.0) -> Pipeline:
    """Pipeline qui attend des textes déjà passés par `preparer`."""
    tfidf = {
        "mots": _mots,
        "caracteres": _caracteres,
        "mots_et_caracteres": lambda: FeatureUnion([("mots", _mots()), ("caracteres", _caracteres())]),
    }[variante]()
    return Pipeline([("tfidf", tfidf), ("classifieur", regression(c))])


def indices(modele: Pipeline, texte: str, classe: str, n: int = 3) -> list[str]:
    """Mots qui ont le plus poussé vers la classe : somme des poids de leurs n-grammes."""
    vecteurs, clf = modele.named_steps["tfidf"], modele.named_steps["classifieur"]
    poids = clf.coef_[list(clf.classes_).index(classe)]
    mots = list(dict.fromkeys(re.findall(r"\w{2,}", texte)))
    if not mots:
        return []
    contributions = vecteurs.transform([texte]).multiply(poids).tocsr()
    presence = vecteurs.transform(mots).astype(bool).astype(float)
    totaux = (presence @ contributions.T).toarray().ravel()
    lisible = {"zzlien": "lien", "zztel": "téléphone", "zznb": "nombre"}
    ordre = totaux.argsort()[::-1][:n]
    return [lisible.get(mots[i], mots[i]) for i in ordre if totaux[i] > 0]


def charger(chemin: Path) -> Pipeline:
    if not chemin.exists():
        raise FileNotFoundError(f"Modèle absent : {chemin}. Lancez « make entrainer ».")
    return joblib.load(chemin)
