"""Compare les modèles par validation croisée sur train.csv. Le jeu de test n'est jamais lu."""

import json
from functools import partial

import numpy as np
from joblib import Parallel, delayed
from sklearn.metrics import f1_score

from moderation.config import ECRITURES, RAPPORTS
from moderation.donnees import charger_jeu, plis
from moderation.modele import construire, preparer, regression

EMBEDDINGS = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
VALEURS_C = [1.0, 10.0]


def evaluer(nom, fabrique, x, train, decoupage) -> dict:
    y = train["etiquette"].to_numpy()
    predits = np.empty(len(y), dtype=object)
    par_pli = []
    for apprentissage, validation in decoupage:
        modele = fabrique().fit(x[apprentissage], y[apprentissage])
        predits[validation] = modele.predict(x[validation])
        par_pli.append(f1_score(y[validation], predits[validation], average="macro"))
    ligne = {
        "modele": nom,
        "f1_macro": round(f1_score(y, predits, average="macro"), 4),
        "ecart_type_plis": round(float(np.std(par_pli)), 4),
    }
    for e in ECRITURES:
        masque = (train["ecriture"] == e).to_numpy()
        ligne[f"f1_{e}"] = round(f1_score(y[masque], predits[masque], average="macro"), 4)
    return ligne


def main() -> None:
    train = charger_jeu("train")
    decoupage = plis(train)
    textes = train["texte"].map(preparer).to_numpy()
    essais = [(v, c) for v in ("mots", "caracteres", "mots_et_caracteres") for c in VALEURS_C]
    resultats = Parallel(n_jobs=4)(
        delayed(evaluer)(f"TF-IDF {v}, C={c:g}", partial(construire, v, c), textes, train, decoupage)
        for v, c in essais
    )
    try:
        from fastembed import TextEmbedding

        vecteurs = np.array(list(TextEmbedding(EMBEDDINGS, threads=4).embed(train["texte"].tolist())))
        vecteurs /= np.linalg.norm(vecteurs, axis=1, keepdims=True)
        for c in VALEURS_C:
            resultats.append(
                evaluer(f"Embeddings MiniLM, C={c:g}", partial(regression, c), vecteurs, train, decoupage)
            )
    except Exception as erreur:  # paquet absent ou téléchargement impossible
        print(f"Embeddings non évalués : {type(erreur).__name__}. Rapport de sélection inchangé.")
        return
    resultats.sort(key=lambda r: -r["f1_macro"])
    RAPPORTS.mkdir(exist_ok=True)
    (RAPPORTS / "selection_modele.json").write_text(
        json.dumps(resultats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lignes = [
        "# Choix du modèle",
        "",
        f"Validation croisée à 5 plis, stratifiée et groupée par thème, sur train.csv ({len(train)} textes).",
        "",
        "| Modèle | F1 macro | Écart-type des plis | Français | Arabe | Arabizi |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    lignes += [
        f"| {r['modele']} | {r['f1_macro']:.3f} | {r['ecart_type_plis']:.3f} | {r['f1_francais']:.3f} "
        f"| {r['f1_arabe']:.3f} | {r['f1_arabizi']:.3f} |"
        for r in resultats
    ]
    (RAPPORTS / "selection_modele.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print("\n".join(lignes))


if __name__ == "__main__":
    main()
