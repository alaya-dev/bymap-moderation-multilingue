import io

from PIL import Image

from moderation.config import DONNEES
from moderation.hachage import distance, meme_image

DOSSIER = DONNEES / "images_hachage"


def test_copie_compressee_retrouvee():
    original = Image.open(DOSSIER / "scene_00.jpg")
    memoire = io.BytesIO()
    original.resize((320, 240)).save(memoire, "JPEG", quality=30)
    assert meme_image(original, Image.open(memoire))


def test_images_differentes():
    a, b = Image.open(DOSSIER / "scene_00.jpg"), Image.open(DOSSIER / "scene_01.jpg")
    assert distance(a, a) == 0 and not meme_image(a, b)
