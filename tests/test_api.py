import io
import logging

import pytest
from PIL import Image

from moderation.config import DONNEES, LONGUEUR_MAX, TAILLE_IMAGE_MAX

IMAGES = DONNEES / "images_ocr"


def envoyer(client, contenu: bytes, nom="image.png"):
    return client.post("/moderate/image", files={"image": (nom, contenu)})


def png(couleur="white", taille=(300, 200), format="PNG") -> bytes:
    memoire = io.BytesIO()
    Image.new("RGB", taille, couleur).save(memoire, format)
    return memoire.getvalue()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json() == {"statut": "ok"}


def test_texte(client):
    r = client.post("/moderate/text", json={"texte": "ab3athli el code eli jek fel sms"})
    assert r.status_code == 200
    corps = r.json()
    assert corps["etiquette"] == "arnaque_fraude" and corps["etape"] == "regle"
    assert {"etiquette", "score", "etape", "raison", "a_revoir"} <= corps.keys()


@pytest.mark.parametrize("texte", ["", "   \n", "a" * (LONGUEUR_MAX + 1)])
def test_texte_refuse(client, texte):
    r = client.post("/moderate/text", json={"texte": texte})
    assert r.status_code == 422


def test_erreur_ne_renvoie_pas_le_texte(client):
    r = client.post("/moderate/text", json={"texte": "secret " * LONGUEUR_MAX})
    assert "secret" not in r.text


def test_journal_sans_contenu(client, caplog):
    with caplog.at_level(logging.DEBUG, logger="moderation"):
        client.post("/moderate/text", json={"texte": "phrase tres reconnaissable"})
    assert "reconnaissable" not in caplog.text and "etape=" in caplog.text


def test_image_arnaque(client):
    corps = envoyer(client, (IMAGES / "03_capture_code_fr.png").read_bytes()).json()
    assert corps["etiquette"] == "arnaque_fraude" and "code" in corps["texte_lu"]


def test_image_arabe(client):
    corps = envoyer(client, (IMAGES / "07_faux_gain_ar.png").read_bytes()).json()
    assert corps["etiquette"] == "arnaque_fraude" and "مبروك" in corps["texte_lu"]


def test_image_sans_texte(client):
    corps = envoyer(client, png()).json()
    assert corps["a_revoir"] and corps["etiquette"] is None and corps["etape"] == "revue_humaine"


@pytest.mark.parametrize(
    ("contenu", "code"),
    [(b"", 422), (b"pas une image", 415), (png(format="GIF"), 415), (b"0" * (TAILLE_IMAGE_MAX + 1), 413)],
)
def test_image_refusee(client, contenu, code):
    assert envoyer(client, contenu).status_code == code


def test_image_tronquee(client):
    contenu = (IMAGES / "03_capture_code_fr.png").read_bytes()
    assert envoyer(client, contenu[: len(contenu) // 2]).status_code == 415
