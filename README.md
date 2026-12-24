# Modération multilingue

[![CI](https://github.com/alaya-dev/bymap-moderation-multilingue/actions/workflows/ci.yml/badge.svg)](https://github.com/alaya-dev/bymap-moderation-multilingue/actions/workflows/ci.yml)

Mini service qui classe un texte court ou une image en `acceptable`, `haineux_insultant`, `arnaque_fraude` ou `spam`, en français, arabe, derja et arabizi. Il sait dire quand un humain doit trancher.

Test de sélection PFE ByMap, sujet IA-01. Auteur : Youssef Alaya. [Rapport](docs/rapport.md) · [Guide d'annotation](docs/guide_annotation.md) · [Résultats détaillés](reports/resultats.md) · [Dix erreurs analysées](reports/erreurs.md)

## Résultats

Jeu de test : 288 textes fictifs, jamais utilisés pour entraîner ou régler le système.

| Cascade, toutes les prédictions | F1 macro | IC 95 % | Acceptables mal classés |
|---|---:|---:|---:|
| Global | 0,869 | 0,826 à 0,905 | 5/72 (6,9 %) |
| Français | 0,931 | 0,874 à 0,977 | 1/22 (4,5 %) |
| Arabe et derja en lettres arabes | 0,830 | 0,756 à 0,899 | 1/22 (4,5 %) |
| Arabizi | 0,876 | 0,801 à 0,943 | 2/22 (9,1 %) |

En ne gardant que les décisions automatiques, 41,3 % des textes partent en revue humaine et l'erreur sur le reste est de 3,5 %.

> **À lire avant ces chiffres.** Train et test sont synthétiques et écrits par la même famille d'IA, ce qui gonfle les scores. Sur 1 000 vrais commentaires positifs en arabizi (corpus TUNIZI), le service en bloquerait **16,4 %** sans relecture. Il n'est donc pas prêt pour la production sans données réelles annotées.

## Fonctionnement

```mermaid
flowchart LR
    I[Image] -->|OCR Tesseract| N
    T[Texte] --> N[Normalisation et écriture]
    N --> R{Une règle se déclenche ?}
    R -->|oui| A[arnaque_fraude, étape regle]
    R -->|non| M[TF-IDF + régression logistique]
    M --> S{Score ≥ 0,55 ?}
    S -->|oui| D[Étiquette, étape modele]
    S -->|non| H[Étiquette probable, étape revue_humaine]
```

Trois règles : numéro **et** demande de versement ; demande de code ou de mot de passe ; lien **et** au moins un autre indice d'arnaque. Un numéro seul ne bloque jamais.

## Installation

Prérequis : Python 3.12, `make`, Tesseract et ses langues.

```bash
sudo apt-get install tesseract-ocr tesseract-ocr-ara tesseract-ocr-fra tesseract-ocr-eng
```

```bash
git clone https://github.com/alaya-dev/bymap-moderation-multilingue.git && cd bymap-moderation-multilingue
```

```bash
make installer
```

## Commandes

| Commande | Effet |
|---|---|
| `make reproduire` | Entraîne, réévalue et compare le F1 au F1 publié |
| `make rapports` | Régénère tout `reports/` (1 à 2 minutes) |
| `make demo` | Lance l'API et envoie 12 textes et 4 images |
| `make api` | API sur http://127.0.0.1:8000/docs (après `make entrainer`) |
| `make test` et `make lint` | pytest et ruff |
| `make donnees` | Contrôle de fuite, de doublons et de données fictives |

Deux étapes de `make rapports` utilisent le réseau : le modèle d'embeddings (environ 220 Mo) et TUNIZI. Sans réseau, leurs rapports précédents sont conservés. La latence varie d'une machine à l'autre ; les autres chiffres sont déterministes.

Avec Docker :

```bash
docker build -t bymap-moderation . && docker run --rm -p 8000:8000 bymap-moderation
```

## API

```bash
curl -s localhost:8000/moderate/text -H 'Content-Type: application/json' -d '{"texte":"Votre compte sera fermé ce soir, envoyez-nous le code reçu par SMS"}'
```

```json
{"etiquette":"arnaque_fraude","score":0.9714,"etape":"regle","raison":"Demande de code, de mot de passe ou de données bancaires","a_revoir":false,"ecriture":"francais","regle":"demande_de_secret"}
```

Cas ambigu, renvoyé à un humain avec l'étiquette la plus probable (fausse ici : c'est un avertissement légitime) :

```bash
curl -s localhost:8000/moderate/text -H 'Content-Type: application/json' -d '{"texte":"Attention, un faux livreur demande des codes par téléphone, ne donnez rien"}'
```

```json
{"etiquette":"arnaque_fraude","score":0.3221,"etape":"revue_humaine","raison":"Confiance 0.32 sous le seuil 0.55 (indices : telephone, demande, livreur)","a_revoir":true,"ecriture":"francais","regle":null}
```

Image :

```bash
curl -s localhost:8000/moderate/image -F image=@data/images_ocr/07_faux_gain_ar.png
```

```json
{"etiquette":"arnaque_fraude","score":0.9565,"etape":"regle","raison":"Numéro de téléphone associé à une demande de versement ou d'avance","a_revoir":false,"ecriture":"arabe","regle":"telephone_et_versement","texte_lu":"مبروك. ربحت سيارة جديدة\nادفع 80 دينار مصاريف التسجيل\nعن طريق حوالة قبل الليلة\nالهاتف 00 736 185","confiance_ocr":92.0}
```

Refus : 422 pour un texte vide ou de plus de 2 000 caractères, 413 au-delà de 5 Mo, 415 si le fichier n'est pas un PNG, JPEG ou WebP valide. Le contenu des textes n'est jamais journalisé.

## Structure

```
config/decision.json     seuil de revue et scores des règles
data/                    train, test, revue d'annotation, analyse des erreurs, images
docs/                    guide d'annotation et rapport
reports/                 résultats générés par les scripts
scripts/                 contrôle, sélection, entraînement, évaluation, démonstration
src/moderation/          normalisation, regles, modele, cascade, ocr, hachage, api
tests/                   pytest
```

## Hypothèses

- « Faux positif » : texte acceptable auquel la cascade donne une autre étiquette.
- Le score est la probabilité du modèle ou, pour une règle, sa précision lissée sur train.
- Image sans texte lisible : `etiquette` vaut `null`, car aucune étiquette n'est défendable, et `a_revoir` est vrai.
- Rater une arnaque et bloquer un message légitime coûtent autant (5), contre 1 pour une autre erreur et 0,5 pour une relecture.
- Numéros fictifs commençant par `00`, domaines en `.example`, personnes et marques inventées. Les villes sont réelles.

## Licences

| Ressource | Usage | Licence |
|---|---|---|
| Code, textes et images de ce dépôt | | MIT, voir [LICENSE](LICENSE) |
| [TUNIZI, dépôt iCompass](https://github.com/iCompass-ai/TUNIZI) | Contrôle externe, téléchargé à la demande, non redistribué | MIT |
| [T-HSAB](https://github.com/Hala-Mulki/T-HSAB-A-Tunisian-Hate-Speech-and-Abusive-Dataset) | Non utilisé | Aucune licence publiée |
| [paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | Comparaison seulement | Apache 2.0 |
| [Noto Sans et Noto Sans Arabic](https://github.com/notofonts) | Texte des images de démonstration | SIL OFL 1.1 |

## Limites

Données synthétiques, étiquettes validées par un humain pour 20 textes de test sur 288 seulement, 22 textes par case (intervalles larges), modèle peu sensible à l'ironie et au contexte, OCR capable de sauter des lignes avec une confiance élevée. Détails et usage de l'IA dans le [rapport](docs/rapport.md).
