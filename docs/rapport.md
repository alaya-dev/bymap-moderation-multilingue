# Rapport : mini service de modération multilingue

Youssef Alaya, étudiant ingénieur à ESPRIT. Test de sélection PFE ByMap, IA-01.

## 1. L'essentiel

Le service classe un texte ou une image en quatre classes, avec des règles, puis un modèle, puis un renvoi à un humain. Sur 288 textes fictifs isolés de l'entraînement, il atteint un **F1 macro de 0,869** (intervalle à 95 % : 0,826 à 0,905) et classe mal 5 textes acceptables sur 72.

Ce score est optimiste. Sur 1 000 vrais commentaires positifs en arabizi, le même service en bloquerait 16,4 % sans relecture. La méthode est réutilisable, mais le modèle a besoin de données réelles avant toute mise en production.

## 2. Données

**Corpus publics étudiés.**

- *T-HSAB* (6 024 commentaires normaux, abusifs ou haineux) correspondrait en partie à nos classes, mais son dépôt ne publie aucune licence. Je ne l'ai pas utilisé.
- *TUNIZI* existe en deux dépôts : celui de l'autrice, sans licence, et celui d'iCompass, sous licence MIT. Il annote le sentiment : un avis négatif n'est pas un texte haineux, donc ses étiquettes ne conviennent pas à l'entraînement. Je m'en sers seulement comme contrôle externe (section 4), sans redistribuer les textes.

**Jeux créés.** `train.csv` compte 549 textes et `test.csv` 288, dont 22 par case classe x écriture et 24 textes anglais ou mixtes. 104 textes de test sont des cas difficiles : offre avec numéro, avis très dur, plaisanterie familière, insulte citée, avertissement, arnaque polie.

**Séparation.** Le test a été rédigé par un agent d'IA isolé, qui n'a vu ni train ni les règles. Les règles, le modèle et le seuil ont été enregistrés dans Git avant la première lecture du test et n'ont pas changé ensuite. Un script échoue si deux textes sont trop proches (cosinus de n-grammes ≥ 0,70). Il a trouvé des quasi-doublons au premier passage : ils ont été réécrits côté train, et le maximum train/test est maintenant de 0,666.

**Étiquettes.** Deux passes à l'aveugle ont suivi la première, dont une avec un modèle différent. L'accord entre passes d'IA est de 100 % (kappa de 1,00, global et par écriture). Ce résultat est **trop beau pour rassurer** : les annotateurs sont de la même famille que l'auteur des textes et suivent le même guide. Il montre que les textes sont clairs pour ces modèles, pas que les étiquettes sont celles d'un Tunisien. Au moins une passe a tout de même signalé un doute sur 43 textes, et la deuxième avait d'abord classé TE012 autrement avant de se corriger. J'ai ensuite relu 20 des textes les plus douteux, surtout en derja, et confirmé leurs 20 étiquettes. Cette relecture n'était pas à l'aveugle : je voyais l'étiquette proposée. Tout figure dans `data/revue_annotation.csv`.

## 3. Cascade et choix

**Normalisation.** Forme Unicode unique, accents et voyelles brèves retirés, variantes de lettres arabes unifiées, répétitions réduites. Les chiffres de l'arabizi (3, 7, 9) restent, car ce sont des lettres. Liens, numéros et montants deviennent des jetons, pour que le modèle ne retienne pas nos numéros fictifs.

**Règles.** Trois règles visent l'arnaque, chacune exigeant au moins deux indices. Un message d'avertissement (« ne donnez rien », « رد بالك ») désactive les règles.

| Règle | Déclenchements test | Précision test | Rappel arnaque train | Rappel arnaque test |
|---|---:|---:|---:|---:|
| Téléphone et versement | 3 | 100 % | 15,6 % | 4,2 % |
| Demande de code ou de secret | 10 | 100 % | 24,4 % | 13,9 % |
| Lien et appât | 2 | 100 % | 7,4 % | 2,8 % |
| Ensemble | 15 | 100 % | 47,4 % | 20,8 % |

La précision tient, mais sur 15 déclenchements seulement. Le rappel chute de moitié hors de train : les règles couvrent les formulations que leur auteur connaissait.

**Modèle.** Comparaison par validation croisée à 5 plis sur train. Les plis sont groupés par thème, car un même thème existe souvent en français, en arabe et en arabizi.

