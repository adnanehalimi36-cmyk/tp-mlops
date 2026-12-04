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

`python src/tp2_pipeline.py`

Le pipeline contrôle les données, entraîne une forêt, l'évalue, puis accepte ou refuse le modèle.

| Cas testé | Décision | Code de sortie |
|---|---|---|
| Données normales | accepté, F1 0,8636 | 0 |
| 15 lignes abîmées | données refusées avant l'entraînement | 1 |
| F1 minimal fixé à 0,95 | modèle refusé | 1 |

## TP 3 : registre de modèles

```powershell
python src/tp3_registre.py entrainer foret   # ou logistique, boosting
python src/tp3_registre.py promouvoir
python src/tp3_registre.py revenir
python src/tp3_registre.py predire
```

Un candidat passe en production seulement si son F1 en validation croisée dépasse celui du modèle en place.

| Version | Modèle | F1 validation croisée | F1 test |
|---|---|---|---|
| 1 | logistique | 0,7399 | 0,7407 |
| 2 | forêt | 0,7940 | 0,8636 |
| 3 (production) | boosting | 0,8061 | 0,8390 |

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
