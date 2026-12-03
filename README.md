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

## TP 4 : données et pipeline avec DVC

`dvc repro`

| Changement | Étapes relancées | F1 test |
|---|---|---|
| Première exécution | les trois | 0,8636 |
| Aucun | aucune | 0,8636 |
| Profondeur 12 → 6 | entraînement et évaluation | 0,8306 |
| Retour à 12 | aucune, résultats repris du cache | 0,8636 |

Une version du jeu réduite à 3 000 lignes a été enregistrée, puis la version de 5 000 lignes a été restaurée à l'identique avec `dvc checkout`.

## TP 5 : AutoML avec Optuna

`python src/tp5_automl.py 40`

Optuna choisit le type de modèle et ses réglages en 40 essais (155 s). Le détail est dans `reports/tp5_essais.csv`.

| Modèle | F1 validation croisée | F1 test |
|---|---|---|
| Référence (logistique) | non mesuré | 0,7407 |
| Meilleur essai (boosting) | 0,8279 | 0,8390 |

Optuna bat nettement la référence, mais la forêt du TP 2 fait mieux sur le test (0,8636). Le test ne contient que 134 fraudes : quelques transactions suffisent à changer le classement. Choisir la forêt pour cette raison reviendrait à sélectionner le modèle sur le jeu de test.
