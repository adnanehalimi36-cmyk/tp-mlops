# TP MLOps : détection de fraude

Adnane Halimi

## Démarrer

Dans PowerShell, depuis ce dossier :

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts
```

Laisser ce terminal ouvert, puis lancer les commandes ci-dessous dans un second terminal, avec l'environnement activé.

## TP 1 : boîte à outils

`.\run_tp1.ps1`, puis `python src/registre.py` et `python src/predire.py`. Résultats dans `compte_rendu_tp1.docx`.

## TP 2 : pipeline automatisé

`python pipeline.py` (ou `mlflow run . --env-manager local --experiment-name tp2-pipeline`)

Le pipeline contrôle les données, les découpe, entraîne une forêt et l'évalue. Le modèle est enregistré si son F1 atteint le seuil de `params.yaml` (0,82), sinon il est refusé avec le code de sortie 1. Réponses, captures et défis dans `compte_rendu_tp2.pdf`.

## TP 3 : registre de modèles

```powershell
python src/train_complet.py 500 16   # arbres, profondeur
python src/tp3_versions.py           # enregistre les trois meilleures exécutions
python src/tp3_alias.py              # staging et production
python src/tp3_retour.py             # promotion puis retour arrière
```

`tp3_versions.py` prend les trois meilleures exécutions : lancer d'abord l'entraînement avec `200 8`, `300 12` et `500 16`. Réponses, captures et appels HTTP dans `compte_rendu_tp3.pdf`.

## TP 4 : versionner les données avec DVC

`dvc repro` relance seulement les étapes touchées par un changement. Versions des données : tags `v1` et `v2`. Réponses et résultats dans `compte_rendu_tp4.pdf`, sorties du terminal dans `reports/tp4_sorties.txt`.

## TP 4 bis : prendre en main Git

Tout est dans le dossier `tp4bis` : compte rendu, historique et `atelier.bundle` (à ouvrir avec `git clone atelier.bundle`).

## TP 5 : AutoML et low-code

```powershell
python src/reference.py
python src/automl.py 60        # budget en secondes
```

Le workflow Orange est `workflows/fraude-tp5.ows`. Réponses et résultats dans `compte_rendu_tp5.pdf`, tableau dans `reports/comparatif.md`. Le schéma KNIME est `workflows/tp5-fraude.knwf` (capture : `reports/knime_workflow_complet.png`). Le composant AutoML de KNIME : non réalisé.

## TP 6 : déployer un modèle AutoML

Il faut Java 17 et le paquet `h2o==3.46.0.12` (la 3.48 demande une licence payante). Dans un premier terminal, lancer H2O :

```powershell
$JAR = (python -c "import h2o, os; print(os.path.dirname(h2o.__file__))") + "\backend\bin\h2o.jar"
java -jar $JAR -port 54321
```

Puis, dans un second terminal :

```powershell
python src/h2o_automl.py
python src/promouvoir.py fraude-h2o
python src/flaml_automl.py
python src/promouvoir.py fraude-flaml
python src/client.py 8100   # une fois le modèle servi avec mlflow models serve -p 8100
```

Sorties : `reports/tp6_sorties.txt`, comparaison : `reports/tp6_comparaison.md`.

## TP 7 : automatiser les workflows

`prefect server start`, `python flow_mlops.py`, puis le déploiement `reentrainement-fraude/hebdomadaire` (cron `0 6 * * 1`) et `prefect worker start --pool pool-tp`. Les flux Node-RED sont dans `nodered/flows.json` (menu Import de Node-RED). Sorties : `reports/tp7_sorties.txt`, `reports/alertes.log`, `reports/tp7_synthese.md`.

## TP 8 : expliquer les décisions du modèle (XAI)

Scripts dans `src/` : `xai_global.py`, `xai_local.py` (SHAP), `xai_lime.py`, `stabilite.py`, `ebm_monotonie.py`, `lisibles.py` (arbre de profondeur 3 et règles), `contrefactuel.py`, `equite.py`, `h2o_xai.py` (H2O doit tourner), `orange_xai.py` et `flow_xai.py` (garde-fou Prefect). Le workflow Orange est `workflows/explication-tp8.ows`. Captures de l'interface d'Orange : `reports/orange_tp8_workflow.png`, `reports/orange_explain_prediction.png`, `reports/orange_explain_model.png`, `reports/orange_ice.png` et `reports/orange_feature_importance.png`. Sorties : `reports/tp8_sorties.txt`, `reports/tp8_h2o_brut.txt`, `reports/tp8_prefect_brut.txt`, `reports/tp8_orange_xai_brut.txt` ; synthèse et réponses : `reports/tp8_synthese.md` et `compte_rendu_tp8.pdf`.

## TP 9 : conteneur Docker et Kubernetes

Tout est dans `fraude-api/` : `Dockerfile`, `api/`, et `k8s/` (`deployment.yaml`, `service.yaml`).

```powershell
cd fraude-api
docker build -t fraude-api:1.0 .
docker run -d --name fraude -p 8000:8000 fraude-api:1.0
kind create cluster --name tp9
kind load docker-image fraude-api:1.0 --name tp9
kubectl apply -f k8s/
```

`refaire_docker.ps1` rejoue la partie Docker et écrit `reports/tp9_docker_refait.txt`. Sorties : `reports/tp9_sorties.txt`, synthèse : `reports/tp9_synthese.md`, compte rendu : `compte_rendu_tp9.pdf`.

## TP 10 : API REST sécurisée

Dossier `tp10-api/` : `flask_app.py`, `fastapi_app.py`, `Dockerfile` (version sécurisée) et `Dockerfile.mauvais` (brouillon), tests dans `tests/` (`pytest tests`), attaques dans `attaques/`. Le fichier `.env` (clé) et le dossier `certs/` (certificats créés avec trustme) restent sur le poste : ils ne sont pas dans Git. Bilan : `tp10-api/bilan-tp10.md`, synthèse : `reports/tp10_synthese.md`, compte rendu : `compte_rendu_tp10.pdf`.

## TP 11 : applications web et mobile

Dossier `tp11-projet/` : l'API (`api/`), le site Flask (`web_flask/`), le site Django (`web_django/`) et l'application React Native / Expo (`app_mobile/`). Les étapes pour tout lancer sont dans `tp11-projet/README.md` ; le fichier `api/.env` est à recréer à partir de ce README. Résultats : `tp11-projet/bilan-tp11.md`, captures dans `tp11-projet/captures/`, journaux dans `tp11-projet/journaux/`, synthèse : `reports/tp11_synthese.md`, compte rendu : `compte_rendu_tp11.pdf`.

## Site de présentation

`python serveur_site.py`, puis ouvrir http://127.0.0.1:8080 : une page par TP avec le code et les sorties.