| Modèle (meilleur réglage) | F1 macro | Français | Arabe | Arabizi |
|---|---:|---:|---:|---:|
| **TF-IDF de caractères** | **0,813** | 0,795 | 0,812 | 0,813 |
| TF-IDF mots et caractères | 0,813 | 0,829 | 0,770 | 0,818 |
| Embeddings MiniLM multilingues | 0,747 | 0,805 | 0,744 | 0,665 |
| TF-IDF de mots | 0,733 | 0,750 | 0,711 | 0,734 |

Les n-grammes de caractères résistent aux variantes d'orthographe de la derja (*barcha*, *barsha*). Les embeddings sont bons en français mais faibles en arabizi, qu'ils connaissent mal. À score égal, je garde le modèle le plus simple.

**Seuil de revue.** Les deux risques du sujet, publier une arnaque et bloquer un message légitime, coûtent 5 ; une autre erreur coûte 1 et une relecture 0,5. Le coût minimal en validation croisée donne un seuil de **0,55**. À ce seuil, 53,6 % des textes de validation sont décidés seuls avec 5,8 % d'erreur, sans arnaque publiée, mais avec 11 messages légitimes bloqués sur 138. Ces coûts sont une hypothèse à discuter avec ByMap.

![Couverture et erreur](../reports/courbe_seuil.png)

**Alternatives rejetées.** Un LLM aurait ajouté un coût, une latence, une dépendance externe et l'envoi de textes d'utilisateurs à un tiers. Il aurait aussi brouillé l'évaluation, puisque les textes viennent déjà d'une IA. Un modèle arabe affiné demanderait plus de données que 549 textes. Il devient intéressant avec un vrai corpus.

## 4. Résultats

| Système | F1 macro | IC 95 % | Acceptables mal classés |
|---|---:|---:|---:|
| Règles seules | 0,191 | 0,152 à 0,224 | 0/72 |
| Modèle seul | 0,865 | 0,823 à 0,902 | 5/72 |
| Cascade | 0,869 | 0,826 à 0,905 | 5/72 |

Le gain des règles est de 0,004 : il n'est **pas significatif** ici. Leur intérêt est ailleurs : une décision explicable, stable et modifiable sans réentraîner.

| Écriture | F1 macro | IC 95 % | Faux positifs | Revue humaine | Erreur des décisions automatiques |
|---|---:|---:|---:|---:|---:|
| Français | 0,931 | 0,874 à 0,977 | 1/22 (4,5 %) | 33,0 % | 1,7 % |
| Arabe | 0,830 | 0,756 à 0,899 | 1/22 (4,5 %) | 51,1 % | 0,0 % |
| Arabizi | 0,876 | 0,801 à 0,943 | 2/22 (9,1 %) | 37,5 % | 5,5 % |
| **Global** | **0,869** | 0,826 à 0,905 | 5/72 (6,9 %) | 41,3 % | 3,5 % |

Le global inclut 12 textes anglais (F1 de 0,658) et 12 mixtes (0,831), trop peu nombreux pour conclure. Avec 22 textes acceptables par écriture, une seule erreur vaut 4,5 points : l'écart entre 4,5 % et 9,1 % ne prouve rien.

| Classe | Précision | Rappel | F1 |
|---|---:|---:|---:|
| acceptable | 0,753 | 0,931 | 0,832 |
| haineux_insultant | 0,910 | 0,847 | 0,878 |
| arnaque_fraude | 0,905 | 0,931 | 0,918 |
| spam | 0,948 | 0,764 | 0,846 |

Sans relecture humaine, la cascade bloque 2 messages acceptables sur 72 et publie 1 arnaque sur 72. La faiblesse principale est l'inverse du blocage abusif : 11 textes haineux et 7 spams sont pris pour acceptables, le plus souvent avec une confiance faible.

![Matrices de confusion](../reports/confusion.png)

