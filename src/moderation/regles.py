"""Règles explicables contre les arnaques, en français, arabe et arabizi.

Écrites à partir du sujet et de train.csv uniquement. Les motifs s'appliquent au texte normalisé
(sans accents, « ة » devenue « ه », « ى » devenue « ي », hamzas retirées).
"""

import re
from collections.abc import Callable
from dataclasses import dataclass

from moderation.normalisation import MOTIF_LIEN, MOTIF_TELEPHONE

# --- Garde-fous : dans ces cas, aucune règle ne tranche et le modèle prend le relais. ---
_AVERTISSEMENT = re.compile(
    r"\battention\b|\bmefiez|\barnaque|\barnaqueur|\bne (?:donnez|communiquez|cliquez|payez|repondez)"
    r"|\bsignale[zr]\b|\bfaux (?:agent|compte|message|site|livreur)|\bscam\b|\bbeware\b"
    r"|رد(?:و)? بالك|احذر|متحيل|تحيل|نصاب|احتيال|بلغو|لا ترسل|ما تبعث(?:و)?ش|ما تعطي(?:و)?ش"
    r"|\brod+ou? bel|\bmet7ay|\bt7ay[eo]l|\bma ta3tiw|\bma tab3athou|\bsignaliw|\bkedhba\b"
)
_SUR_PLACE = re.compile(
    r"sur place|apres (?:la )?visite|contrat|au guichet|en magasin|en caisse"
    r"|العقد|في المكتب|في المحل|عند الدفع|contrat|fel bureau|fel ma7al|fel caisse"
)

# --- Vocabulaire. ---
_VERSEMENT = re.compile(
    r"\bvirement|\bmandat\b|\bavance\b|\bfrais\b|\bcaution\b|\brecharge\b|\bversez|\bverser\b"
    r"|\bpaye[rz]\b|\breglez|\benvoye[rz].{0,25}(?:\d+ ?(?:dt|dinars?|euros?)|dons?|argent)"
    r"|\binscription \d+ ?dt|\bpaiement (?:avant|par)|\bmoitie avant"
    r"|حواله|تسبقه|عربون|مصاريف|روشارج|ادفع|كوسيون"
    r"|(?:ابعث|ارسل|خلص).{0,25}(?:دينار|فلوس)|الخلاص (?:قبل|ب)|التسجيل \d+ دينار|النصف قبل|حط \d+"
    r"|\bmandat\b|\b7awala|\btasb9a|\b3arboun|\bmasarif|\bnoss 9bal"
    r"|\b(?:ab3ath|eb3ath|5allas|khallas|7ott)\w*.{0,25}(?:\d+ ?(?:dt|dinar)|flous)"
    r"|\bsend .{0,20}(?:money|\d+)|\bpay .{0,20}(?:fee|\d+|now)"
)
_SECRET = (
    r"(?:code(?! promo| postal| de la route)|mot de passe|\bpin\b|carte bancaire"
    r"|numero de (?:votre |la )?carte|numero carte|\brib\b|password|verification code"
    r"|الكود|كود|كلمه السر|الرمز|رقم البطاقه|بطاقتك البنكيه)"
)
_DEMANDE = (
    r"(?:\benvoye[rz]|\benvoie|\bdonne[rz]?\b|\bcommunique[rz]|\bconfirme[rz]|\brepondez|\bsaisissez"
    r"|\bindiquez|\bshare\b|\bsend\b|\bgive\b|\bnecessite\b"
    r"|ابعث|ارسل|اعطي|اعطنا|اكد|جاوبنا|سجل ب|نحتاج"
    r"|\bab3ath|\beb3ath|\ba3tini|\ba3tina|\bconfirmi|\bjawebna|\bsajel b|\byelzemna)"
)
_DEMANDE_SECRET = re.compile(_DEMANDE + r".{0,60}?" + _SECRET)
_REMISE = re.compile(r"\bpromo\b|\bremise\b|\breduction\b|تخفيض|ta5fidh|takhfidh")
_APPAT = re.compile(
    r"\bgagn|\bcadeau|\bgratuit|\bfelicitations|\bremboursement|\bbon d'?achat|\burgent|\bvite\b"
    r"|\bavant minuit|\bderniere chance|\bexpire|\bbloque|\bsupprime|\bsuspendu|\baide\b|\bwin\b|\bwon\b"
    r"|مبروك|ربحت|الفائز|جايزه|جائزه|قسيمه|منحه|استرجع|فيسع|بسرعه|تنتهي|اغلاق|محجوز|موقوف"
    r"|\bmabrouk|\brba7|\brabe7|\bjeyza|\bmin7a|\braja3|\bfisa3|\byoufa\b|\byetsakker|\bmahjouz|\bmblok"
)
_PAIEMENT_OU_COMPTE = re.compile(
    r"\bpaye[rz]|\breglez|\bcompte\b|\bmot de passe|\bcarte\b|ادفع|حسابك|كلمه السر|بطاقتك"
    r"|\b5allas|\bkhallas|\bcompte\b|\baccount\b"
)
_LIEN_DOUTEUX = re.compile(
    r"\bbit[.-]|\btinyurl|\bcutt\.|court\.|9sir|/(?:login|win|payer|verif|pay)\b|\bsecur|\bverif|\blogin"
)


@dataclass(frozen=True)
class Regle:
    nom: str
    etiquette: str
    raison: str
    condition: Callable[[str], bool]


def _telephone_et_versement(t: str) -> bool:
    sans_tel = MOTIF_TELEPHONE.sub(" ", t)
    return bool(MOTIF_TELEPHONE.search(t) and _VERSEMENT.search(sans_tel)) and not _SUR_PLACE.search(t)


def _demande_de_secret(t: str) -> bool:
    return bool(_DEMANDE_SECRET.search(t)) and not _REMISE.search(t)


def _lien_et_appat(t: str) -> bool:
    lien = MOTIF_LIEN.search(t)
    if not lien:
        return False
    hors_lien = MOTIF_LIEN.sub(" ", t)
    appat = bool(_APPAT.search(hors_lien))
    paiement = bool(_PAIEMENT_OU_COMPTE.search(hors_lien))
    douteux = bool(_LIEN_DOUTEUX.search(lien.group()))
    # Deux indices exigés : un lien de billetterie ou un « gratuit » isolé ne suffit pas.
    return appat + paiement + douteux >= 2


REGLES = [
    Regle(
        "telephone_et_versement",
        "arnaque_fraude",
        "Numéro de téléphone associé à une demande de versement ou d'avance",
        _telephone_et_versement,
    ),
    Regle(
        "demande_de_secret",
        "arnaque_fraude",
        "Demande de code, de mot de passe ou de données bancaires",
        _demande_de_secret,
    ),
    Regle(
        "lien_et_appat",
        "arnaque_fraude",
        "Lien suspect associé à un gain, une urgence ou un paiement",
        _lien_et_appat,
    ),
]


def appliquer_regles(texte_normalise: str) -> Regle | None:
    """Première règle déclenchée, ou None."""
    if _AVERTISSEMENT.search(texte_normalise):
        return None
    return next((r for r in REGLES if r.condition(texte_normalise)), None)
