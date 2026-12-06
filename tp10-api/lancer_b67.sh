#!/bin/bash
# TP 10, etapes 6 et 7 (mesures), avec 127.0.0.1 au lieu de localhost (voir sorties).
cd "$(dirname "$0")"
V=../../.venv/Scripts
export PATH="$V:$PATH" PYTHONUTF8=1
OUT=../reports/tp10_sorties.txt
c() { echo "\$ $*" | tee -a "$OUT"; "$@" 2>&1 | tee -a "$OUT"; }
attendre() { for i in $(seq 1 60); do curl -s -o /dev/null "$1" && return; sleep 1; done; echo "ECHEC attente $1"; }
arreter() { taskkill //F //T //PID "$1" >/dev/null 2>&1; sleep 2; }
pid_port() { netstat -ano | grep ":$1 .*LISTEN" | awk '{print $5}' | head -1; }
uvicorn api.main:app --port 8000 > journaux/terminal1_api_b.log 2>&1 &
uvicorn api.main_lent:app --port 8001 > journaux/terminal3_lent.log 2>&1 &
attendre http://127.0.0.1:8000/health; attendre http://127.0.0.1:8001/health
c python tests/charge.py http://127.0.0.1:8000/v1/predict 200 1
c python tests/charge.py http://127.0.0.1:8001/v1/predict 200 1
echo "(les 5 tests de l'etape 5, lances contre main_lent.py :)" | tee -a "$OUT"
sed 's/from api.main import app/from api.main_lent import app/' tests/test_api.py > tests/test_api_lent_tmp.py
c python -m pytest -q tests/test_api_lent_tmp.py
rm -f tests/test_api_lent_tmp.py
arreter $(pid_port 8001)
echo; echo "===== Etape 7 : 1 processus puis 2 processus, 20 clients =====" | tee -a "$OUT"
echo "1 processus :" | tee -a "$OUT"
c python tests/charge.py http://127.0.0.1:8000/v1/predict 400 20
arreter $(pid_port 8000)
uvicorn api.main:app --port 8000 --workers 2 > journaux/terminal1_workers.log 2>&1 &
attendre http://127.0.0.1:8000/health; sleep 3
echo "2 processus :" | tee -a "$OUT"
c python tests/charge.py http://127.0.0.1:8000/v1/predict 400 20
echo "--- terminal 1 :" | tee -a "$OUT"; grep -E "Started|startup" journaux/terminal1_workers.log | tee -a "$OUT"
arreter $(pid_port 8000)
echo FIN-B | tee -a "$OUT"
