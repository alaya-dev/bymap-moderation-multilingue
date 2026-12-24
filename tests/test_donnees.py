import pandas as pd
from controler_donnees import controler, problemes_fictif

from moderation.donnees import charger_jeu, plis


def test_donnees_valides():
    erreurs, _ = controler(charger_jeu("train"), charger_jeu("test"))
    assert erreurs == []


def test_fuite_detectee():
    train, test = charger_jeu("train"), charger_jeu("test")
    copie = test.iloc[[0]].assign(id="TR9999", texte=test["texte"].iloc[0] + " !")
    erreurs, _ = controler(pd.concat([train, copie], ignore_index=True), test)
    assert any("train/test" in e for e in erreurs)


def test_numero_et_lien_non_fictifs_detectes():
    jeu = pd.DataFrame(
        {"id": ["A", "B", "C"], "texte": ["tel 12 345 678", "voir site-reel.tn", "00 123 456"]}
    )
    assert len(problemes_fictif(jeu, "x")) == 2


def test_plis_sans_theme_partage():
    train = charger_jeu("train")
    for apprentissage, validation in plis(train):
        assert not set(train["groupe"].iloc[apprentissage]) & set(train["groupe"].iloc[validation])


def test_revue_coherente_avec_test():
    revue, test = charger_jeu("revue_annotation"), charger_jeu("test")
    assert revue["etiquette_finale"].tolist() == test["etiquette"].tolist()
