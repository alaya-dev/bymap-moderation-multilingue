# Hachage perceptuel

Fichier généré par `scripts/evaluer_hachage.py`.

16 originaux, seuil : distance ≤ 10 bits sur 64.

| Transformation | Distance médiane | Distance max | Copies retrouvées |
|---|---:|---:|---:|
| JPEG qualité 30 | 0 | 2 | 16/16 |
| JPEG qualité 10 | 2 | 4 | 16/16 |
| Taille 50 % | 0 | 2 | 16/16 |
| Taille 20 % | 0 | 2 | 16/16 |
| Recadrage 5 % | 4 | 10 | 16/16 |
| Recadrage 10 % | 10 | 18 | 11/16 |
| Recadrage 20 % | 20 | 28 | 1/16 |
| Recadrage 35 % | 28 | 38 | 0/16 |
| Taille 50 % + JPEG 30 + recadrage 5 % | 4 | 10 | 16/16 |

Images différentes : 117 paires, distance min 14, médiane 32, 0 fausse(s) alerte(s).

Affiches au même gabarit mais au contenu différent :

- affiche_0 / affiche_1 : distance 10 (fausse alerte)
- affiche_0 / affiche_2 : distance 6 (fausse alerte)
- affiche_1 / affiche_2 : distance 6 (fausse alerte)

| Seuil | Copies retrouvées | Fausses alertes | Même gabarit confondu |
|---:|---:|---:|---:|
| 0 | 32.6 % | 0.0 % | 0/3 |
| 2 | 45.8 % | 0.0 % | 0/3 |
| 4 | 58.3 % | 0.0 % | 0/3 |
| 6 | 64.6 % | 0.0 % | 2/3 |
| 8 | 67.4 % | 0.0 % | 2/3 |
| 10 | 75.0 % | 0.0 % | 3/3 |
| 12 | 75.7 % | 0.0 % | 3/3 |
| 14 | 78.5 % | 0.9 % | 3/3 |
| 16 | 79.2 % | 0.9 % | 3/3 |
| 18 | 82.6 % | 0.9 % | 3/3 |
| 20 | 84.0 % | 1.7 % | 3/3 |
| 22 | 87.5 % | 6.0 % | 3/3 |
| 24 | 91.0 % | 9.4 % | 3/3 |
| 26 | 92.4 % | 14.5 % | 3/3 |
| 28 | 95.1 % | 29.1 % | 3/3 |
| 30 | 95.1 % | 44.4 % | 3/3 |
| 32 | 96.5 % | 66.7 % | 3/3 |

![Distribution des distances](hachage.png)
