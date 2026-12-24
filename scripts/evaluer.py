"""Évalue règles, modèle et cascade sur data/test.csv, et écrit les rapports."""

import json

import matplotlib
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support

from moderation.cascade import Cascade
from moderation.config import CLASSES, DONNEES, ECRITURES, GRAINE, RAPPORTS
from moderation.donnees import charger_jeu
from moderation.modele import preparer
from moderation.normalisation import normaliser
from moderation.regles import REGLES, appliquer_regles

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

TIRAGES = 1000
GROUPES = [*ECRITURES, "anglais", "mixte"]


def f1(y, p) -> float:
    """F1 macro sur les quatre classes. Écrit à la main car le bootstrap l'appelle des milliers de fois."""
    valeurs = []
    for c in CLASSES:
        justes, total = ((y == c) & (p == c)).sum(), (y == c).sum() + (p == c).sum()
        valeurs.append(2 * justes / total if total else 0.0)
    return float(np.mean(valeurs))


def taux_faux_positifs(y, p) -> float:
    acceptables = y == "acceptable"
    return float((p[acceptables] != "acceptable").mean()) if acceptables.any() else float("nan")


def intervalle(mesure, y, p) -> list[float]:
    """Intervalle bootstrap à 95 %, tirage avec remise à l'intérieur de chaque classe."""
    hasard = np.random.default_rng(GRAINE)
    positions = [np.flatnonzero(y == c) for c in CLASSES if (y == c).any()]
    valeurs = []
    for _ in range(TIRAGES):
        i = np.concatenate([hasard.choice(pos, len(pos)) for pos in positions])
        valeurs.append(mesure(y[i], p[i]))
    return [round(float(v), 4) for v in np.percentile(valeurs, [2.5, 97.5])]


def resumer(y, p) -> dict:
    n = int((y == "acceptable").sum())
    return {
        "effectif": len(y),
        "f1_macro": round(f1(y, p), 4),
        "f1_macro_ic95": intervalle(f1, y, p),
        "exactitude": round(float((y == p).mean()), 4),
        "faux_positifs": int(((y == "acceptable") & (p != "acceptable")).sum()),
        "acceptables": n,
        "taux_faux_positifs": round(taux_faux_positifs(y, p), 4),
        "taux_faux_positifs_ic95": intervalle(taux_faux_positifs, y, p),
    }


def par_classe(y, p) -> dict:
    valeurs = precision_recall_fscore_support(y, p, labels=CLASSES, average=None, zero_division=0)
    return {
        c: {
            "precision": round(float(valeurs[0][i]), 4),
            "rappel": round(float(valeurs[1][i]), 4),
            "f1": round(float(valeurs[2][i]), 4),
            "effectif": int(valeurs[3][i]),
        }
        for i, c in enumerate(CLASSES)
    }


def mesurer_regles(jeu: pd.DataFrame) -> list[dict]:
    normalises = jeu["texte"].map(normaliser)
    arnaques = jeu["etiquette"] == "arnaque_fraude"
    premieres = normalises.map(lambda t: getattr(appliquer_regles(t), "nom", ""))
    lignes = []
    for nom in [*(r.nom for r in REGLES), "ensemble"]:
        touches = premieres != "" if nom == "ensemble" else premieres == nom
        n, justes = int(touches.sum()), int((touches & arnaques).sum())
        lignes.append(
            {
                "regle": nom,
                "declenchements": n,
                "couverture": round(n / len(jeu), 4),
                "precision": round(justes / n, 4) if n else None,
                "rappel_arnaque": round(justes / int(arnaques.sum()), 4),
            }
        )
    return lignes


def tracer_confusions(y, p, ecritures) -> None:
    noms = ["acceptable", "haineux", "arnaque", "spam"]
    fig, axes = plt.subplots(2, 2, figsize=(9, 8.4))
    panneaux = [("Global", np.ones(len(y), bool))] + [(e, ecritures == e) for e in ECRITURES]
    for ax, (titre, masque) in zip(axes.flat, panneaux, strict=True):
        m = confusion_matrix(y[masque], p[masque], labels=CLASSES)
        ax.imshow(m, cmap="Blues", vmin=0, vmax=m.sum(axis=1).max())
        for i in range(4):
            for j in range(4):
                couleur = "white" if m[i, j] > m.sum(axis=1).max() * 0.55 else "#222"
                ax.text(j, i, m[i, j], ha="center", va="center", color=couleur)
        ax.set_xticks(range(4), noms, rotation=25, ha="right")
        ax.set_yticks(range(4), noms)
        ax.set(title=f"{titre} (n = {masque.sum()})", xlabel="Prédit", ylabel="Attendu")
    fig.tight_layout()
    fig.savefig(RAPPORTS / "confusion.png", dpi=130, metadata={"Software": None})


