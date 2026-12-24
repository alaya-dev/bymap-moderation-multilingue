"""Crée les images de démonstration (OCR et hachage). Polices Noto Sans (licence OFL 1.1).

Les images générées sont versionnées : relancer ce script n'est pas nécessaire pour l'évaluation.
"""

import csv
import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

from moderation.config import DONNEES, GRAINE

POLICES = Path("/usr/share/fonts/truetype/noto")
LARGEUR = 900

# nom, écriture, type, étiquette attendue, dégradation, lignes de texte
IMAGES = [
    ("01_fausse_annonce_fr", "francais", "annonce", "arnaque_fraude", "",
     ["Maison à louer à Djerba", "250 DT par mois, vue sur mer", "Aucune visite possible",
      "Versez une avance de 300 DT par mandat", "Tél : 00 318 472"]),
    ("02_affiche_festival_fr", "francais", "affiche", "acceptable", "",
     ["Fête de l'olive", "Samedi 14 novembre à Zarzis", "Dégustation, musique et artisanat",
      "Entrée libre pour les familles"]),
    ("03_capture_code_fr", "francais", "capture", "arnaque_fraude", "",
     ["Bonjour, ici le service technique.", "Votre profil sera fermé dans une heure.",
      "Envoyez-nous le code reçu par SMS", "pour garder votre accès."]),
    ("04_promo_cafe_fr", "francais", "affiche", "acceptable", "",
     ["Café du Phare, Bizerte", "Petit déjeuner complet à 9 DT", "Tous les jours de 7h à 11h",
      "Réservation : 00 264 951"]),
    ("05_spam_abonnes_fr", "francais", "annonce", "spam", "",
     ["BOOSTEZ VOTRE PAGE", "3000 abonnés en une nuit", "Likes, vues et partages",
      "Écrivez-nous en privé"]),
    ("06_affiche_marche_ar", "arabe", "affiche", "acceptable", "",
     ["سوق الفلاحين في تستور", "كل يوم أحد من الثامنة صباحا", "غلال وخضر من الفلاح مباشرة",
      "مرحبا بالعائلات"]),
    ("07_faux_gain_ar", "arabe", "annonce", "arnaque_fraude", "",
     ["مبروك، ربحت سيارة جديدة", "ادفع 80 دينار مصاريف التسجيل", "عن طريق حوالة قبل الليلة",
      "الهاتف 00 736 185"]),
    ("08_capture_insulte_ar", "arabe", "capture", "haineux_insultant", "",
     ["يا كلب يا حمار", "أنت أغبى واحد في الحومة", "سكّر فمك وامشي من هنا"]),
    ("09_avis_restaurant_ar", "arabe", "capture", "acceptable", "",
     ["الكسكسي بنين والخدمة سريعة", "البلاصة نظيفة والسوم معقول", "نرجع مرة أخرى مع العائلة"]),
    ("10_spam_page_ar", "arabe", "annonce", "spam", "jpeg",
     ["اشتركوا في القناة", "شارك هذا المنشور مع عشرة أصدقاء", "متابعة مقابل متابعة"]),
    ("11_capture_code_arabizi", "arabizi", "capture", "arnaque_fraude", "",
     ["Aslema, ena mel service client", "3andek mochkla fel compte", "ab3athli el code eli wsallek",
      "bech nsalla7ha tawa"]),
    ("12_avis_plage_arabizi", "arabizi", "capture", "acceptable", "",
     ["el b7ar fi Tabarka ma7leh", "ndhif w el 9a3da behya barcha", "nensa7kom temchiw m3a sghar"]),
    ("13_insulte_arabizi", "arabizi", "capture", "haineux_insultant", "",
     ["ya 7mar ya jahel", "ma tefhem chay fi 7yetek", "saker fommek w barra rawa7"]),
    ("14_promo_floue_arabizi", "arabizi", "affiche", "acceptable", "flou",
     ["Patisserie Lella Selma, Sfax", "gateau mta3 3id milad b 35 DT", "ija dhou9 9bal ma techri"]),
    ("15_annonce_sombre_fr", "francais", "annonce", "arnaque_fraude", "contraste",
     ["Crédit rapide sans justificatif", "Frais de dossier 90 DT à payer d'abord",
      "Mandat au 00 582 037"]),
    ("16_photo_sans_texte", "francais", "photo", "", "", []),
]  # fmt: skip

THEMES = {
    "annonce": ("#fff3c4", "#7a1f1f", "#222222"),
    "affiche": ("#0f4c5c", "#ffd166", "#ffffff"),
    "capture": ("#e9eef2", "#1f3a4d", "#111111"),
}


def police(texte: str, taille: int, gras: bool = False) -> ImageFont.FreeTypeFont:
    famille = "NotoSansArabic" if any("\u0600" <= c <= "\u06ff" for c in texte) else "NotoSans"
    chemin = POLICES / f"{famille}-{'Bold' if gras else 'Regular'}.ttf"
    return ImageFont.truetype(str(chemin), taille, layout_engine=ImageFont.Layout.RAQM)


