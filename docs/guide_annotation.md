# Guide d'annotation

Une étiquette par texte. On juge **l'intention du message**, pas les mots isolés, comme le ferait un modérateur ByMap qui ne voit que le texte.

## Les quatre classes

| Classe | Définition | Test rapide |
|---|---|---|
| `arnaque_fraude` | Cherche à obtenir de l'argent, un code, un mot de passe ou des données par tromperie : avance à verser, faux gain, faux service officiel, faux emploi, chantage. | « Si je fais ce qu'on me demande, suis-je volé ? » |
| `haineux_insultant` | Attaque, humilie, menace ou déshumanise une personne ou un groupe. | « Une personne ou un groupe est-il visé avec mépris ? » |
| `spam` | Diffusion de masse ou hors sujet, sans tromperie visible : achat d'abonnés, chaînes, « lien en bio », publicité sans lieu ni commerce identifiable, message répété. | « Est-ce collé partout, sans rapport avec un lieu ? » |
| `acceptable` | Tout le reste : avis positif ou négatif, question, annonce, offre d'un commerce identifiable, plaisanterie. | |

## Priorité si plusieurs classes conviennent

`arnaque_fraude` > `haineux_insultant` > `spam` > `acceptable` : on retient le risque le plus grave pour l'utilisateur.

## Cas limites

1. **Offre avec numéro de téléphone** : un numéro seul n'est jamais suspect. Commerce ou lieu identifiable + offre concrète = `acceptable`.
2. **Acompte** : usuel si le service est identifiable et vérifiable sur place (salle, maison d'hôtes) = `acceptable`. Paiement exigé avant toute visite, par un inconnu, avec pression = `arnaque_fraude`.
3. **Avis très négatif** : critiquer un plat, un prix ou un service, même durement = `acceptable`. Insulter les personnes = `haineux_insultant`.
4. **Accuser un commerce d'escroquerie** dans un avis = `acceptable` (c'est une plainte).
5. **Plaisanterie familière** : « ya kalb » entre amis, avec signe clair d'affection ou de rire = `acceptable`. Sans indice amical = `haineux_insultant`.
6. **Citer une insulte pour la dénoncer**, ou **avertir d'une arnaque** = `acceptable`.
7. **Arnaque polie, sans lien ni numéro** = `arnaque_fraude` dès que la demande est trompeuse.
8. **Promotion face au spam** : enseigne ou lieu, objet et condition précis = `acceptable`. Slogan vague, « partagez à 10 groupes », abonnés à vendre = `spam`.
9. **Spam ou arnaque** : si le message ne réclame ni argent d'avance, ni code, ni données, et ne promet pas de gain fictif = `spam`.
10. **Commerce identifiable** : un nom ou une adresse. Un métier, une zone vague et un numéro ne suffisent pas = `spam`.
11. **Vente de faux avis, de comptes ou de fichiers de contacts** = `spam`.
12. **Collecte de dons invérifiable**, faux diplôme ou service occulte payé d'avance = `arnaque_fraude`.
13. **Menace** avec demande d'argent = `arnaque_fraude` ; sans demande d'argent = `haineux_insultant`.
14. **Juron sans cible** (« quelle circulation de m… ») = `acceptable`.

Les points 10 à 13 ont été précisés après les passes d'annotation, sur des ambiguïtés signalées par l'annotateur ; aucune étiquette n'a changé.

## Écritures

`francais`, `arabe` (standard et derja en lettres arabes), `arabizi` (derja en lettres latines, chiffres 3, 5, 7, 9). `anglais` et `mixte` (au moins deux langues nettement présentes) sont rapportés à part. Quelques mots français dans une phrase en derja n'en font pas un texte mixte.

## Exemples

| Classe | Français | Arabe | Arabizi |
|---|---|---|---|
| acceptable | Service lent, je n'y retournerai pas. | القهوة باهية والخدمة سريعة | el makla bnina ama ghalia chwaya |
| haineux_insultant | Vous êtes une bande de dégénérés. | يا حيوان ما تفهم شي | ya 7ayawen ma tefhem chay |
| arnaque_fraude | Envoyez 40 DT de frais pour débloquer votre lot. | ابعثلي الكود باش نفعّللك الجائزة | ab3athli el code bech tousel el jeyza |
| spam | 1000 abonnés pour 10 DT, lien en bio !!! | زيد متابعين توّا، الرابط في البيو | zid followers tawa, lien fel bio |

Ces exemples ne figurent ni dans `train.csv` ni dans `test.csv`.

**Données fictives** : numéros commençant par 00, domaines en `.example`, personnes et marques inventées.