def pct(x) -> str:
    return "n. d." if x is None or x != x else f"{100 * x:.1f} %".replace(".", ",")


def dec(x) -> str:
    return f"{x:.3f}".replace(".", ",")


def rediger(r: dict) -> str:
    s = ["# Résultats sur le jeu de test", "", "Fichier généré par `scripts/evaluer.py`.", ""]
    s += ["## Comparaison des étapes, toutes les prédictions", ""]
    s += ["| Système | F1 macro | IC 95 % | Faux positifs sur acceptable |", "|---|---:|---:|---:|"]
    for nom, v in r["comparaison"].items():
        bas, haut = v["f1_macro_ic95"]
        s.append(
            f"| {nom} | {dec(v['f1_macro'])} | {dec(bas)} à {dec(haut)} "
            f"| {v['faux_positifs']}/{v['acceptables']} ({pct(v['taux_faux_positifs'])}) |"
        )
    s += ["", "« Règles seules » : acceptable quand aucune règle ne se déclenche.", ""]
    s += ["## Cascade par écriture, toutes les prédictions", ""]
    entete = "| Écriture | n | F1 macro | IC 95 % | Faux positifs | IC 95 % des faux positifs |"
    s += [entete, "|---|---:|---:|---:|---:|---:|"]
    for nom, v in r["par_ecriture"].items():
        a, b = v["f1_macro_ic95"], v["taux_faux_positifs_ic95"]
        s.append(
            f"| {nom} | {v['effectif']} | {dec(v['f1_macro'])} | {dec(a[0])} à {dec(a[1])} "
            f"| {v['faux_positifs']}/{v['acceptables']} ({pct(v['taux_faux_positifs'])}) "
            f"| {pct(b[0])} à {pct(b[1])} |"
        )
    s += ["", "Anglais et mixte : 12 textes chacun, valeurs seulement indicatives.", ""]
    s += [
        "## Cascade par classe",
        "",
        "| Classe | Précision | Rappel | F1 | n |",
        "|---|---:|---:|---:|---:|",
    ]
    s += [
        f"| {c} | {dec(v['precision'])} | {dec(v['rappel'])} | {dec(v['f1'])} | {v['effectif']} |"
        for c, v in r["par_classe"].items()
    ]
    s += ["", "![Matrices de confusion](confusion.png)", "", "## Décisions automatiques seulement", ""]
    s += [
        "| Écriture | Décidés sans humain | Renvoi en revue | F1 macro auto | Erreur auto "
        "| Acceptables bloqués sans relecture | Arnaques publiées sans relecture |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for nom, v in r["automatique"].items():
        s.append(
            f"| {nom} | {v['decides']}/{v['effectif']} | {pct(v['taux_revue'])} | {dec(v['f1_macro'])} "
            f"| {pct(v['erreur'])} | {v['acceptables_bloques']}/{v['acceptables']} "
            f"| {v['arnaques_publiees']}/{v['arnaques']} |"
        )
    s += ["", "## Cas difficiles", "", "| Cas | n | Exactitude |", "|---|---:|---:|"]
    s += [f"| {nom} | {v['effectif']} | {pct(v['exactitude'])} |" for nom, v in r["difficulte"].items()]
    s += ["", "## Règles", ""]
    s += ["| Jeu | Règle | Déclenchements | Couverture | Précision | Rappel sur arnaque |"]
    s += ["|---|---|---:|---:|---:|---:|"]
    for jeu in ("test", "train"):
        s += [
            f"| {jeu} | {v['regle']} | {v['declenchements']} | {pct(v['couverture'])} "
            f"| {pct(v['precision'])} | {pct(v['rappel_arnaque'])} |"
            for v in r["regles"][jeu]
        ]
    s += ["", "Les règles ont été écrites avec train : seule la ligne test mesure leur généralisation.", ""]
    s += [f"Écriture détectée correctement : {pct(r['detection_ecriture'])} des textes.", ""]
    return "\n".join(s)


def evaluer() -> tuple[dict, pd.DataFrame]:
    test, train = charger_jeu("test"), charger_jeu("train")
    cascade = Cascade.depuis_fichiers()
    y, ecritures = test["etiquette"].to_numpy(), test["ecriture"].to_numpy()
    decisions = pd.DataFrame([cascade.moderer(t).en_dict() for t in test["texte"]])
    p = decisions["etiquette"].to_numpy()
    p_modele = cascade.modele.predict(test["texte"].map(preparer))
    p_regles = np.array(
        ["arnaque_fraude" if appliquer_regles(normaliser(t)) else "acceptable" for t in test["texte"]]
    )
    auto = ~decisions["a_revoir"].to_numpy()

    def vue_auto(masque) -> dict:
        m = masque & auto
        bloques = m & (y == "acceptable") & (p != "acceptable")
        publiees = m & (y == "arnaque_fraude") & (p == "acceptable")
        return {
            "effectif": int(masque.sum()),
            "decides": int(m.sum()),
            "taux_revue": round(1 - float(m.sum() / masque.sum()), 4),
            "f1_macro": round(f1(y[m], p[m]), 4),
            "erreur": round(float((y[m] != p[m]).mean()), 4),
            "acceptables_bloques": int(bloques.sum()),
            "acceptables": int((masque & (y == "acceptable")).sum()),
            "arnaques_publiees": int(publiees.sum()),
            "arnaques": int((masque & (y == "arnaque_fraude")).sum()),
        }

    masques = {"global": np.ones(len(y), bool)} | {e: ecritures == e for e in GROUPES}
    difficile = (test["difficile"] == "oui").to_numpy()
    resultats = {
        "graine": GRAINE,
        "seuil": cascade.seuil,
        "comparaison": {
            "Règles seules": resumer(y, p_regles),
            "Modèle seul": resumer(y, p_modele),
            "Cascade": resumer(y, p),
        },
        "par_ecriture": {nom: resumer(y[m], p[m]) for nom, m in masques.items()},
        "par_classe": par_classe(y, p),
        "automatique": {nom: vue_auto(m) for nom, m in masques.items()},
        "difficulte": {
            nom: {"effectif": int(m.sum()), "exactitude": round(float((y[m] == p[m]).mean()), 4)}
            for nom, m in (("difficile", difficile), ("courant", ~difficile))
        },
        "regles": {"test": mesurer_regles(test), "train": mesurer_regles(train)},
        "detection_ecriture": round(float((decisions["ecriture"].to_numpy() == ecritures).mean()), 4),
    }
    predictions = test[["id", "texte", "etiquette", "ecriture", "difficile", "commentaire"]].assign(
        predit=p, etape=decisions["etape"], score=decisions["score"], raison=decisions["raison"]
    )
    return resultats, predictions


def rediger_erreurs(predictions: pd.DataFrame) -> str:
    """Joint l'analyse écrite à la main (cause, piste) aux prédictions du moment."""
    fautes = predictions[predictions["etiquette"] != predictions["predit"]]
    analyses = pd.read_csv(DONNEES / "analyse_erreurs.csv")
    s = ["# Analyse des erreurs", "", "Fichier généré par `scripts/evaluer.py`.", ""]
    s += [f"La cascade se trompe sur {len(fautes)} textes, dont "]
    s[-1] += f"{(fautes['etape'] != 'revue_humaine').sum()} sans relecture humaine."
    s += [""]
    s += ["| Attendu | Prédit | Nombre |", "|---|---|---:|"]
    compte = fautes.groupby(["etiquette", "predit"]).size().sort_values(ascending=False, kind="stable")
    s += [f"| {a} | {b} | {n} |" for (a, b), n in compte.items()]
    s += ["", "## Dix erreurs réelles", ""]
    s += ["Les erreurs sans relecture d'abord. Les règles et le modèle n'ont pas été corrigés ensuite.", ""]
    for n, a in enumerate(analyses.itertuples(), 1):
        trouvees = fautes[fautes["id"] == a.id]
        if trouvees.empty:
            s += [f"### {n}. {a.id}", "", "Ce texte n'est plus une erreur : analyse à remplacer.", ""]
            continue
        f = trouvees.iloc[0]
        s += [f"### {n}. {a.id} ({f['ecriture']})", "", f"> {f['texte']}", ""]
        s += [f"- Attendu : `{f['etiquette']}` ; prédit : `{f['predit']}`"]
        s += [f"- Étape : `{f['etape']}`, score {dec(f['score'])}"]
        s += [f"- Cause probable : {a.cause}", f"- Piste : {a.piste}", ""]
    return "\n".join(s)


def main() -> None:
    resultats, predictions = evaluer()
    RAPPORTS.mkdir(exist_ok=True)
    (RAPPORTS / "metriques.json").write_text(
        json.dumps(resultats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    predictions.to_csv(RAPPORTS / "predictions_test.csv", index=False, lineterminator="\n")
    tracer_confusions(
        predictions["etiquette"].to_numpy(),
        predictions["predit"].to_numpy(),
        predictions["ecriture"].to_numpy(),
    )
    (RAPPORTS / "erreurs.md").write_text(rediger_erreurs(predictions), encoding="utf-8")
    texte = rediger(resultats)
    (RAPPORTS / "resultats.md").write_text(texte, encoding="utf-8")
    print(texte)


if __name__ == "__main__":
    main()
