#!/bin/bash
# TP 10, etapes 11 et 15 (Docker).
cd "$(dirname "$0")"
V=../../.venv/Scripts
export PATH="$V:$PATH" PYTHONUTF8=1 MSYS_NO_PATHCONV=1
OUT=../reports/tp10_sorties.txt
t() { echo; echo "===== $* =====" | tee -a "$OUT"; }
c() { echo "\$ $*" | tee -a "$OUT"; "$@" 2>&1 | tee -a "$OUT"; }
libre() { echo "(disque C: libre : $(powershell -c "'{0:N2}' -f ((Get-PSDrive C).Free/1GB)") Go)" | tee -a "$OUT"; }
CLE=$(cut -d= -f2- .env)

t "Etape 11 : pratique 3, secrets (code et image Docker)"
c grep -n "CLE_API =" api/brouillon.py api/main_securisee.py
libre
construire() {   # reessaie si pip est coupe par la connexion
  for essai in 1 2 3; do
    echo "\$ docker build $* (essai $essai)" | tee -a "$OUT"
    docker build --progress=plain "$@" > journaux/build.log 2>&1 && { grep -iE "warning|SecretsUsed|^ - |naming to" journaux/build.log | tee -a "$OUT"; return 0; }
    tail -3 journaux/build.log | tee -a "$OUT"
  done
  return 1
}
construire -f Dockerfile.mauvais -t fraude-api:mauvais . || { echo "ECHEC build mauvais" | tee -a "$OUT"; exit 1; }
docker build -f Dockerfile.mauvais -t fraude-api:mauvais . 2>&1 | grep -iA3 "warning" | tee -a "$OUT"
libre
construire -t fraude-api:securisee . || { echo "ECHEC build securisee" | tee -a "$OUT"; exit 1; }
libre
echo "\$ docker history --no-trunc fraude-api:mauvais | Select-String API_KEY" | tee -a "$OUT"
docker history --no-trunc fraude-api:mauvais | grep API_KEY | sed 's/  */ /g' | tee -a "$OUT"
c docker run --rm fraude-api:mauvais printenv API_KEY
echo "\$ docker history --no-trunc fraude-api:securisee | Select-String API_KEY" | tee -a "$OUT"
echo "(lignes trouvees : $(docker history --no-trunc fraude-api:securisee | grep -c API_KEY))" | tee -a "$OUT"
echo "\$ docker run --rm fraude-api:securisee printenv API_KEY" | tee -a "$OUT"
docker run --rm fraude-api:securisee printenv API_KEY 2>&1 | tee -a "$OUT"; echo "(code de sortie ${PIPESTATUS[0]} : aucune cle)" | tee -a "$OUT"
c docker images fraude-api

t "Etape 15 : pratique 7, conteneur sans privileges"
docker rm -f mauvais securisee >/dev/null 2>&1
c docker run -d --name mauvais -p 8081:8000 fraude-api:mauvais
c docker run -d --name securisee -p 8082:8000 --env-file .env fraude-api:securisee
for i in $(seq 1 60); do curl -s -o /dev/null http://127.0.0.1:8082/health && break; sleep 2; done
echo "\$ python appel.py POST http://127.0.0.1:8082/v1/predict --cle \$CLE" | tee -a "$OUT"; python appel.py POST http://127.0.0.1:8082/v1/predict --cle "$CLE" 2>&1 | tee -a "$OUT"
c docker exec mauvais whoami
c docker exec mauvais touch models/modele_pirate.pkl
c docker exec mauvais ls -l models
c docker exec securisee whoami
c docker exec securisee touch models/modele_pirate.pkl
c docker exec securisee ls -l models
echo FIN-DOCKER | tee -a "$OUT"
