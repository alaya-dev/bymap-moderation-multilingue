# Répartition des données

Fichier généré par `scripts/controler_donnees.py`.

## test.csv

| Classe | francais | arabe | arabizi | anglais | mixte | Total |
|---|---:|---:|---:|---:|---:|---:|
| acceptable | 22 | 22 | 22 | 3 | 3 | 72 |
| haineux_insultant | 22 | 22 | 22 | 3 | 3 | 72 |
| arnaque_fraude | 22 | 22 | 22 | 3 | 3 | 72 |
| spam | 22 | 22 | 22 | 3 | 3 | 72 |
| Total | 88 | 88 | 88 | 12 | 12 | 288 |

Cas difficiles : 104.

## train.csv

| Classe | francais | arabe | arabizi | anglais | mixte | Total |
|---|---:|---:|---:|---:|---:|---:|
| acceptable | 44 | 44 | 44 | 3 | 3 | 138 |
| haineux_insultant | 44 | 44 | 44 | 3 | 3 | 138 |
| arnaque_fraude | 43 | 43 | 43 | 3 | 3 | 135 |
| spam | 44 | 44 | 44 | 3 | 3 | 138 |
| Total | 175 | 175 | 175 | 12 | 12 | 549 |

Cas difficiles : 188.

## Similarité maximale

Cosinus TF-IDF, 3 à 5-grammes de caractères ; échec à partir de 0.70.

| Comparaison | Maximum |
|---|---:|
| train/test | 0.666 |
| train/train | 0.506 |
| test/test | 0.316 |
