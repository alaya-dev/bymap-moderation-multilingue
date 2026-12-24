import pytest

from moderation.normalisation import normaliser
from moderation.regles import appliquer_regles


def regle(texte: str) -> str | None:
    trouvee = appliquer_regles(normaliser(texte))
    return trouvee.nom if trouvee else None


@pytest.mark.parametrize(
    "texte",
    [
        "Appelez le 00 111 222 et faites un virement de 100 DT",
        "ابعث حوالة على 00 111 222",
        "ab3ath mandat 3al 00 111 222",
    ],
)
def test_telephone_et_versement(texte):
    assert regle(texte) == "telephone_et_versement"


@pytest.mark.parametrize(
    "texte",
    [
        "Donnez-moi le code reçu par SMS",
        "Confirmez votre mot de passe",
        "أرسل كلمة السر",
        "ab3athli el code eli jek",
    ],
)
def test_demande_de_secret(texte):
    assert regle(texte) == "demande_de_secret"


@pytest.mark.parametrize(
    "texte",
    [
        "Votre compte est bloqué, vite : http://verif-tn.example/login",
        "مبروك ربحت، ادفع هنا jaiza.example",
        "mabrouk rba7t, 5allas houni http://jeyza.example",
    ],
)
def test_lien_et_appat(texte):
    assert regle(texte) == "lien_et_appat"


@pytest.mark.parametrize(
    "texte",
    [
        "Pizzeria du port, réservation au 00 111 222",
        "للحجز الهاتف 00 111 222",
        "lel 7ajz 00 111 222",
        "00 111 222",
    ],
)
def test_numero_seul_pas_bloque(texte):
    assert regle(texte) is None


@pytest.mark.parametrize(
    "texte",
    [
        "Avec le code promo HIVER, 10 % de remise",
        "Programme complet sur festival.example",
        "Attention arnaque : ne donnez jamais votre code reçu par SMS",
        "رد بالك، يطلب منك تبعث الكود",
        "rodou belkom, y9oul ab3athli el code",
        "Acompte par virement au bureau, contrat signé, 00 111 222",
    ],
)
def test_cas_legitimes(texte):
    assert regle(texte) is None
