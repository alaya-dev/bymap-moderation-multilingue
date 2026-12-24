# Résultats sur le jeu de test

Fichier généré par `scripts/evaluer.py`.

## Comparaison des étapes, toutes les prédictions

| Système | F1 macro | IC 95 % | Faux positifs sur acceptable |
|---|---:|---:|---:|
| Règles seules | 0,191 | 0,152 à 0,224 | 0/72 (0,0 %) |
| Modèle seul | 0,865 | 0,823 à 0,902 | 5/72 (6,9 %) |
| Cascade | 0,869 | 0,826 à 0,905 | 5/72 (6,9 %) |

« Règles seules » : acceptable quand aucune règle ne se déclenche.

## Cascade par écriture, toutes les prédictions

| Écriture | n | F1 macro | IC 95 % | Faux positifs | IC 95 % des faux positifs |
|---|---:|---:|---:|---:|---:|
| global | 288 | 0,869 | 0,826 à 0,905 | 5/72 (6,9 %) | 1,4 % à 12,5 % |
| francais | 88 | 0,931 | 0,874 à 0,977 | 1/22 (4,5 %) | 0,0 % à 13,6 % |
| arabe | 88 | 0,830 | 0,756 à 0,899 | 1/22 (4,5 %) | 0,0 % à 13,6 % |
| arabizi | 88 | 0,876 | 0,801 à 0,943 | 2/22 (9,1 %) | 0,0 % à 22,7 % |
| anglais | 12 | 0,658 | 0,346 à 0,914 | 0/3 (0,0 %) | 0,0 % à 0,0 % |
| mixte | 12 | 0,831 | 0,589 à 1,000 | 1/3 (33,3 %) | 0,0 % à 100,0 % |

Anglais et mixte : 12 textes chacun, valeurs seulement indicatives.

## Cascade par classe

| Classe | Précision | Rappel | F1 | n |
|---|---:|---:|---:|---:|
| acceptable | 0,753 | 0,931 | 0,832 | 72 |
| haineux_insultant | 0,910 | 0,847 | 0,878 | 72 |
| arnaque_fraude | 0,905 | 0,931 | 0,918 | 72 |
| spam | 0,948 | 0,764 | 0,846 | 72 |

![Matrices de confusion](confusion.png)

## Décisions automatiques seulement

| Écriture | Décidés sans humain | Renvoi en revue | F1 macro auto | Erreur auto | Acceptables bloqués sans relecture | Arnaques publiées sans relecture |
|---|---:|---:|---:|---:|---:|---:|
| global | 169/288 | 41,3 % | 0,967 | 3,5 % | 2/72 | 1/72 |
| francais | 59/88 | 33,0 % | 0,982 | 1,7 % | 1/22 | 0/22 |
| arabe | 43/88 | 51,1 % | 1,000 | 0,0 % | 0/22 | 0/22 |
| arabizi | 55/88 | 37,5 % | 0,947 | 5,5 % | 0/22 | 0/22 |
| anglais | 5/12 | 58,3 % | 0,833 | 20,0 % | 0/3 | 1/3 |
| mixte | 7/12 | 41,7 % | 0,631 | 14,3 % | 1/3 | 0/3 |

## Cas difficiles

| Cas | n | Exactitude |
|---|---:|---:|
| difficile | 104 | 82,7 % |
| courant | 184 | 89,1 % |

## Règles

| Jeu | Règle | Déclenchements | Couverture | Précision | Rappel sur arnaque |
|---|---|---:|---:|---:|---:|
| test | telephone_et_versement | 3 | 1,0 % | 100,0 % | 4,2 % |
| test | demande_de_secret | 10 | 3,5 % | 100,0 % | 13,9 % |
| test | lien_et_appat | 2 | 0,7 % | 100,0 % | 2,8 % |
| test | ensemble | 15 | 5,2 % | 100,0 % | 20,8 % |
| train | telephone_et_versement | 21 | 3,8 % | 100,0 % | 15,6 % |
| train | demande_de_secret | 33 | 6,0 % | 100,0 % | 24,4 % |
| train | lien_et_appat | 10 | 1,8 % | 100,0 % | 7,4 % |
| train | ensemble | 64 | 11,7 % | 100,0 % | 47,4 % |

Les règles ont été écrites avec train : seule la ligne test mesure leur généralisation.

Écriture détectée correctement : 97,6 % des textes.
