"""Cascade : règles, puis modèle, puis revue humaine si la confiance est faible."""

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from moderation.config import CHEMIN_DECISION, CHEMIN_MODELE
from moderation.modele import charger, indices, preparer
from moderation.normalisation import detecter_ecriture, normaliser
from moderation.regles import appliquer_regles


@dataclass
class Decision:
    etiquette: str | None
    score: float
    etape: str  # regle, modele ou revue_humaine
    raison: str
    a_revoir: bool
    ecriture: str
    regle: str | None = None

    def en_dict(self) -> dict:
        return asdict(self)


class Cascade:
    def __init__(self, modele, seuil: float, scores_regles: dict[str, float]):
        self.modele = modele
        self.seuil = seuil
        self.scores_regles = scores_regles

    @classmethod
    def depuis_fichiers(
        cls, chemin_modele: Path = CHEMIN_MODELE, chemin_decision: Path = CHEMIN_DECISION
    ) -> "Cascade":
        decision = json.loads(chemin_decision.read_text(encoding="utf-8"))
        return cls(charger(chemin_modele), decision["seuil"], decision["scores_regles"])

    def moderer(self, texte: str) -> Decision:
        normalise = normaliser(texte)
        ecriture = detecter_ecriture(texte)

        regle = appliquer_regles(normalise)
        if regle:
            score = self.scores_regles[regle.nom]
            return Decision(regle.etiquette, score, "regle", regle.raison, False, ecriture, regle.nom)

        prepare = preparer(texte)
        probabilites = self.modele.predict_proba([prepare])[0]
        meilleur = int(probabilites.argmax())
        etiquette, score = str(self.modele.classes_[meilleur]), round(float(probabilites[meilleur]), 4)

        if not re.search(r"[^\W\d_]", normalise):
            raison = "Aucune lettre lisible : un humain doit regarder"
            return Decision(etiquette, score, "revue_humaine", raison, True, ecriture)

        mots = indices(self.modele, prepare, etiquette)
        detail = f" (indices : {', '.join(mots)})" if mots else ""
        if score < self.seuil:
            raison = f"Confiance {score:.2f} sous le seuil {self.seuil:.2f}{detail}"
            return Decision(etiquette, score, "revue_humaine", raison, True, ecriture)
        return Decision(etiquette, score, "modele", f"Décision du modèle{detail}", False, ecriture)
