#!/bin/bash
# TP 10, parties A et B (etapes 2 a 7) : lance les serveurs, envoie les requetes, ecrit les sorties.
cd "$(dirname "$0")"
V=../../.venv/Scripts
export PATH="$V:$PATH" PYTHONUTF8=1
OUT=../reports/tp10_sorties.txt
mkdir -p journaux
: > "$OUT"
t() { echo; echo "===== $* =====" | tee -a "$OUT"; }
c() { echo "\$ $*" | tee -a "$OUT"; "$@" 2>&1 | tee -a "$OUT"; }
attendre() { for i in $(seq 1 60); do curl -s -o /dev/null -k "$1" && return; sleep 1; done; echo "ECHEC attente $1"; }
arreter() { taskkill //F //T //PID "$1" >/dev/null 2>&1; sleep 2; }
pid_port() { netstat -ano | grep ":$1 .*LISTEN" | awk '{print $5}' | head -1; }

t "Etape 2 : Flask (port 5000) et FastAPI (port 8000)"
flask --app flask_app run --port 5000 > journaux/terminal1_flask.log 2>&1 &
uvicorn fastapi_app:app --port 8000 > journaux/terminal2_fastapi.log 2>&1 &
attendre http://localhost:5000/health; attendre http://localhost:8000/health
c python appel.py POST http://localhost:5000/predict
c python appel.py POST http://localhost:5000/predict montant=abc
c python appel.py POST http://localhost:8000/predict
c python appel.py POST http://localhost:8000/predict montant=abc
echo "--- terminal 1 (Flask) :" | tee -a "$OUT"; grep -v ajax-api journaux/terminal1_flask.log | head -8 | tee -a "$OUT"
arreter $(pid_port 5000); arreter $(pid_port 8000)

t "Etape 4 : lancer l'API et lire ses reponses"
uvicorn api.main:app --port 8000 > journaux/terminal1_api.log 2>&1 &
attendre http://localhost:8000/health
c curl.exe -sv http://localhost:8000/health
c python appel.py GET http://localhost:8000/health
c python appel.py GET http://localhost:8000/v1/model-info
c python appel.py POST http://localhost:8000/v1/predict
c python appel.py POST http://localhost:8000/v1/predict montant=-5
c python appel.py POST http://localhost:8000/v1/predict pays=MA
c python appel.py GET http://localhost:8000/v1/predict
c python appel.py POST http://localhost:8000/predict
c python appel.py POST http://localhost:8000/v1/predict montant=0
echo "--- terminal 1 :" | tee -a "$OUT"; grep -E "prediction|HTTP/1.1" journaux/terminal1_api.log | tee -a "$OUT"

t "Etape 5 : tests automatiques"
c python -m pytest -q

t "Etape 6 : modele charge une fois / recharge a chaque requete"
uvicorn api.main_lent:app --port 8001 > journaux/terminal3_lent.log 2>&1 &
attendre http://localhost:8001/health
c python tests/charge.py http://localhost:8000/v1/predict 200 1
c python tests/charge.py http://localhost:8001/v1/predict 200 1
echo "(les 5 tests avec main_lent :)" | tee -a "$OUT"
sed 's/from api.main import app/from api.main_lent import app/' tests/test_api.py > tests/test_api_lent_tmp.py
c python -m pytest -q tests/test_api_lent_tmp.py
rm -f tests/test_api_lent_tmp.py
arreter $(pid_port 8001)

t "Etape 7 : 1 processus puis 2 processus, 20 clients"
echo "1 processus :" | tee -a "$OUT"
c python tests/charge.py http://localhost:8000/v1/predict 400 20
arreter $(pid_port 8000)
uvicorn api.main:app --port 8000 --workers 2 > journaux/terminal1_workers.log 2>&1 &
attendre http://localhost:8000/health; sleep 3
echo "2 processus :" | tee -a "$OUT"
c python tests/charge.py http://localhost:8000/v1/predict 400 20
echo "--- terminal 1 :" | tee -a "$OUT"; grep -E "Started|startup" journaux/terminal1_workers.log | tee -a "$OUT"
arreter $(pid_port 8000)
echo FIN-AB | tee -a "$OUT"
