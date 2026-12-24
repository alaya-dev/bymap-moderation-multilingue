"""Contrôle sur de vrais commentaires : TUNIZI V1 (iCompass, licence MIT), arabizi tunisien.

TUNIZI annote le sentiment, pas la modération. On ne s'en sert donc ni pour entraîner ni pour calculer
un F1 : on regarde seulement combien de commentaires POSITIFS, presque tous légitimes, seraient bloqués.
Les textes sont téléchargés dans .cache/, jamais versionnés ni affichés.
"""

import json
import urllib.request
from collections import Counter

import numpy as np

from moderation.cascade import Cascade
from moderation.config import CLASSES, GRAINE, RACINE, RAPPORTS

REVISION = "b869191b7dceb908107bfa7d85f98e058fbcb13b"
ADRESSE = f"https://raw.githubusercontent.com/iCompass-ai/TUNIZI/{REVISION}/TUNIZI_V1.txt"
TAILLE = 1000


def main() -> None:
    copie = RACINE / ".cache" / "TUNIZI_V1.txt"
    if not copie.exists():
        copie.parent.mkdir(exist_ok=True)
        try:
            with urllib.request.urlopen(ADRESSE, timeout=30) as reponse:
                copie.write_bytes(reponse.read())
        except OSError as erreur:
            print(f"TUNIZI non téléchargé ({erreur}) : rapport précédent conservé.")
            return
    lignes = [x.rsplit(";", 1) for x in copie.read_text(encoding="utf-8").splitlines() if ";" in x]
    positifs = sorted({t.strip() for t, note in lignes if note.strip() == "1" and len(t.strip()) >= 5})
    choisis = np.random.default_rng(GRAINE).choice(positifs, TAILLE, replace=False)
    cascade = Cascade.depuis_fichiers()
    decisions = [cascade.moderer(t) for t in choisis]
    auto = Counter(d.etiquette for d in decisions if not d.a_revoir)
    toutes = Counter(d.etiquette for d in decisions)
    bloques = sum(n for c, n in auto.items() if c != "acceptable")
    resultat = {
        "source": ADRESSE,
        "licence": "MIT",
        "positifs_disponibles": len(positifs),
        "echantillon": TAILLE,
        "predictions": {c: toutes[c] for c in CLASSES},
        "decisions_auto": {c: auto[c] for c in CLASSES},
        "revue_humaine": sum(d.a_revoir for d in decisions),
        "bloques_sans_relecture": bloques,
        "taux_bloques_sans_relecture": round(bloques / TAILLE, 4),
        "taux_predits_non_acceptables": round(1 - toutes["acceptable"] / TAILLE, 4),
    }
    RAPPORTS.mkdir(exist_ok=True)
    (RAPPORTS / "controle_externe.json").write_text(
        json.dumps(resultat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(resultat, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
