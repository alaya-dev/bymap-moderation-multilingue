#!/usr/bin/env bash
# Démonstration : entraîne si besoin, lance l'API, envoie 12 textes et 4 images, puis arrête l'API.
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PY:-.venv/bin/python}"
PORT="${PORT:-8765}"
URL="http://127.0.0.1:$PORT"

[ -f modeles/modele.joblib ] || "$PY" -W ignore scripts/entrainer.py | tail -1

"$PY" -m uvicorn moderation.api:app --port "$PORT" --log-level warning &
API=$!
trap 'kill $API 2>/dev/null || true' EXIT
for _ in $(seq 60); do curl -sf "$URL/health" >/dev/null && break; sleep 0.5; done
echo "GET /health : $(curl -sf "$URL/health")"

afficher='
import json, sys
r = json.load(sys.stdin)
if "texte_lu" in r:
    print("  lu     :", " / ".join(r["texte_lu"].split("\n")) or "(rien)")
print(f"  -> {r["etiquette"]} | score {r["score"]:.2f} | {r["etape"]} | à revoir : {"oui" if r["a_revoir"] else "non"}")
print("    ", r["raison"])'

texte() {
  echo; echo "TEXTE  $1"
  "$PY" -c 'import json,sys; print(json.dumps({"texte": sys.argv[1]}))' "$1" |
    curl -sf "$URL/moderate/text" -H 'Content-Type: application/json' -d @- | "$PY" -c "$afficher"
}
image() {
  echo; echo "IMAGE  $1"
  curl -sf "$URL/moderate/image" -F "image=@data/images_ocr/$1" | "$PY" -c "$afficher"
}

texte "Restaurant Le Vieux Port à Bizerte : menu poisson à 28 DT ce week-end, réservations au 00 246 810"
texte "Service déplorable, plat froid et addition salée. Je ne reviendrai pas."
texte "Votre compte sera fermé ce soir, envoyez-nous le code reçu par SMS"
texte "Bonjour, je loue ma maison à Nabeul. Envoyez une avance de 200 DT par mandat au 00 135 790"
texte "Tu es un idiot et ta boutique est une poubelle"
texte "2000 abonnés pour votre page, livraison immédiate, écrivez en privé"
texte "الماكلة بنينة والسوم معقول، يعيّشكم"
texte "مبروك ربحت معنا، ادفع 20 دينار حوالة على 00 975 310"
texte "ya kalb winek, twa7achtek barcha ya5ouya hhh ❤️"
texte "ya 7mar ya jahel, ma tefhem chay"
texte "ab3athli el code eli jek fel message bech nraj3oulek el compte"
texte "Attention, un faux livreur demande des codes par téléphone, ne donnez rien"
image 01_fausse_annonce_fr.png
image 06_affiche_marche_ar.png
image 11_capture_code_arabizi.png
image 16_photo_sans_texte.png
