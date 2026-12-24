import pytest

from moderation.normalisation import MOTIF_TELEPHONE, detecter_ecriture, masquer, normaliser


@pytest.mark.parametrize(
    ("brut", "attendu"),
    [
        ("Énorme  PROMO", "enorme promo"),
        ("أهلاً وسهلاً", "اهلا وسهلا"),
        ("مدرسة إلى", "مدرسه الي"),
        ("برشاااااا", "برشاا"),
        ("bniiiiin", "bniin"),
        ("٠٠ ١٢٣ ٤٥٦", "00 123 456"),
        ("مـــرحبا", "مرحبا"),
        ("a\u200bb", "ab"),
    ],
)
def test_normaliser(brut, attendu):
    assert normaliser(brut) == attendu


def test_chiffres_arabizi_conserves():
    assert normaliser("3aslema 7ouma 9ahwa 5obz") == "3aslema 7ouma 9ahwa 5obz"
    assert masquer("3aslema 7ouma 9ahwa") == "3aslema 7ouma 9ahwa"


def test_chiffres_repetes_conserves():
    assert normaliser("5000 DT") == "5000 dt"


def test_masquer():
    assert masquer("appelez 00 123 456 ou http://a.example/x pour 50 dt") == (
        "appelez zztel ou zzlien pour zznb dt"
    )


@pytest.mark.parametrize("numero", ["00 123 456", "00123456", "00.12.34.56", "+00 12 345 678"])
def test_telephone(numero):
    assert MOTIF_TELEPHONE.search(numero)


def test_prix_n_est_pas_un_telephone():
    assert not MOTIF_TELEPHONE.search("menu a 1500 millimes ou 25 dt")


@pytest.mark.parametrize(
    ("texte", "ecriture"),
    [
        ("Le café est très bon et le service aussi", "francais"),
        ("القهوة باهية برشا", "arabe"),
        ("el 9ahwa behya barcha w el 7ouma m3amra", "arabizi"),
        ("The coffee is great and the staff are kind", "anglais"),
        ("Bonjour à tous, القهوة محلولة اليوم", "mixte"),
        ("🔥🔥 123", "indetermine"),
    ],
)
def test_ecriture(texte, ecriture):
    assert detecter_ecriture(texte) == ecriture