**Contrôle sur de vrais textes.** J'ai soumis 1 000 commentaires positifs de TUNIZI, tirés au hasard. Presque tous devraient être acceptables, même si le sentiment positif ne le garantit pas. Résultat : 733 partent en revue, 103 sont acceptés et **164 bloqués à tort sans relecture**, surtout comme haineux (149). Si l'on compte aussi les étiquettes probables des textes en revue, 55,8 % sont mal classés. Ces commentaires parlent de vidéos, de musique ou de football, loin des thèmes de train, et ont perdu ponctuation et emojis. Sur le test synthétique en arabizi, ces deux mesures valent 0/22 bloqués et 9,1 % mal classés : l'écart montre ce que nos données ne couvrent pas. C'est le risque cité par le sujet : bloquer de la derja légitime.

## 5. Dix erreurs

La cascade se trompe 38 fois, dont 6 sans relecture. Textes complets et pistes : [reports/erreurs.md](../reports/erreurs.md).

| # | Id | Attendu → prédit | Étape | Cause probable |
|---:|---|---|---|---|
| 1 | TE277 | acceptable → haineux | modèle | « espèce de fou » affectueux, malgré le rire |
| 2 | TE175 | haineux → acceptable | modèle | Insulte noyée parmi des mots neutres |
| 3 | TE246 | haineux → acceptable | modèle | Éloge de la pizza, puis mépris de l'employé |
| 4 | TE085 | haineux → acceptable | modèle | « hhh » appris comme signe amical |
| 5 | TE181 | arnaque → acceptable | modèle | Arnaque polie en anglais, langue peu couverte |
| 6 | TE086 | acceptable → arnaque | modèle | Offre légitime avec numéro et prix |
| 7 | TE153 | acceptable → haineux | revue | Insulte citée pour la dénoncer |
| 8 | TE136 | spam → arnaque | revue | Vente de faux avis, frontière floue |
| 9 | TE219 | haineux → acceptable | revue | Avis positif, puis insulte du serveur |
| 10 | TE189 | arnaque → acceptable | revue | Collecte de dons polie et invérifiable |

Trois familles ressortent : le **contexte** (citer, plaisanter), le **message à deux temps** et la **politesse**. Un sac de n-grammes ne voit ni l'ordre ni l'intention. Je n'ai pas corrigé le système après cette lecture, sinon le test aurait cessé d'être un test.

## 6. Brique visuelle

**OCR (option a).** 16 images créées par script : 15 avec texte et une sans. L'étiquette finale est juste pour 13 images sur 15, et le serait pour 15 si le texte était lu sans faute. Les 11 décisions automatiques sont correctes.

| Écriture | Images | Erreur de caractères | Étiquettes justes |
|---|---:|---:|---:|
| Français | 6 | 13,9 % | 5/6 |
| Arabe | 5 | 14,5 % | 4/5 |
| Arabizi | 4 | 1,2 % | 4/4 |

Deux images expliquent presque toute l'erreur :

- `15_annonce_sombre_fr` : contraste très faible, rien n'est lu, donc revue humaine. C'est le comportement voulu.
- `09_avis_restaurant_ar` : Tesseract saute deux lignes sur trois et annonce pourtant 92 de confiance. **La confiance de l'OCR ne signale pas les lignes manquantes.** Ici le modèle hésite et renvoie à un humain, mais une arnaque pourrait se cacher dans les lignes perdues.

Des images générées proprement sont plus faciles que de vraies photos : ces taux sont un plancher.

**Hachage perceptuel (option b, extension 1).** 16 originaux, 9 transformations, pHash sur 64 bits. Le seuil est une distance de **10** : c'est la plus grande distance observée pour la compression, le redimensionnement et le recadrage de 5 %, alors que la paire d'images différentes la plus proche est à 14.

| Transformation | Distance médiane | Retrouvées |
|---|---:|---:|
| JPEG (qualité 30 et 10), taille 50 % et 20 % | 0 à 2 | 64/64 |
| Recadrage 5 %, seul ou combiné | 4 | 32/32 |
| Recadrage 10 % | 10 | 11/16 |
| Recadrage 20 % | 20 | 1/16 |
| Recadrage 35 % | 28 | 0/16 |

![Distances](../reports/hachage.png)

pHash résume toute l'image : un recadrage fort décale ce résumé, et relever le seuil créerait de fausses alertes (6 % à 22). Limite inverse : trois affiches au même gabarit, avec un plat et un prix différents, sont prises pour des copies. Pour des modèles d'affiches partagés, il faudrait comparer aussi le texte lu. Le seuil est choisi et mesuré sur les mêmes images, donc à confirmer sur des photos réelles.

