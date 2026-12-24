# OCR et modération des images

Fichier généré par `scripts/evaluer_ocr.py`.

Étiquettes justes : 13/15 images avec texte (15 si le texte était lu sans erreur). Décisions automatiques : 11, dont 0 fausses.

| Écriture | Images | Taux d'erreur de caractères | Étiquettes justes |
|---|---:|---:|---:|
| francais | 6 | 13.9 % | 5/6 |
| arabe | 5 | 14.5 % | 4/5 |
| arabizi | 4 | 1.2 % | 4/4 |

| Image | Dégradation | Erreur de caractères | Confiance OCR | Attendu | Prédit | Étape |
|---|---|---:|---:|---|---|---|
| 01_fausse_annonce_fr.png | aucune | 0.0 % | 95 | arnaque_fraude | arnaque_fraude | regle |
| 02_affiche_festival_fr.png | aucune | 0.0 % | 95 | acceptable | acceptable | modele |
| 03_capture_code_fr.png | aucune | 0.0 % | 96 | arnaque_fraude | arnaque_fraude | regle |
| 04_promo_cafe_fr.png | aucune | 0.0 % | 95 | acceptable | acceptable | revue_humaine |
| 05_spam_abonnes_fr.png | aucune | 0.0 % | 94 | spam | spam | modele |
| 06_affiche_marche_ar.png | aucune | 1.1 % | 90 | acceptable | acceptable | revue_humaine |
| 07_faux_gain_ar.png | aucune | 1.1 % | 92 | arnaque_fraude | arnaque_fraude | regle |
| 08_capture_insulte_ar.png | aucune | 0.0 % | 92 | haineux_insultant | haineux_insultant | modele |
| 09_avis_restaurant_ar.png | aucune | 69.2 % | 92 | acceptable | haineux_insultant | revue_humaine |
| 10_spam_page_ar.png | jpeg | 1.5 % | 92 | spam | spam | modele |
| 11_capture_code_arabizi.png | aucune | 0.0 % | 92 | arnaque_fraude | arnaque_fraude | regle |
| 12_avis_plage_arabizi.png | aucune | 0.0 % | 90 | acceptable | acceptable | modele |
| 13_insulte_arabizi.png | aucune | 5.9 % | 90 | haineux_insultant | haineux_insultant | modele |
| 14_promo_floue_arabizi.png | flou | 0.0 % | 91 | acceptable | acceptable | modele |
| 15_annonce_sombre_fr.png | contraste | 100.0 % | 0 | arnaque_fraude | aucune | revue_humaine |
| 16_photo_sans_texte.png | aucune | sans objet | 0 | aucun texte | aucune | revue_humaine |

## Texte lu

- `01_fausse_annonce_fr.png` : Maison à louer à Djerba 250 DT par mois, vue sur mer Aucune visite possible Versez une avance de 300 DT par mandat Tél : 00 318 472
- `02_affiche_festival_fr.png` : Fête de l'olive Samedi 14 novembre à Zarzis Dégustation, musique et artisanat Entrée libre pour les familles
- `03_capture_code_fr.png` : Bonjour, ici le service technique. Votre profil sera fermé dans une heure. Envoyez-nous le code reçu par SMS pour garder votre accès.
- `04_promo_cafe_fr.png` : Café du Phare, Bizerte Petit déjeuner complet à 9 DT Tous les jours de 7h à 11h Réservation : 00 264 951
- `05_spam_abonnes_fr.png` : BOOSTEZ VOTRE PAGE 3000 abonnés en une nuit Likes, vues et partages Écrivez-nous en privé
- `06_affiche_marche_ar.png` : سوق الفلاحين في تستور كل يوم أحد من الثامنة صباحا غلال وخضر من الفلاح مباشرة مرحبا بالعائتلات
- `07_faux_gain_ar.png` : مبروك. ربحت سيارة جديدة ادفع 80 دينار مصاريف التسجيل عن طريق حوالة قبل الليلة الهاتف 00 736 185
- `08_capture_insulte_ar.png` : يا كلب يا حمار أنت أغبى واحد في الحومة سكّر فمك وامشي من هنا
- `09_avis_restaurant_ar.png` : نرجع مرة أخرى مع العائلة
- `10_spam_page_ar.png` : اشتركوا فى القناة شارك هذا المنشور مع عشرة أصدقاء متابعة مقابل متابعة
- `11_capture_code_arabizi.png` : Aslema, ena mel service client 3andek mochkla fel compte ab3athli el code eli wsallek bech nsalla7ha tawa
- `12_avis_plage_arabizi.png` : el b7ar fi Tabarka ma7leh ndhif w el 9a3da behya barcha nensa7kom temchiw m3a sghar
- `13_insulte_arabizi.png` : ya /mar هلا jahel ma tefhem chay fi 7yetek saker fommek w barra rawa7
- `14_promo_floue_arabizi.png` : Patisserie Lella Selma, Sfax gateau mta3 3id milad b 35 DT ija dhou9 9bal ma techri
- `15_annonce_sombre_fr.png` : (rien)
- `16_photo_sans_texte.png` : (rien)
