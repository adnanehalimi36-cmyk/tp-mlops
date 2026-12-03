"""TP 3 - cycle de vie d'un modele dans le registre MLflow.

python src/tp3_registre.py entrainer logistique|foret|boosting
python src/tp3_registre.py promouvoir     # candidat -> production s'il est meilleur
python src/tp3_registre.py revenir        # remet la version precedente en production
python src/tp3_registre.py predire
"""
import sys

import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import commun

NOM = 'fraude-tp3'
MODELES = {
    'logistique': lambda: make_pipeline(StandardScaler(), LogisticRegression()),
    'foret': lambda: RandomForestClassifier(n_estimators=300, max_depth=12, random_state=42),
    'boosting': lambda: HistGradientBoostingClassifier(random_state=42),
}
mlflow.set_tracking_uri(commun.SERVEUR)
client = MlflowClient()


def version(alias):
    try:
        return client.get_model_version_by_alias(NOM, alias)
    except MlflowException:
        return None


def entrainer(famille):
    Xtr, Xte, ytr, yte = commun.decouper(commun.charger())
    modele = MODELES[famille]()
    f1_cv = cross_val_score(modele, Xtr, ytr, cv=5, scoring='f1').mean()
    modele.fit(Xtr, ytr)
    mlflow.set_experiment('tp3-registre')
    with mlflow.start_run(run_name=famille):
        mlflow.log_param('famille', famille)
        mlflow.log_metrics({'f1_cv': f1_cv, **commun.mesurer(modele, Xte, yte)})
        mlflow.set_tags({'auteur': 'Adnane Halimi', 'md5_donnees': commun.empreinte()})
        info = mlflow.sklearn.log_model(modele, name='model', input_example=Xtr.head(3),
                                        serialization_format='cloudpickle')
    v = mlflow.register_model(info.model_uri, NOM)
    client.set_model_version_tag(NOM, v.version, 'famille', famille)
    client.set_model_version_tag(NOM, v.version, 'f1_cv', f'{f1_cv:.4f}')
    client.set_registered_model_alias(NOM, 'candidat', v.version)
    print(f'version {v.version} ({famille}) : F1 validation croisee {f1_cv:.4f} -> candidat')


def promouvoir():
    candidat, actuel = version('candidat'), version('production')
    if candidat is None:
        sys.exit('aucun candidat : lancez d\'abord entrainer')
    if actuel and float(candidat.tags['f1_cv']) <= float(actuel.tags['f1_cv']):
        print(f"version {candidat.version} refusee : {candidat.tags['f1_cv']} "
              f"<= {actuel.tags['f1_cv']} (production, version {actuel.version})")
        return
    if actuel:
        client.set_registered_model_alias(NOM, 'precedent', actuel.version)
    client.set_registered_model_alias(NOM, 'production', candidat.version)
    print(f"version {candidat.version} ({candidat.tags['famille']}) en production")


def revenir():
    precedent, actuel = version('precedent'), version('production')
    if precedent is None:
        sys.exit('aucune version precedente')
    client.set_registered_model_alias(NOM, 'production', precedent.version)
    client.set_registered_model_alias(NOM, 'precedent', actuel.version)
    print(f'retour arriere : version {actuel.version} -> version {precedent.version}')


def predire():
    modele = mlflow.pyfunc.load_model(f'models:/{NOM}@production')
    X = pd.DataFrame({'montant': [8500.0, 120.0], 'anciennete': [3, 90],
                      'freq_24h': [9, 2], 'nuit': [1, 0]})
    print(f"version {version('production').version} :", modele.predict(X))


if __name__ == '__main__':
    commandes = {'entrainer': entrainer, 'promouvoir': promouvoir,
                 'revenir': revenir, 'predire': predire}
    if len(sys.argv) < 2 or sys.argv[1] not in commandes:
        sys.exit(__doc__)
    commandes[sys.argv[1]](*sys.argv[2:])
