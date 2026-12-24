"""Lecture du texte d'une image avec Tesseract (arabe, français, anglais)."""

import io
import os
from dataclasses import dataclass

import pytesseract
from PIL import Image, ImageOps, UnidentifiedImageError

from moderation.config import PIXELS_MAX

# Un fil par lecture : même résultat, et plusieurs requêtes ne se disputent plus les cœurs.
os.environ.setdefault("OMP_THREAD_LIMIT", "1")

LANGUES = "ara+fra+eng"
FORMATS = {"PNG", "JPEG", "WEBP"}
LARGEUR_CIBLE = 1600
CONFIANCE_MIN = 50.0  # confiance moyenne de Tesseract sous laquelle un humain relit
LETTRES_MIN = 5


class ImageInvalide(ValueError):
    """Fichier illisible, format refusé ou image trop grande."""


@dataclass
class Lecture:
    texte: str
    confiance: float

    @property
    def lisible(self) -> bool:
        return sum(c.isalpha() for c in self.texte) >= LETTRES_MIN


def ouvrir(contenu: bytes) -> Image.Image:
    try:
        image = Image.open(io.BytesIO(contenu))
        if image.format not in FORMATS:
            raise ImageInvalide("Format refusé : PNG, JPEG ou WebP attendu")
        if image.width * image.height > PIXELS_MAX:
            raise ImageInvalide("Image trop grande en pixels")
        image.load()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError) as erreur:
        raise ImageInvalide("Image illisible ou corrompue") from erreur
    return ImageOps.exif_transpose(image).convert("RGB")


def lire(image: Image.Image) -> Lecture:
    gris = ImageOps.autocontrast(ImageOps.grayscale(image))
    if gris.width < LARGEUR_CIBLE:
        facteur = min(LARGEUR_CIBLE / gris.width, 3)
        taille = (round(gris.width * facteur), round(gris.height * facteur))
        gris = gris.resize(taille, Image.Resampling.LANCZOS)
    donnees = pytesseract.image_to_data(
        gris, lang=LANGUES, config="--psm 3", output_type=pytesseract.Output.DICT, timeout=30
    )
    lignes: dict[tuple, list[str]] = {}
    confiances = []
    for i, mot in enumerate(donnees["text"]):
        if mot.strip() and float(donnees["conf"][i]) >= 0:
            cle = (donnees["block_num"][i], donnees["par_num"][i], donnees["line_num"][i])
            lignes.setdefault(cle, []).append(mot)
            confiances.append(float(donnees["conf"][i]))
    texte = "\n".join(" ".join(mots) for mots in lignes.values())
    return Lecture(texte, round(sum(confiances) / len(confiances), 1) if confiances else 0.0)