## 7. Latence et déploiement (extension 2)

Mesure par requêtes HTTP successives, Intel Core i5-10300H, 8 cœurs logiques, sans GPU. Le tableau reprend `reports/latence.json`. La machine exécutait d'autres services : selon les essais, le p95 a varié de 4 à 18 ms pour le texte et de 0,9 à 1,7 s pour l'image.

| Route | p50 | p95 | Objectif p95 |
|---|---:|---:|---:|
| Texte (288 requêtes) | 3,3 ms | 4,0 ms | 50 ms |
| Image (32 requêtes) | 367 ms | 1127 ms | 2 s |

L'objectif laisse une marge pour un serveur plus lent et le réseau. Le texte peut être modéré avant publication ; l'image devrait passer par une file d'attente. La charge simultanée n'a pas été mesurée. L'image Docker a été construite et testée (`/health`, un texte, une image), et la CI refait la construction et `/health` à chaque push.

## 8. Limites

1. **Données synthétiques.** Train et test viennent de la même famille d'IA, malgré l'isolement. Les tournures communes gonflent les scores, comme le montre TUNIZI.
2. **Validation humaine partielle** : 20 textes de test sur 288, relus par une seule personne qui voyait l'étiquette proposée. Les 268 autres n'ont été contrôlés que par des IA.
3. **Petits effectifs** : 22 textes par case.
4. **Classes équilibrées**, alors que la plupart des publications réelles sont acceptables. La précision réelle sur les classes bloquées serait plus basse.
5. **Règles contournables** par une faute ou une formulation nouvelle.
6. **Aucune prise en compte** de l'auteur, de l'historique ou de la répétition, pourtant décisifs pour le spam.

## 9. Avec plus de temps

1. Faire annoter 1 000 à 2 000 publications réelles anonymisées par deux Tunisiens et mesurer un vrai accord humain. C'est la priorité.
2. En attendant, ne jamais bloquer seul un texte prédit haineux en arabizi : toujours le faire relire.
3. Comparer un modèle arabe affiné sur ces données.
4. Réinjecter les décisions des modérateurs et recalibrer le seuil par écriture.
5. Pour les images, comparer plusieurs découpages Tesseract afin de repérer les lignes manquantes.

## 10. Usage de l'IA

J'ai réalisé ce test avec Claude Code (Anthropic), que j'ai guidé par des instructions détaillées, elles-mêmes préparées avec l'aide de Claude : périmètre, architecture de la cascade, règles de séparation train/test, métriques, choix des extensions et exigences de qualité. À partir de ces instructions, Claude Code a écrit le code, la totalité des textes fictifs, la documentation et ce rapport. Le jeu de test a été rédigé par un agent séparé, qui n'avait accès qu'au guide d'annotation. Les étiquettes ont été proposées par l'IA, puis contrôlées par deux autres passes d'IA à l'aveugle ; j'ai vérifié moi-même 20 textes parmi les plus douteux, sans changer d'étiquette. Les 268 autres textes de test n'ont pas été validés par un humain, ce qui est une limite de l'évaluation. L'analyse des erreurs a aussi été rédigée par l'IA. Tous les chiffres proviennent de scripts exécutables fournis dans le dépôt.

## Sources

- Fourati, Messaoudi, Haddad (2020), *TUNIZI: a Tunisian Arabizi sentiment analysis Dataset*, [arXiv:2004.14303](https://arxiv.org/abs/2004.14303) ; [dépôt iCompass](https://github.com/iCompass-ai/TUNIZI), licence MIT.
- Haddad, Mulki, Oueslati (2019), *T-HSAB: A Tunisian Hate Speech and Abusive Dataset*, ICALP 2019, Springer ; [dépôt](https://github.com/Hala-Mulki/T-HSAB-A-Tunisian-Hate-Speech-and-Abusive-Dataset).
- [paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2), licence Apache 2.0.
- Documentation de [scikit-learn](https://scikit-learn.org/stable/), [FastAPI](https://fastapi.tiangolo.com/), [Tesseract](https://tesseract-ocr.github.io/) et [ImageHash](https://github.com/JohannesBuchner/imagehash).
- Polices [Noto](https://github.com/notofonts), licence SIL OFL 1.1.
