"""Latence de l'API par requête HTTP réelle, serveur local, un client à la fois."""

import json
import os
import platform
import socket
import subprocess
import sys
import time

import httpx
import numpy as np

from moderation.config import DONNEES, RAPPORTS
from moderation.donnees import charger_jeu

OBJECTIFS_P95_MS = {"texte": 50, "image": 2000}


def processeur() -> str:
    try:
        with open("/proc/cpuinfo", encoding="utf-8") as f:
            return next(x.split(":", 1)[1].strip() for x in f if x.startswith("model name"))
    except (OSError, StopIteration):
        return platform.processor() or "inconnu"


def mesurer(envoyer, elements) -> dict:
    durees = []
    for element in elements:
        debut = time.perf_counter()
        envoyer(element).raise_for_status()
        durees.append(1000 * (time.perf_counter() - debut))
    p50, p95 = np.percentile(durees, [50, 95])
    return {"requetes": len(durees), "p50_ms": round(float(p50), 1), "p95_ms": round(float(p95), 1)}


def main() -> None:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    commande = [sys.executable, "-m", "uvicorn", "moderation.api:app", "--port", str(port)]
    serveur = subprocess.Popen([*commande, "--log-level", "warning"])
    try:
        with httpx.Client(base_url=f"http://127.0.0.1:{port}", timeout=60) as client:
            for _ in range(120):
                try:
                    client.get("/health")
                    break
                except httpx.TransportError:
                    time.sleep(0.25)
            textes = charger_jeu("test")["texte"].tolist()
            images = sorted((DONNEES / "images_ocr").glob("*.png"))
            for t in textes[:10]:  # mise en route, non mesurée
                client.post("/moderate/text", json={"texte": t})
            resultats = {
                "texte": mesurer(lambda t: client.post("/moderate/text", json={"texte": t}), textes),
                "image": mesurer(
                    lambda i: client.post("/moderate/image", files={"image": (i.name, i.read_bytes())}),
                    images * 2,
                ),
            }
    finally:
        serveur.terminate()
        serveur.wait(timeout=10)
    machine = {
        "processeur": processeur(),
        "coeurs_logiques": os.cpu_count(),
        "python": platform.python_version(),
    }
    for nom, r in resultats.items():
        r["objectif_p95_ms"] = OBJECTIFS_P95_MS[nom]
        r["objectif_tenu"] = r["p95_ms"] <= OBJECTIFS_P95_MS[nom]
    RAPPORTS.mkdir(exist_ok=True)
    (RAPPORTS / "latence.json").write_text(
        json.dumps({"machine": machine} | resultats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"machine": machine} | resultats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
