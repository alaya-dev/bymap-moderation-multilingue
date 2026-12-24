"""Relance l'évaluation et compare le F1 macro à reports/metriques.json. Échoue si l'écart dépasse 0,01."""

import json
import sys

from evaluer import evaluer

from moderation.config import RAPPORTS

TOLERANCE = 0.01


def main() -> int:
    publie = json.loads((RAPPORTS / "metriques.json").read_text(encoding="utf-8"))
    recalcule, _ = evaluer()
    code = 0
    for groupe, valeurs in publie["par_ecriture"].items():
        avant, apres = valeurs["f1_macro"], recalcule["par_ecriture"][groupe]["f1_macro"]
        conforme = abs(avant - apres) <= TOLERANCE
        code |= not conforme
        print(f"{groupe:9} publié {avant:.4f}  recalculé {apres:.4f}  {'OK' if conforme else 'ÉCART'}")
    return int(code)


if __name__ == "__main__":
    sys.exit(main())
