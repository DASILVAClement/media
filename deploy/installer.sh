#!/usr/bin/env bash
# Installe Media sur le serveur : service de l'API, puis media.clementdasilva.fr derrière oauth2-proxy (DASILVAClement seul).
# Repris de celui de Daily. À lancer en root, depuis le clone :
#   sudo bash deploy/installer.sh
# Relançable sans risque : chaque étape vérifie ce qui est déjà en place.
#
# Prérequis (Clément) :
#   1. l'enregistrement A media.clementdasilva.fr → 141.94.52.208 dans la zone OVH ;
#   2. une application OAuth GitHub (compte DASILVAClement → Settings → Developer settings → OAuth Apps), adresse de retour
#      https://media.clementdasilva.fr/oauth2/callback, dont l'identifiant et le secret sont dans /etc/oauth2-proxy/media.env :
#        OAUTH2_PROXY_CLIENT_ID=...
#        OAUTH2_PROXY_CLIENT_SECRET=...
set -euo pipefail

DOMAINE=media.clementdasilva.fr
ICI=$(cd "$(dirname "$0")" && pwd)
RACINE=$(dirname "$ICI")
ENV=/etc/oauth2-proxy/media.env
JOURNAL=/var/log/oauth2-proxy/media.log

etape() { printf '\n== %s\n' "$1"; }
[ "$(id -u)" -eq 0 ] || { echo "À lancer avec sudo."; exit 1; }

etape "Vérifications"
IP=$(curl -fsS -4 --max-time 10 https://ifconfig.me)
DNS=$(dig +short "$DOMAINE" A | tail -1)
[ "$DNS" = "$IP" ] || { echo "Le DNS de $DOMAINE donne « $DNS », le serveur est $IP : créer l'enregistrement A d'abord."; exit 1; }
grep -q '^OAUTH2_PROXY_CLIENT_ID=.\+' "$ENV" 2>/dev/null && grep -q '^OAUTH2_PROXY_CLIENT_SECRET=.\+' "$ENV" \
  || { echo "Il manque l'identifiant ou le secret de l'application GitHub dans $ENV."; exit 1; }
[ -x /usr/local/bin/oauth2-proxy ] || { echo "oauth2-proxy absent (installé par le QG)."; exit 1; }
[ -d "$RACINE/app/dist" ] || { echo "L'app n'est pas compilée : cd app && npm ci && npm run build (en clement)."; exit 1; }
[ -x "$RACINE/venv/bin/python" ] || { echo "Le venv manque : python3 -m venv venv && venv/bin/pip install -r requirements.txt (en clement)."; exit 1; }
echo "DNS, secrets, oauth2-proxy, app et venv en place."

etape "Service de l'API"
install -m 644 "$ICI/media.service" /etc/systemd/system/media.service
systemctl daemon-reload
systemctl enable media >/dev/null
systemctl restart media
sleep 3
curl -fsS --max-time 5 http://127.0.0.1:8030/api/etat >/dev/null || { journalctl -u media -n 20 --no-pager; exit 1; }
echo "media tourne sur 127.0.0.1:8030."

etape "oauth2-proxy"
if ! grep -q '^OAUTH2_PROXY_COOKIE_SECRET=' "$ENV"; then
  echo "OAUTH2_PROXY_COOKIE_SECRET=$(openssl rand -base64 32 | tr -- '+/' '-_' | tr -d '=')" >> "$ENV"
fi
chown root:oauth2-proxy "$ENV"; chmod 640 "$ENV"
[ -f "$JOURNAL" ] || install -m 640 -o oauth2-proxy -g clement /dev/null "$JOURNAL"
install -m 644 "$ICI/media.cfg" /etc/oauth2-proxy/media.cfg
install -m 644 "$ICI/oauth2-proxy-media.service" /etc/systemd/system/oauth2-proxy-media.service
install -m 644 "$ICI/oauth2-proxy-media.logrotate" /etc/logrotate.d/oauth2-proxy-media
systemctl daemon-reload
systemctl enable oauth2-proxy-media >/dev/null
systemctl restart oauth2-proxy-media
sleep 3
systemctl is-active --quiet oauth2-proxy-media || { tail -n 5 "$JOURNAL"; exit 1; }
echo "oauth2-proxy-media tourne."

etape "Certificat"
[ -d "/etc/letsencrypt/live/$DOMAINE" ] || certbot certonly --nginx -d "$DOMAINE" --non-interactive --agree-tos --keep-until-expiring
ls "/etc/letsencrypt/live/$DOMAINE/fullchain.pem"

etape "nginx"
install -m 644 "$ICI/media.nginx" /etc/nginx/sites-available/media
ln -sf /etc/nginx/sites-available/media /etc/nginx/sites-enabled/media
nginx -t
systemctl reload nginx
# Le rechargement est asynchrone : sans pause, le premier contrôle peut tomber sur les anciens processus de nginx.
sleep 2

etape "Contrôle de l'extérieur"
grep -q "server_name $DOMAINE;" <(nginx -T 2>/dev/null) || { echo "nginx ne charge pas le vhost $DOMAINE."; exit 1; }
code() { curl -s -o /dev/null -w '%{http_code}' --max-time 15 "$@" || true; }
R1=$(code "https://$DOMAINE/")
R2=$(code "https://$DOMAINE/api/etat")
R3=$(code "https://$DOMAINE/oauth2/sign_in")
R4=$(code "https://$DOMAINE/manifest.webmanifest")
echo "accueil sans session : $R1 (302 attendu, vers la connexion)"
echo "API sans session     : $R2 (401 attendu)"
echo "page de connexion    : $R3 (200 attendu)"
echo "manifeste            : $R4 (200 attendu)"
[ "$R1" = 302 ] && [ "$R2" = 401 ] && [ "$R3" = 200 ] && [ "$R4" = 200 ] \
  || { echo "Un contrôle a échoué : sudo systemctl stop oauth2-proxy-media ferme la porte le temps de regarder."; exit 1; }
echo
echo "Terminé. Ouvrir https://$DOMAINE dans Chrome sur l'iPhone (Safari échoue sur la connexion GitHub), se connecter"
echo "avec DASILVAClement, puis Partager → Sur l'écran d'accueil."
