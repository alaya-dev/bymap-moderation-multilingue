from moderation.cascade import Cascade


def test_regle_prioritaire(cascade):
    d = cascade.moderer("Envoyez-moi le code reçu par SMS")
    assert (d.etiquette, d.etape, d.a_revoir) == ("arnaque_fraude", "regle", False)


def test_confiance_faible_garde_l_etiquette(cascade):
    prudente = Cascade(cascade.modele, 1.01, cascade.scores_regles)
    d = prudente.moderer("Le café du coin est agréable")
    assert d.etape == "revue_humaine" and d.a_revoir
    assert d.etiquette in cascade.modele.classes_


def test_confiance_suffisante(cascade):
    confiante = Cascade(cascade.modele, 0.0, cascade.scores_regles)
    d = confiante.moderer("Le café du coin est agréable")
    assert d.etape == "modele" and not d.a_revoir and 0 < d.score <= 1


def test_sans_lettres_a_revoir(cascade):
    d = cascade.moderer("🔥🔥🔥 !!!")
    assert d.a_revoir and d.etape == "revue_humaine"


def test_deterministe(cascade):
    texte = "ya kalb winek, twa7achtek ❤️"
    assert cascade.moderer(texte) == cascade.moderer(texte)
