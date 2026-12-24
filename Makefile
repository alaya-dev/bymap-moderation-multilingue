PY ?= .venv/bin/python
export OMP_NUM_THREADS ?= 2

.PHONY: installer donnees entrainer selection evaluer rapports reproduire api demo test lint docker \
        r-texte r-hachage r-externe

installer:            ## Environnement et dépendances
	python3 -m venv .venv
	$(PY) -m pip install -q -r requirements-dev.txt -r requirements-embeddings.txt
	$(PY) -m pip install -q --no-deps -e .

donnees:              ## Contrôle des données et tableau de répartition
	$(PY) scripts/controler_donnees.py
	$(PY) scripts/accord_annotation.py

selection:            ## Comparaison des modèles sur train
	$(PY) -W ignore scripts/choisir_modele.py

entrainer:            ## Seuil et modèle final
	$(PY) -W ignore scripts/entrainer.py

evaluer: entrainer    ## Évaluation texte seulement
	$(PY) scripts/evaluer.py

rapports:             ## Régénère tout reports/ (la latence se mesure seule, à la fin)
	$(MAKE) -j3 donnees selection entrainer
	$(MAKE) -j3 r-texte r-hachage r-externe
	$(PY) scripts/evaluer_ocr.py
	$(PY) scripts/mesurer_latence.py

r-texte:
	$(PY) scripts/evaluer.py
r-hachage:
	$(PY) scripts/evaluer_hachage.py
r-externe:
	$(PY) scripts/controle_externe.py

reproduire: entrainer ## Compare le F1 recalculé au F1 publié
	$(PY) scripts/verifier_reproductibilite.py

api:                  ## API sur http://127.0.0.1:8000/docs
	$(PY) -m uvicorn moderation.api:app --port 8000

demo:                 ## Démonstration en une commande
	./scripts/demo.sh

test:
	$(PY) -m pytest -q

lint:
	$(PY) -m ruff check .
	$(PY) -m ruff format --check .

docker:
	docker build -t bymap-moderation .
