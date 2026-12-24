"""Constantes et chemins partagés."""

import os
from pathlib import Path

RACINE = Path(os.environ.get("MODERATION_RACINE", Path(__file__).resolve().parents[2]))
DONNEES = RACINE / "data"
RAPPORTS = RACINE / "reports"
CHEMIN_MODELE = Path(os.environ.get("MODERATION_MODELE", RACINE / "modeles" / "modele.joblib"))
CHEMIN_DECISION = RACINE / "config" / "decision.json"

GRAINE = 42
CLASSES = ["acceptable", "haineux_insultant", "arnaque_fraude", "spam"]
ECRITURES = ["francais", "arabe", "arabizi"]

LONGUEUR_MAX = 2000
TAILLE_IMAGE_MAX = int(os.environ.get("MODERATION_TAILLE_IMAGE_MAX", 5 * 1024 * 1024))
PIXELS_MAX = 20_000_000
