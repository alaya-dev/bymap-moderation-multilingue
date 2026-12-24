"""Distances de pHash entre originaux et copies modifiées, choix du seuil, mesure des échecs."""

import io
import itertools
import json

import matplotlib
import numpy as np
from PIL import Image

from moderation.config import DONNEES, RAPPORTS
from moderation.hachage import SEUIL_DISTANCE, empreinte

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def jpeg(image: Image.Image, qualite: int) -> Image.Image:
    memoire = io.BytesIO()
    image.save(memoire, "JPEG", quality=qualite)
    return Image.open(memoire).convert("RGB")


def recadrer(image: Image.Image, part: float) -> Image.Image:
    """Retire `part` de la largeur et de la hauteur, autour du centre."""
    dx, dy = image.width * part / 2, image.height * part / 2
    return image.crop((round(dx), round(dy), round(image.width - dx), round(image.height - dy)))


def reduire(image: Image.Image, facteur: float) -> Image.Image:
    return image.resize((round(image.width * facteur), round(image.height * facteur)))


VARIANTES = {
    "JPEG qualité 30": lambda i: jpeg(i, 30),
    "JPEG qualité 10": lambda i: jpeg(i, 10),
    "Taille 50 %": lambda i: reduire(i, 0.5),
    "Taille 20 %": lambda i: reduire(i, 0.2),
    "Recadrage 5 %": lambda i: recadrer(i, 0.05),
    "Recadrage 10 %": lambda i: recadrer(i, 0.10),
    "Recadrage 20 %": lambda i: recadrer(i, 0.20),
    "Recadrage 35 %": lambda i: recadrer(i, 0.35),
    "Taille 50 % + JPEG 30 + recadrage 5 %": lambda i: jpeg(recadrer(reduire(i, 0.5), 0.05), 30),
}


def main() -> None:
    chemins = sorted((DONNEES / "images_hachage").glob("*.jpg"))
    originaux = {c.stem: Image.open(c).convert("RGB") for c in chemins}
    hachages = {nom: empreinte(i) for nom, i in originaux.items()}
    copies = {
        v: {nom: int(hachages[nom] - empreinte(f(i))) for nom, i in originaux.items()}
        for v, f in VARIANTES.items()
    }
    paires = {(a, b): int(hachages[a] - hachages[b]) for a, b in itertools.combinations(hachages, 2)}
    gabarit = {p: d for p, d in paires.items() if all(n.startswith("affiche") for n in p)}
    differentes = [d for p, d in paires.items() if p not in gabarit]
    toutes = [d for v in copies.values() for d in v.values()]

    seuils = []
    for s in range(0, 33, 2):
        seuils.append(
            {
                "seuil": s,
                "copies_retrouvees": round(float(np.mean([d <= s for d in toutes])), 4),
                "fausses_alertes": round(float(np.mean([d <= s for d in differentes])), 4),
                "fausses_alertes_meme_gabarit": sum(d <= s for d in gabarit.values()),
            }
        )
    par_variante = {
        v: {
            "mediane": float(np.median(list(d.values()))),
            "max": max(d.values()),
            "retrouvees": sum(x <= SEUIL_DISTANCE for x in d.values()),
            "total": len(d),
        }
        for v, d in copies.items()
    }
    synthese = {
        "seuil": SEUIL_DISTANCE,
        "originaux": len(originaux),
        "par_variante": par_variante,
        "paires_differentes": {
            "total": len(differentes),
            "min": min(differentes),
            "mediane": float(np.median(differentes)),
            "fausses_alertes": sum(d <= SEUIL_DISTANCE for d in differentes),
        },
        "paires_meme_gabarit": {" / ".join(p): d for p, d in gabarit.items()},
        "seuils": seuils,
    }
    RAPPORTS.mkdir(exist_ok=True)
    (RAPPORTS / "hachage.json").write_text(
        json.dumps(synthese, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    legeres = [
        d for v, x in copies.items() if v not in ("Recadrage 20 %", "Recadrage 35 %") for d in x.values()
    ]
    fortes = [d for v in ("Recadrage 20 %", "Recadrage 35 %") for d in copies[v].values()]
    fig, ax = plt.subplots(figsize=(7.4, 4))
    series = [legeres, fortes, differentes, list(gabarit.values())]
    ax.hist(
        series,
        bins=np.arange(-1, 47, 2),
        stacked=True,
        color=["#2a78d6", "#8fbcee", "#8a8a8a", "#d9822b"],
        label=[
            "Copies légères",
            "Recadrage 20 % et 35 %",
            "Images différentes",
            "Même gabarit, contenu différent",
        ],
    )
    ax.axvline(SEUIL_DISTANCE + 1, color="#c0392b", ls="--", label=f"seuil : {SEUIL_DISTANCE}")
    ax.set(xlabel="Distance de Hamming (bits sur 64)", ylabel="Nombre de paires")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(RAPPORTS / "hachage.png", dpi=130, metadata={"Software": None})

    p = synthese["paires_differentes"]
    s = ["# Hachage perceptuel", "", "Fichier généré par `scripts/evaluer_hachage.py`.", ""]
    s += [f"{len(originaux)} originaux, seuil : distance ≤ {SEUIL_DISTANCE} bits sur 64.", ""]
    s += ["| Transformation | Distance médiane | Distance max | Copies retrouvées |", "|---|---:|---:|---:|"]
    s += [
        f"| {v} | {x['mediane']:.0f} | {x['max']} | {x['retrouvees']}/{x['total']} |"
        for v, x in par_variante.items()
    ]
    s += [
        "",
        f"Images différentes : {p['total']} paires, distance min {p['min']}, médiane {p['mediane']:.0f}, ",
    ]
    s[-1] += f"{p['fausses_alertes']} fausse(s) alerte(s)."
    s += ["", "Affiches au même gabarit mais au contenu différent :", ""]
    s += [
        f"- {n} : distance {d} ({'fausse alerte' if d <= SEUIL_DISTANCE else 'bien séparées'})"
        for n, d in synthese["paires_meme_gabarit"].items()
    ]
    s += [
        "",
        "| Seuil | Copies retrouvées | Fausses alertes | Même gabarit confondu |",
        "|---:|---:|---:|---:|",
    ]
    s += [
        f"| {x['seuil']} | {100 * x['copies_retrouvees']:.1f} % | {100 * x['fausses_alertes']:.1f} % "
        f"| {x['fausses_alertes_meme_gabarit']}/{len(gabarit)} |"
        for x in seuils
    ]
    s += ["", "![Distribution des distances](hachage.png)"]
    (RAPPORTS / "hachage.md").write_text("\n".join(s) + "\n", encoding="utf-8")
    print("\n".join(s))


if __name__ == "__main__":
    main()