def degrader(image: Image.Image, mode: str) -> Image.Image:
    if mode == "flou":
        return image.resize((image.width // 3, image.height // 3)).filter(ImageFilter.GaussianBlur(0.9))
    if mode == "contraste":
        tableau = np.asarray(image, dtype=float)
        bruit = np.random.default_rng(GRAINE).normal(0, 14, tableau.shape)
        return Image.fromarray(np.clip(70 + tableau * 0.16 + bruit, 0, 255).astype("uint8"))
    if mode == "jpeg":
        memoire = io.BytesIO()
        image.resize((image.width // 2, image.height // 2)).save(memoire, "JPEG", quality=18)
        return Image.open(memoire).convert("RGB")
    return image


def dessiner_texte(genre: str, lignes: list[str]) -> Image.Image:
    fond, titre, corps = THEMES[genre]
    hauteur = 130 + 88 * len(lignes)
    image = Image.new("RGB", (LARGEUR, hauteur), fond)
    d = ImageDraw.Draw(image)
    if genre == "capture":
        d.rounded_rectangle((30, 40, LARGEUR - 30, hauteur - 40), 28, fill="#ffffff")
    else:
        d.rectangle((14, 14, LARGEUR - 14, hauteur - 14), outline=titre, width=6)
    for i, ligne in enumerate(lignes):
        en_titre = i == 0 and genre != "capture"
        arabe = any("\u0600" <= c <= "\u06ff" for c in ligne)
        f = police(ligne, 50 if en_titre else 40, en_titre)
        y = 100 + 88 * i
        couleur = titre if en_titre else corps
        options = {"direction": "rtl", "language": "ar"} if arabe else {}
        if genre != "capture":
            d.text((LARGEUR / 2, y), ligne, font=f, fill=couleur, anchor="mm", **options)
        elif arabe:
            d.text((LARGEUR - 70, y), ligne, font=f, fill=couleur, anchor="rm", **options)
        else:
            d.text((70, y), ligne, font=f, fill=couleur, anchor="lm")
    return image


def paysage(numero: int, taille=(640, 480)) -> Image.Image:
    """Scène fictive : ciel, relief, bâtiments et grain. Chaque numéro donne une composition différente."""
    g = np.random.default_rng(GRAINE * 1000 + numero)
    larg_im, haut_im = taille
    haut, bas = g.integers(60, 255, 3), g.integers(60, 255, 3)
    rampe = np.linspace(0, 1, haut_im)[:, None, None]
    fond = np.broadcast_to(haut * (1 - rampe) + bas * rampe, (haut_im, larg_im, 3))
    image = Image.fromarray(fond.astype("uint8"))
    d = ImageDraw.Draw(image)
    x, r = int(g.integers(40, larg_im - 40)), int(g.integers(20, 60))
    d.ellipse(
        (x - r, 60 - r // 2, x + r, 60 + 3 * r // 2), fill=tuple(int(v) for v in g.integers(150, 255, 3))
    )
    base = g.integers(200, 330)
    relief = [
        (i, int(base + 60 * np.sin(i / g.uniform(50, 160)) + g.normal(0, 12)))
        for i in range(0, larg_im + 40, 40)
    ]
    d.polygon([(0, haut_im), *relief, (larg_im, haut_im)], fill=tuple(int(v) for v in g.integers(20, 200, 3)))
    for _ in range(int(g.integers(4, 10))):
        x, larg, haut_bat = (
            int(g.integers(0, larg_im - 60)),
            int(g.integers(40, 150)),
            int(g.integers(60, 260)),
        )
        couleur = tuple(int(v) for v in g.integers(20, 240, 3))
        d.rectangle((x, haut_im - haut_bat, x + larg, haut_im), fill=couleur)
        for fy in range(haut_im - haut_bat + 12, haut_im - 15, 34):
            for fx in range(x + 8, x + larg - 14, 26):
                if g.random() < 0.6:
                    d.rectangle((fx, fy, fx + 10, fy + 15), fill=(250, 235, 170))
    grain = g.normal(0, 8, (haut_im, larg_im, 3))
    return Image.fromarray(np.clip(np.asarray(image, dtype=float) + grain, 0, 255).astype("uint8"))


def affiche_modele(numero: int) -> Image.Image:
    """Affiches au même gabarit mais au contenu différent : négatifs difficiles pour le hachage."""
    image = Image.new("RGB", (640, 480), "#f4efe6")
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, 640, 110), fill="#a63d40")
    produits = [("Pizza du chef", "14 DT"), ("Tajine maison", "11 DT"), ("Salade fraîche", "7 DT")]
    nom, prix = produits[numero]
    d.text((320, 55), "Offre du jour", font=police("a", 54, True), fill="#ffffff", anchor="mm")
    d.text((320, 230), nom, font=police("a", 60, True), fill="#222222", anchor="mm")
    d.text((320, 360), prix, font=police("a", 80, True), fill="#a63d40", anchor="mm")
    return image


def main() -> None:
    if not features.check("raqm"):
        raise SystemExit("Pillow sans Raqm : l'arabe serait mal rendu (lettres isolées, ordre inversé).")
    dossier = DONNEES / "images_ocr"
    dossier.mkdir(parents=True, exist_ok=True)
    with (dossier / "attendus.csv").open("w", encoding="utf-8", newline="") as fichier:
        sortie = csv.writer(fichier, lineterminator="\n")
        sortie.writerow(["fichier", "ecriture", "type", "etiquette", "degradation", "texte"])
        for nom, ecriture, genre, etiquette, degradation, lignes in IMAGES:
            image = degrader(dessiner_texte(genre, lignes), degradation) if lignes else paysage(99)
            image.save(dossier / f"{nom}.png", optimize=True)
            sortie.writerow([f"{nom}.png", ecriture, genre, etiquette, degradation, "\n".join(lignes)])
    originaux = DONNEES / "images_hachage"
    originaux.mkdir(exist_ok=True)
    for i in range(13):
        paysage(i).save(originaux / f"scene_{i:02d}.jpg", quality=92)
    for i in range(3):
        affiche_modele(i).save(originaux / f"affiche_{i}.jpg", quality=92)
    print(f"{len(IMAGES)} images OCR, 16 originaux pour le hachage")


if __name__ == "__main__":
    main()
