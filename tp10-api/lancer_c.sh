#!/bin/bash
# TP 10, partie C sans Docker (etapes 8, 9, 10, 12, 13, 14, 16). Adresse 127.0.0.1 (voir etape 6).
cd "$(dirname "$0")"
V=../../.venv/Scripts
export PATH="$V:$PATH" PYTHONUTF8=1
OUT=../reports/tp10_sorties.txt
t() { echo; echo "===== $* =====" | tee -a "$OUT"; }
c() { echo "\$ $*" | tee -a "$OUT"; "$@" 2>&1 | tee -a "$OUT"; }
attendre() { for i in $(seq 1 90); do curl -s -k -o /dev/null "$1" && return; sleep 1; done; echo "ECHEC attente $1"; }
arreter() { [ -n "$1" ] && taskkill //F //T //PID "$1" >/dev/null 2>&1; sleep 2; }
pid_port() { netstat -ano | grep ":$1 .*LISTEN" | awk '{print $5}' | head -1; }
masquer() { sed "s/$CLE/<CLE>/g"; }   # la vraie cle n'est jamais ecrite dans les sorties

t "Etape 8 : preparer le terrain"
python -c "import secrets; open('.env', 'w').write('API_KEY=' + secrets.token_urlsafe(32))"
CLE=$(cut -d= -f2- .env)
echo "\$ Get-Content .env" | tee -a "$OUT"; echo "API_KEY=<43 caracteres aleatoires, longueur ${#CLE}, non recopiee ici>" | tee -a "$OUT"
mkdir -p certs
c python -m trustme -d certs
uvicorn api.brouillon:app --port 8001 > journaux/terminal1_brouillon.log 2>&1 &
uvicorn api.main_securisee:app --port 8443 --env-file .env --ssl-certfile certs/server.pem --ssl-keyfile certs/server.key > journaux/terminal2_securisee.log 2>&1 &
attendre http://127.0.0.1:8001/docs; attendre https://127.0.0.1:8443/health
echo "--- terminal 2 :" | tee -a "$OUT"; head -6 journaux/terminal2_securisee.log | tee -a "$OUT"
c python appel.py GET https://127.0.0.1:8443/health
echo "\$ python appel.py POST https://127.0.0.1:8443/v1/predict --cle \$CLE" | tee -a "$OUT"; python appel.py POST https://127.0.0.1:8443/v1/predict --cle "$CLE" 2>&1 | tee -a "$OUT"
c python appel.py POST http://127.0.0.1:8001/v1/predict --cle admin

t "Etape 9 : pratique 1, HTTPS (espion)"
python -u attaques/espion.py 9001 8001 > journaux/terminal4_espion_http.log 2>&1 &
sleep 3
c python appel.py POST http://127.0.0.1:9001/v1/predict --cle admin
sleep 1; echo "--- terminal 4 (espion devant le brouillon) :" | tee -a "$OUT"; cat journaux/terminal4_espion_http.log | tee -a "$OUT"
arreter $(pid_port 9001)
python -u attaques/espion.py 9443 8443 > journaux/terminal4_espion_https.log 2>&1 &
sleep 3
echo "\$ python appel.py POST https://127.0.0.1:9443/v1/predict --cle \$CLE" | tee -a "$OUT"; python appel.py POST https://127.0.0.1:9443/v1/predict --cle "$CLE" 2>&1 | tee -a "$OUT"
sleep 1; echo "--- terminal 4 (espion devant la version securisee) :" | tee -a "$OUT"; masquer < journaux/terminal4_espion_https.log | tee -a "$OUT"
arreter $(pid_port 9443)

t "Etape 10 : pratique 2, cle d'API (dictionnaire)"
c python attaques/deviner_cle.py http://127.0.0.1:8001/v1/predict
c python attaques/deviner_cle.py https://127.0.0.1:8443/v1/predict

t "Etape 12 : pratique 4, validation (entrees piegees)"
c python attaques/entrees_piegees.py http://127.0.0.1:8001/v1/predict admin
echo "\$ python attaques/entrees_piegees.py https://127.0.0.1:8443/v1/predict \$CLE" | tee -a "$OUT"; python attaques/entrees_piegees.py https://127.0.0.1:8443/v1/predict "$CLE" 2>&1 | tee -a "$OUT"

t "Etape 13 : pratique 5, limite de debit (100 requetes)"
c python attaques/inonder.py http://127.0.0.1:8001/v1/predict admin 100
echo "\$ python attaques/inonder.py https://127.0.0.1:8443/v1/predict \$CLE 100" | tee -a "$OUT"; python attaques/inonder.py https://127.0.0.1:8443/v1/predict "$CLE" 100 2>&1 | tee -a "$OUT"
echo "\$ python appel.py POST https://127.0.0.1:8443/v1/predict --cle \$CLE" | tee -a "$OUT"; python appel.py POST https://127.0.0.1:8443/v1/predict --cle "$CLE" 2>&1 | tee -a "$OUT"

t "Etape 14 : pratique 6, erreurs discretes (montant = abc)"
c python attaques/provoquer_erreur.py http://127.0.0.1:8001/v1/predict admin
echo "\$ python attaques/provoquer_erreur.py https://127.0.0.1:8443/v1/predict \$CLE" | tee -a "$OUT"; python attaques/provoquer_erreur.py https://127.0.0.1:8443/v1/predict "$CLE" 2>&1 | tee -a "$OUT"
echo "\$ (Get-Content api\\brouillon.py) -replace 'debug=True', 'debug=False' | Set-Content -Encoding ascii api\\brouillon.py" | tee -a "$OUT"
sed -i 's/debug=True/debug=False/' api/brouillon.py
arreter $(pid_port 8001)
uvicorn api.brouillon:app --port 8001 >> journaux/terminal1_brouillon.log 2>&1 &
attendre http://127.0.0.1:8001/docs
c python attaques/provoquer_erreur.py http://127.0.0.1:8001/v1/predict admin

t "Etape 16 : pratique 8, journal"
echo "--- terminal 1 (brouillon), extrait :" | tee -a "$OUT"
grep -E "cle=|POST /v1/predict" journaux/terminal1_brouillon.log | head -4 | tee -a "$OUT"
echo "--- terminal 2 (version securisee), extrait :" | tee -a "$OUT"
grep -m2 "prediction id=" journaux/terminal2_securisee.log | tee -a "$OUT"
for code in 401 422 429; do grep -m1 "\" $code " journaux/terminal2_securisee.log | tee -a "$OUT"; done
echo "--- nombre de lignes par code dans le journal securise :" | tee -a "$OUT"
for code in 200 401 422 429; do echo "  $code : $(grep -c "\" $code " journaux/terminal2_securisee.log)" | tee -a "$OUT"; done
echo "--- la cle apparait-elle dans le journal securise ? $(grep -c "$CLE" journaux/terminal2_securisee.log) fois" | tee -a "$OUT"
echo "FIN-C (les serveurs 8001 et 8443 restent lances)" | tee -a "$OUT"
