import pytest
from fastapi.testclient import TestClient

from moderation.api import app
from moderation.cascade import Cascade
from moderation.donnees import charger_jeu
from moderation.modele import construire, preparer


@pytest.fixture(scope="session")
def cascade() -> Cascade:
    """Cascade entraînée sur train.csv, sans dépendre d'un modèle déjà enregistré."""
    train = charger_jeu("train")
    modele = construire().fit(train["texte"].map(preparer), train["etiquette"])
    scores = {"telephone_et_versement": 0.95, "demande_de_secret": 0.97, "lien_et_appat": 0.92}
    return Cascade(modele, 0.55, scores)


@pytest.fixture(scope="session")
def client(cascade, tmp_path_factory):
    patch = pytest.MonkeyPatch()
    patch.setattr(Cascade, "depuis_fichiers", classmethod(lambda cls: cascade))
    with TestClient(app) as c:
        yield c
    patch.undo()
