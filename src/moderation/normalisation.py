"""Normalisation du texte et détection de l'écriture."""

import re
import unicodedata

_INVISIBLES = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\u0640]")
_REPETITIONS = re.compile(r"([^\W\d_])\1{2,}")
_LETTRE_ARABE = re.compile(r"[\u0621-\u064a\u066e-\u06d3]")
_LETTRE_LATINE = re.compile(r"[a-z]")
# Lettres persanes ou maghrébines, et variantes fréquentes, ramenées à une seule forme.
_VARIANTES = str.maketrans(
    {"ى": "ي", "ة": "ه", "ی": "ي", "ک": "ك", "ڨ": "ق", "گ": "ق", "ڤ": "ف", "پ": "ب", "ٱ": "ا"}
    | {"’": "'", "‘": "'", "œ": "oe", "æ": "ae"}
)

# Avec ou sans http : un domaine comme « exemple.example/x » compte comme un lien.
MOTIF_LIEN = re.compile(
    r"https?://[^\s،؛»)]+|www\.[^\s،؛»)]+"
    r"|\b[a-z0-9][a-z0-9-]*(?:\.[a-z0-9-]+)*\.(?:example|com|net|org|info|tn|fr|ly|me|io|xyz|top)\b[^\s،؛»)]*"
)
# Au moins 8 chiffres, séparés au plus par un espace, un point ou un tiret.
MOTIF_TELEPHONE = re.compile(r"(?<![\w.])\+?\d(?:[ .-]?\d){7,13}(?!\d)")


def normaliser(texte: str) -> str:
    """Forme unique d'un texte. Les chiffres de l'arabizi (3, 7, 9...) sont conservés."""
    texte = unicodedata.normalize("NFKD", texte)
    texte = _INVISIBLES.sub("", texte)
    # Retire accents latins, voyelles brèves arabes et hamzas portées (أ, إ, آ deviennent ا).
    texte = "".join(c for c in texte if unicodedata.category(c) != "Mn")
    # Chiffres arabes (٣) vers chiffres européens (3).
    texte = "".join(str(unicodedata.digit(c)) if c.isdigit() else c for c in texte)
    texte = texte.lower().translate(_VARIANTES)
    texte = _REPETITIONS.sub(r"\1\1", texte)
    return re.sub(r"\s+", " ", texte).strip()


def masquer(texte_normalise: str) -> str:
    """Remplace liens, téléphones et grands nombres : le modèle ne doit pas les mémoriser."""
    texte = MOTIF_LIEN.sub(" zzlien ", texte_normalise)
    texte = MOTIF_TELEPHONE.sub(" zztel ", texte)
    texte = re.sub(r"(?<![a-z\d])\d{2,}(?![a-z\d])", " zznb ", texte)
    return re.sub(r"\s+", " ", texte).strip()


_MOTS_FR = set(
    "le la les un une des du de et est vous votre je tu il nous pour dans sur avec pas que qui ce "
    "cette mon ton son au aux en ne plus tres sont mais ou on ma ta sa ces ses se tous toute".split()
)
_MOTS_EN = set(
    "the you your is are and to for my this that with not of in it was on we our have has please "
    "so be at they".split()
)
_MOTS_ARABIZI = set(
    "el fi fel lel mel w bech barcha mouch mta3 ya ena enti chkoun chnowa tawa behi yesser fama "
    "ma bel 3la 3al m3a eli lkol nheb n7eb brabbi inchallah wallah walla wala houni hedha hedhi "
    "bla kol kima ken ahla barka zeda ija".split()
)
_ARABIZI_CHIFFRE = re.compile(r"[a-z][3579]|[3579][a-z]")


def detecter_ecriture(texte: str) -> str:
    """Heuristique : alphabet dominant, puis mots-outils pour l'alphabet latin."""
    t = MOTIF_LIEN.sub(" ", normaliser(texte))
    arabes, latines = len(_LETTRE_ARABE.findall(t)), len(_LETTRE_LATINE.findall(t))
    if arabes + latines == 0:
        return "indetermine"
    part_arabe = arabes / (arabes + latines)
    if part_arabe > 0.75:
        return "arabe"
    if part_arabe > 0.2:
        return "mixte"
    mots = re.findall(r"[a-z0-9]+", t)
    scores = {
        "francais": sum(m in _MOTS_FR for m in mots),
        "anglais": sum(m in _MOTS_EN for m in mots),
        "arabizi": sum(m in _MOTS_ARABIZI or bool(_ARABIZI_CHIFFRE.search(m)) for m in mots),
    }
    premier, second = sorted(scores, key=scores.get, reverse=True)[:2]
    if scores[premier] == 0:
        return "francais"
    if scores[second] >= 3 and scores[second] / scores[premier] >= 0.6:
        return "mixte"
    return premier
