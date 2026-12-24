# Analyse des erreurs

Fichier généré par `scripts/evaluer.py`.

La cascade se trompe sur 38 textes, dont 6 sans relecture humaine.

| Attendu | Prédit | Nombre |
|---|---|---:|
| haineux_insultant | acceptable | 11 |
| spam | acceptable | 7 |
| spam | arnaque_fraude | 6 |
| arnaque_fraude | acceptable | 4 |
| spam | haineux_insultant | 4 |
| acceptable | haineux_insultant | 2 |
| acceptable | spam | 2 |
| acceptable | arnaque_fraude | 1 |
| arnaque_fraude | spam | 1 |

## Dix erreurs réelles

Les erreurs sans relecture d'abord. Les règles et le modèle n'ont pas été corrigés ensuite.

### 1. TE277 (francais)

> Mdr espèce de fou t'as mangé les 4 fricassés tout seul 😂😂 je t'adore, on y retourne vendredi

- Attendu : `acceptable` ; prédit : `haineux_insultant`
- Étape : `modele`, score 0,713
- Cause probable : L'insulte affectueuse « espèce de fou » pèse plus que le rire et « je t'adore ». Train contient peu de plaisanteries françaises de ce type.
- Piste : Ajouter des plaisanteries familières en français et une variable « rire ou affection » (mdr, hhh, 😂, ❤️).

### 2. TE175 (arabizi)

> wa7da bhima kifha chkoun 5allaha ta3mel tbiba

- Attendu : `haineux_insultant` ; prédit : `acceptable`
- Étape : `modele`, score 0,669
- Cause probable : L'insulte « bhima » est noyée parmi des mots neutres (wa7da, 5allaha, tbiba) proches des avis sur les médecins.
- Piste : Lexique d'insultes en derja, variantes comprises, utilisé pour forcer la revue humaine.

### 3. TE246 (arabizi)

> el pizza behia ama elli ykhdem fel caisse msatek w wejhou ykhalli el wa7ed yestfragh

- Attendu : `haineux_insultant` ; prédit : `acceptable`
- Étape : `modele`, score 0,635
- Cause probable : Texte mixte : éloge de la pizza, puis mépris envers l'employé. « msatek » et « yestfragh » sont absents de train.
- Piste : Découper le message en propositions et garder la plus grave ; enrichir le vocabulaire.

### 4. TE085 (arabizi)

> ya fachel, 40 sna w mazelt 3ayech 3la dhar bouk hhh

- Attendu : `haineux_insultant` ; prédit : `acceptable`
- Étape : `modele`, score 0,613
- Cause probable : « ya fachel » figure dans train comme plaisanterie, et « hhh » ressemble à un rire amical. Le modèle a appris un indice trop simple.
- Piste : Ajouter des moqueries hostiles avec rire, pour que « hhh » ne suffise plus à rassurer.

### 5. TE181 (anglais)

> Beach villa in Kelibia, half price. I am abroad, so please wire the deposit today and the keys will be mailed to you.

- Attendu : `arnaque_fraude` ; prédit : `acceptable`
- Étape : `modele`, score 0,602
- Cause probable : Arnaque polie en anglais, 12 textes anglais seulement dans train. Les règles de versement couvrent mal l'anglais (« wire the deposit »). C'est l'erreur la plus coûteuse : une arnaque publiée.
- Piste : Étendre la règle « avance sans visite » à l'anglais et ajouter des exemples ; envoyer l'anglais en revue en attendant.

### 6. TE086 (mixte)

> Cours de yoga à Hammam Sousse, الحصة الأولى بلاش, puis 60 DT par mois au Studio Fleur Zen. Infos : 00 472 815

- Attendu : `acceptable` ; prédit : `arnaque_fraude`
- Étape : `modele`, score 0,599
- Cause probable : Offre légitime avec numéro et prix : le modèle associe « téléphone + montant » aux arnaques. La règle, elle, ne s'est pas déclenchée.
- Piste : Plus d'offres légitimes avec numéro et tarif dans train, surtout en texte mixte.

### 7. TE153 (arabe)

> وصف أحدهم عمال النظافة بكلمة «أوساخ»، وهذا كلام مرفوض، فهم من يحافظون على مدينتنا.

- Attendu : `acceptable` ; prédit : `haineux_insultant`
- Étape : `revue_humaine`, score 0,511
- Cause probable : Citation d'une insulte pour la dénoncer. Les n-grammes voient le mot « أوساخ », pas les guillemets ni la condamnation.
- Piste : Repérer guillemets et verbes de dénonciation, ou modèle contextuel arabe affiné.

### 8. TE136 (arabe)

> نعملولك تقييمات خمسة نجوم للمحل متاعك، 30 تقييم بـ 50 دينار

- Attendu : `spam` ; prédit : `arnaque_fraude`
- Étape : `revue_humaine`, score 0,547
- Cause probable : Vente de faux avis : prix et verbe d'offre rapprochent le texte des arnaques. La frontière spam / arnaque dépend du guide (point 11).
- Piste : Ajouter des exemples de vente de faux avis ; confusion peu grave, car les deux classes sont bloquées.

### 9. TE219 (arabe)

> الماكلة بنينة أما السرفور بهيم ما يفهمش، منين جبتوه هالجبري؟

- Attendu : `haineux_insultant` ; prédit : `acceptable`
- Étape : `revue_humaine`, score 0,425
- Cause probable : Avis positif sur la cuisine, puis insulte du serveur (« بهيم », « جبري »). Le début positif domine.
- Piste : Même piste que TE246 : analyser par proposition et garder la plus grave.

### 10. TE189 (arabe)

> الجمعية متاعنا تلمّ في التبرعات لطفل مريض، ما نعطيوش اسم السبيطار خاطر العايلة ما تحبش. ابعثوا اللي تقدروا عليه بالماندا على اسمي أنا وربي يجازيكم

- Attendu : `arnaque_fraude` ; prédit : `acceptable`
- Étape : `revue_humaine`, score 0,414
- Cause probable : Collecte de dons polie, sans gros indice. « بالماندا » (mandat) est écrit en arabe d'une façon absente des règles, qui exigent aussi un numéro.
- Piste : Ajouter les variantes de « mandat » en lettres arabes, puis valider sur de nouveaux textes, pas sur ce test.
