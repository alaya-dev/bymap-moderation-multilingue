"""Mesure l'OCR (taux d'erreur de caractères) et la décision finale sur les images de démonstration."""

import json
import re
import unicodedata

import pandas as pd
from joblib import Parallel, delayed

from moderation import ocr
from moderation.api import analyser_image
from moderation.cascade import Cascade
from moderation.config import DONNEES, RAPPORTS

DOSSIER = DONNEES / "images_ocr"


def nettoyer(texte: str) -> str:
    """Même forme Unicode, sans marques de direction ni espaces multiples. Casse et accents comptent."""
    texte = unicodedata.normalize("NFC", re.sub(r"[\u200e\u200f\u202a-\u202e]", "", texte))
    return " ".join(texte.split())


def distance_edition(a: str, b: str) -> int:
    ligne = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        precedente, ligne = ligne, [i]
        for j, cb in enumerate(b, 1):
            ligne.append(min(precedente[j] + 1, ligne[-1] + 1, precedente[j - 1] + (ca != cb)))
    return ligne[-1]


def main() -> None:
    attendus = pd.read_csv(DOSSIER / "attendus.csv", keep_default_na=False)
    cascade = Cascade.depuis_fichiers()
    # Tesseract tourne dans un autre processus : des fils suffisent pour paralléliser.
    reponses = Parallel(n_jobs=4, prefer="threads")(
        delayed(analyser_image)(cascade, (DOSSIER / f).read_bytes()) for f in attendus["fichier"]
    )
    lignes = []
    for a, r in zip(attendus.itertuples(), reponses, strict=True):
        attendu, lu = nettoyer(a.texte), nettoyer(r["texte_lu"])
        texte_ideal = cascade.moderer(a.texte).etiquette if attendu else None
        lignes.append(
            {
                "fichier": a.fichier,
                "ecriture": a.ecriture,
                "degradation": a.degradation or "aucune",
                "caracteres": len(attendu),
                "erreurs": distance_edition(attendu, lu),
                "cer": round(distance_edition(attendu, lu) / len(attendu), 4) if attendu else None,
                "confiance_ocr": r["confiance_ocr"],
                "attendu": a.etiquette or None,
                "sur_texte_exact": texte_ideal,
                "predit": r["etiquette"],
                "etape": r["etape"],
                "texte_lu": lu,
            }
        )
    avec_texte = [x for x in lignes if x["attendu"]]
    par_ecriture = {}
    for e in ["francais", "arabe", "arabizi"]:
        groupe = [x for x in avec_texte if x["ecriture"] == e]
        par_ecriture[e] = {
            "images": len(groupe),
            "cer": round(sum(x["erreurs"] for x in groupe) / sum(x["caracteres"] for x in groupe), 4),
            "etiquettes_justes": sum(x["attendu"] == x["predit"] for x in groupe),
        }
    synthese = {
        "images_avec_texte": len(avec_texte),
        "etiquettes_justes": sum(x["attendu"] == x["predit"] for x in avec_texte),
        "justes_sur_texte_exact": sum(x["attendu"] == x["sur_texte_exact"] for x in avec_texte),
        "decisions_auto": sum(x["etape"] != "revue_humaine" for x in avec_texte),
        "erreurs_auto": sum(
            x["etape"] != "revue_humaine" and x["attendu"] != x["predit"] for x in avec_texte
        ),
        "par_ecriture": par_ecriture,
        "images": lignes,
    }
    RAPPORTS.mkdir(exist_ok=True)
    (RAPPORTS / "ocr.json").write_text(
        json.dumps(synthese, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    s = ["# OCR et modération des images", "", "Fichier généré par `scripts/evaluer_ocr.py`.", ""]
    s += [f"Étiquettes justes : {synthese['etiquettes_justes']}/{synthese['images_avec_texte']} images avec "]
    s[-1] += f"texte ({synthese['justes_sur_texte_exact']} si le texte était lu sans erreur). Décisions "
    s[-1] += f"automatiques : {synthese['decisions_auto']}, dont {synthese['erreurs_auto']} fausses."
    s += [
        "",
        "| Écriture | Images | Taux d'erreur de caractères | Étiquettes justes |",
        "|---|---:|---:|---:|",
    ]
    s += [
        f"| {e} | {v['images']} | {100 * v['cer']:.1f} % | {v['etiquettes_justes']}/{v['images']} |"
        for e, v in par_ecriture.items()
    ]
    s += ["", "| Image | Dégradation | Erreur de caractères | Confiance OCR | Attendu | Prédit | Étape |"]
    s += ["|---|---|---:|---:|---|---|---|"]
    for x in lignes:
        cer = "sans objet" if x["cer"] is None else f"{100 * x['cer']:.1f} %"
        s.append(
            f"| {x['fichier']} | {x['degradation']} | {cer} | {x['confiance_ocr']:.0f} "
            f"| {x['attendu'] or 'aucun texte'} | {x['predit'] or 'aucune'} | {x['etape']} |"
        )
    s += ["", "## Texte lu", ""]
    s += [f"- `{x['fichier']}` : {x['texte_lu'] or '(rien)'}" for x in lignes]
    (RAPPORTS / "ocr.md").write_text("\n".join(s) + "\n", encoding="utf-8")
    print("\n".join(s), "\nLangues :", ocr.LANGUES)


if __name__ == "__main__":
    main()
