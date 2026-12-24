"""Choisit le seuil sur validation croisée, puis entraîne le modèle final sur tout train.csv."""

import json

import joblib
import matplotlib
import numpy as np

from moderation.config import CHEMIN_DECISION, CHEMIN_MODELE, RAPPORTS
from moderation.donnees import charger_jeu, plis
from moderation.modele import construire, preparer
from moderation.normalisation import normaliser
from moderation.regles import REGLES, appliquer_regles

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# Coûts relatifs, fixés avant toute mesure sur le test. Les deux risques du sujet pèsent autant.
COUT_ARNAQUE_PUBLIEE = 5.0  # arnaque classée acceptable sans relecture
COUT_LEGITIME_BLOQUE = 5.0  # message acceptable bloqué sans relecture
COUT_AUTRE_ERREUR = 1.0
COUT_REVUE = 0.5  # un texte lu par un humain
SEUILS = np.round(np.arange(0.25, 0.96, 0.05), 2)


def ligne_seuil(seuil, y, predits, confiances, automatiques) -> dict:
    """Effet d'un seuil. `automatiques` marque les textes tranchés par une règle."""
    auto = automatiques | (confiances >= seuil)
    faux = auto & (predits != y)
    arnaque_publiee = faux & (y == "arnaque_fraude") & (predits == "acceptable")
    legitime_bloque = faux & (y == "acceptable")
    autres = faux.sum() - arnaque_publiee.sum() - legitime_bloque.sum()
    cout = (
        COUT_ARNAQUE_PUBLIEE * arnaque_publiee.sum()
        + COUT_LEGITIME_BLOQUE * legitime_bloque.sum()
        + COUT_AUTRE_ERREUR * autres
        + COUT_REVUE * (~auto).sum()
    )
    return {
        "seuil": float(seuil),
        "couverture_auto": round(float(auto.mean()), 4),
        "erreur_auto": round(float(faux.sum() / max(auto.sum(), 1)), 4),
        "arnaques_publiees": int(arnaque_publiee.sum()),
        "legitimes_bloques": int(legitime_bloque.sum()),
        "cout_par_texte": round(float(cout / len(y)), 4),
    }


def main() -> None:
    train = charger_jeu("train")
    x, y = train["texte"].map(preparer).to_numpy(), train["etiquette"].to_numpy()
    regles = [appliquer_regles(normaliser(t)) for t in train["texte"]]

    # Prédictions hors pli : chaque texte est prédit par un modèle qui ne l'a pas vu.
    predits, confiances = np.empty(len(y), dtype=object), np.zeros(len(y))
    for apprentissage, validation in plis(train):
        modele = construire().fit(x[apprentissage], y[apprentissage])
        p = modele.predict_proba(x[validation])
        predits[validation], confiances[validation] = modele.classes_[p.argmax(1)], p.max(1)
    par_regle = np.array([r is not None for r in regles])
    predits[par_regle] = [r.etiquette for r in regles if r]

    courbe = [ligne_seuil(s, y, predits, confiances, par_regle) for s in SEUILS]
    choisi = min(courbe, key=lambda ligne: (ligne["cout_par_texte"], ligne["seuil"]))

    # Score d'une règle : précision lissée sur train (Laplace), jamais 1,00 sur un petit effectif.
    scores = {}
    for r in REGLES:
        declenchee = np.array([d is not None and d.nom == r.nom for d in regles])
        justes = int((y[declenchee] == r.etiquette).sum())
        scores[r.nom] = round((justes + 1) / (int(declenchee.sum()) + 2), 4)

    CHEMIN_DECISION.parent.mkdir(exist_ok=True)
    CHEMIN_DECISION.write_text(
        json.dumps({"seuil": choisi["seuil"], "scores_regles": scores}, indent=2) + "\n", encoding="utf-8"
    )
    CHEMIN_MODELE.parent.mkdir(exist_ok=True)
    joblib.dump(construire().fit(x, y), CHEMIN_MODELE, compress=3)

    RAPPORTS.mkdir(exist_ok=True)
    (RAPPORTS / "seuil.json").write_text(
        json.dumps({"choisi": choisi, "courbe": courbe}, indent=2) + "\n", encoding="utf-8"
    )
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.plot([c["couverture_auto"] for c in courbe], [c["erreur_auto"] for c in courbe], "o-", color="#2a78d6")
    for c in courbe[::2]:
        ax.annotate(
            f"{c['seuil']:.2f}",
            (c["couverture_auto"], c["erreur_auto"]),
            xytext=(4, -12),
            textcoords="offset points",
            fontsize=8,
            color="#555",
        )
    ax.plot(
        choisi["couverture_auto"],
        choisi["erreur_auto"],
        "o",
        ms=12,
        mfc="none",
        mec="#c0392b",
        mew=2,
        label=f"seuil retenu : {choisi['seuil']:.2f}",
    )
    ax.set(
        xlabel="Part des textes décidés automatiquement",
        ylabel="Erreur parmi ces décisions",
        title="Couverture et erreur selon le seuil (validation croisée)",
    )
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(RAPPORTS / "courbe_seuil.png", dpi=130, metadata={"Software": None})
    for c in courbe:
        print(c)
    print("Seuil retenu :", choisi["seuil"], "| scores des règles :", scores)


if __name__ == "__main__":
    main()
