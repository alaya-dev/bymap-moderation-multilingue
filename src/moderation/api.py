"""API de modération. Le contenu des textes n'est jamais journalisé."""

import logging
from contextlib import asynccontextmanager
from typing import Annotated, Literal

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

from moderation import ocr
from moderation.cascade import Cascade, Decision
from moderation.config import LONGUEUR_MAX, TAILLE_IMAGE_MAX

journal = logging.getLogger("moderation")
Etiquette = Literal["acceptable", "haineux_insultant", "arnaque_fraude", "spam"]


class DemandeTexte(BaseModel):
    texte: str = Field(
        max_length=LONGUEUR_MAX,
        description="Texte à modérer",
        examples=["Votre compte est bloqué, envoyez-moi le code reçu par SMS"],
    )

    @field_validator("texte")
    @classmethod
    def non_vide(cls, valeur: str) -> str:
        if not valeur.strip():
            raise ValueError("Le texte est vide")
        return valeur


class ReponseTexte(BaseModel):
    etiquette: Etiquette | None = Field(description="Étiquette la plus probable, même si a_revoir est vrai")
    score: float = Field(ge=0, le=1, description="Probabilité du modèle, ou précision estimée de la règle")
    etape: Literal["regle", "modele", "revue_humaine"]
    raison: str
    a_revoir: bool
    ecriture: str = Field(description="Écriture détectée")
    regle: str | None = Field(default=None, description="Nom de la règle déclenchée")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "etiquette": "arnaque_fraude",
                    "score": 0.9714,
                    "etape": "regle",
                    "raison": "Demande de code, de mot de passe ou de données bancaires",
                    "a_revoir": False,
                    "ecriture": "francais",
                    "regle": "demande_de_secret",
                }
            ]
        }
    }


class ReponseImage(ReponseTexte):
    texte_lu: str
    confiance_ocr: float = Field(description="Confiance moyenne de Tesseract, de 0 à 100")


@asynccontextmanager
async def demarrage(app: FastAPI):
    app.state.cascade = Cascade.depuis_fichiers()
    yield


app = FastAPI(
    title="Modération multilingue",
    version="1.0.0",
    description="Règles, puis modèle, puis revue humaine. Français, arabe, derja et arabizi.",
    lifespan=demarrage,
)


@app.exception_handler(RequestValidationError)
async def erreur_validation(_: Request, erreur: RequestValidationError) -> JSONResponse:
    # La réponse par défaut de FastAPI renvoie l'entrée ; on ne garde que l'emplacement et le message.
    details = [{"champ": ".".join(map(str, e["loc"])), "message": e["msg"]} for e in erreur.errors()]
    return JSONResponse(status_code=422, content={"detail": details})


def _journaliser(route: str, decision: Decision) -> None:
    journal.info("%s etape=%s etiquette=%s", route, decision.etape, decision.etiquette)


@app.get("/health")
def health() -> dict[str, str]:
    return {"statut": "ok"}


@app.post("/moderate/text", response_model=ReponseTexte)
def moderer_texte(demande: DemandeTexte, requete: Request) -> dict:
    decision = requete.app.state.cascade.moderer(demande.texte)
    _journaliser("texte", decision)
    return decision.en_dict()


def analyser_image(cascade: Cascade, contenu: bytes) -> dict:
    lecture = ocr.lire(ocr.ouvrir(contenu))
    if not lecture.lisible:
        raison = "Aucun texte lisible dans l'image"
        decision = Decision(None, 0.0, "revue_humaine", raison, True, "indetermine")
    else:
        decision = cascade.moderer(lecture.texte[:LONGUEUR_MAX])
        if lecture.confiance < ocr.CONFIANCE_MIN:
            decision.etape, decision.a_revoir, decision.regle = "revue_humaine", True, None
            decision.raison = f"Lecture peu fiable (confiance OCR {lecture.confiance:.0f}/100)"
    return decision.en_dict() | {"texte_lu": lecture.texte, "confiance_ocr": lecture.confiance}


@app.post("/moderate/image", response_model=ReponseImage)
async def moderer_image(
    requete: Request, image: Annotated[UploadFile, File(description="PNG, JPEG ou WebP, 5 Mo au plus")]
) -> dict:
    contenu = await image.read(TAILLE_IMAGE_MAX + 1)
    if not contenu:
        raise HTTPException(422, "Le fichier est vide")
    if len(contenu) > TAILLE_IMAGE_MAX:
        raise HTTPException(413, "Image trop lourde")
    try:
        reponse = await run_in_threadpool(analyser_image, requete.app.state.cascade, contenu)
    except ocr.ImageInvalide as erreur:
        raise HTTPException(415, str(erreur)) from erreur
    journal.info("image etape=%s etiquette=%s", reponse["etape"], reponse["etiquette"])
    return reponse
