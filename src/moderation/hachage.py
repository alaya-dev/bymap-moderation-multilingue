"""Images réutilisées : hachage perceptuel (pHash, 64 bits)."""

import imagehash
from PIL import Image

SEUIL_DISTANCE = 10  # justifié par scripts/evaluer_hachage.py


def empreinte(image: Image.Image) -> imagehash.ImageHash:
    return imagehash.phash(image)


def distance(a: Image.Image, b: Image.Image) -> int:
    """Nombre de bits différents, de 0 (identiques) à 64."""
    return int(empreinte(a) - empreinte(b))


def meme_image(a: Image.Image, b: Image.Image, seuil: int = SEUIL_DISTANCE) -> bool:
    return distance(a, b) <= seuil
