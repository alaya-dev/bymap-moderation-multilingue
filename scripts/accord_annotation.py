"""Accord entre passes d'IA : taux d'accord et kappa de Cohen, global et par écriture."""

import pandas as pd
from sklearn.metrics import cohen_kappa_score

from moderation.config import DONNEES, ECRITURES, RAPPORTS
from moderation.donnees import charger_jeu


def main() -> None:
    revue = pd.read_csv(DONNEES / "revue_annotation.csv", keep_default_na=False)
    test = charger_jeu("test")
    if not (revue["id"].equals(test["id"]) and revue["etiquette_finale"].equals(test["etiquette"])):
        raise SystemExit("revue_annotation.csv et test.csv ne correspondent plus")
    s = ["# Accord entre passes d'IA", "", "Fichier généré par `scripts/accord_annotation.py`.", ""]
    s += ["Ce n'est **pas** un accord entre annotateurs humains.", ""]
    s += ["| Comparaison | Écriture | n | Accord | Kappa de Cohen |", "|---|---|---:|---:|---:|"]
    for a, b in (("passe_1", "passe_2"), ("passe_1", "passe_3"), ("passe_2", "passe_3")):
        for e in ["global", *ECRITURES]:
            m = pd.Series(True, revue.index) if e == "global" else test["ecriture"] == e
            accord = (revue.loc[m, a] == revue.loc[m, b]).mean()
            kappa = cohen_kappa_score(revue.loc[m, a], revue.loc[m, b])
            s.append(
                f"| {a} / {b} | {e} | {m.sum()} | {100 * accord:.1f} % | {kappa:.3f} |".replace(".", ",")
            )
    douteux = revue["raison"].str.contains("doute signalé").sum()
    valides = (revue["validation_youssef"] != "").sum()
    s += ["", f"Textes sur lesquels au moins une passe a signalé un doute : {douteux}.", ""]
    s += [f"Textes validés par un humain : {valides}.", ""]
    RAPPORTS.mkdir(exist_ok=True)
    (RAPPORTS / "accord_annotation.md").write_text("\n".join(s), encoding="utf-8")
    print("\n".join(s))


if __name__ == "__main__":
    main()
