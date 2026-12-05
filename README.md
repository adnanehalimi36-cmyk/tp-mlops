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

Le workflow Orange est `workflows/fraude-tp5.ows`. Réponses et résultats dans `compte_rendu_tp5.pdf`, tableau dans `reports/comparatif.md`. Le schéma KNIME est `workflows/tp5-fraude.knwf`. Le composant AutoML de KNIME reste à faire.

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
