"""TP 5 - recherche automatique du modele et de ses reglages avec Optuna.

python src/tp5_automl.py [nombre_d_essais]
La recherche n'utilise que le train ; le test sert une seule fois, a la fin.
"""
import sys
import time

import mlflow
import optuna
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import commun

ESSAIS = int(sys.argv[1]) if len(sys.argv) > 1 else 40


def construire(t):
    """Construit un modele a partir d'un essai Optuna (ou des meilleurs reglages)."""
    famille = t.suggest_categorical('famille', ['logistique', 'foret', 'boosting'])
    if famille == 'logistique':
        return make_pipeline(StandardScaler(),
                             LogisticRegression(C=t.suggest_float('C', 1e-2, 1e2, log=True)))
    if famille == 'foret':
        return RandomForestClassifier(n_estimators=t.suggest_int('arbres', 50, 300, step=50),
                                      max_depth=t.suggest_int('profondeur', 4, 20),
                                      random_state=42, n_jobs=-1)
    return HistGradientBoostingClassifier(
        learning_rate=t.suggest_float('pas', 0.02, 0.3, log=True),
        max_leaf_nodes=t.suggest_int('feuilles', 4, 48),
        l2_regularization=t.suggest_float('l2', 1e-3, 10, log=True), random_state=42)


Xtr, Xte, ytr, yte = commun.decouper(commun.charger())
reference = LogisticRegression(max_iter=1000).fit(Xtr, ytr)
f1_reference = commun.mesurer(reference, Xte, yte)['f1']

optuna.logging.set_verbosity(optuna.logging.WARNING)
etude = optuna.create_study(direction='maximize', sampler=optuna.samplers.TPESampler(seed=42))
debut = time.perf_counter()
etude.optimize(lambda t: cross_val_score(construire(t), Xtr, ytr, cv=5, scoring='f1').mean(),
               n_trials=ESSAIS)
duree = time.perf_counter() - debut

meilleur = construire(optuna.trial.FixedTrial(etude.best_params)).fit(Xtr, ytr)
scores = commun.mesurer(meilleur, Xte, yte)

essais = etude.trials_dataframe(attrs=('number', 'value', 'params'))
essais.to_csv('reports/tp5_essais.csv', index=False)
mlflow.set_tracking_uri(commun.SERVEUR)
mlflow.set_experiment('tp5-automl')
with mlflow.start_run(run_name=f'optuna-{ESSAIS}'):
    mlflow.log_params({'essais': ESSAIS, **etude.best_params})
    mlflow.log_metrics({'f1_cv': etude.best_value, 'duree_recherche_s': duree,
                        'f1_reference': f1_reference, **scores})
    mlflow.log_artifact('reports/tp5_essais.csv')

print(essais.groupby('params_famille')['value'].agg(['count', 'max']).round(4))
print('meilleurs reglages :', etude.best_params)
print(f'F1 validation croisee {etude.best_value:.4f} | recherche {duree:.0f} s')
print(f"F1 test : reference {f1_reference:.4f} -> automl {scores['f1']:.4f}")
