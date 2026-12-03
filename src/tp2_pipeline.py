"""TP 2 - pipeline automatise : controle, entrainement, evaluation, decision.

python src/tp2_pipeline.py [--donnees FICHIER] [--f1-min 0.80]
Code de sortie 0 si le modele est accepte, 1 sinon.
"""
import argparse
import sys
import time

import joblib
import mlflow
from sklearn.ensemble import RandomForestClassifier

import commun


def controler(df):
    """Renvoie la liste des problemes trouves dans les donnees."""
    absentes = set(commun.ENTREES + [commun.CIBLE]) - set(df.columns)
    if absentes:
        return [f'colonnes absentes : {sorted(absentes)}']
    regles = {
        'valeurs manquantes': df.isna().any(axis=1),
        'montant negatif ou nul': df['montant'] <= 0,
        'anciennete negative': df['anciennete'] < 0,
        'nuit different de 0 ou 1': ~df['nuit'].isin([0, 1]),
        'fraude different de 0 ou 1': ~df['fraude'].isin([0, 1]),
    }
    return [f'{nom} : {int(lignes.sum())} lignes' for nom, lignes in regles.items() if lignes.any()]


def chronometrer(nom, fonction, *args):
    debut = time.perf_counter()
    resultat = fonction(*args)
    duree = time.perf_counter() - debut
    mlflow.log_metric(f'duree_{nom}_s', duree)
    print(f'[{nom}] {duree:.2f} s')
    return resultat


def main():
    params = commun.lire_params()
    a = argparse.ArgumentParser()
    a.add_argument('--donnees', default=commun.DONNEES)
    a.add_argument('--f1-min', type=float, default=params['validation']['seuil_f1'])
    args = a.parse_args()

    mlflow.set_tracking_uri(commun.SERVEUR)
    mlflow.set_experiment('tp2-pipeline')
    with mlflow.start_run(run_name='pipeline'):
        mlflow.log_params({**params['entrainement'], 'f1_min': args.f1_min})
        mlflow.set_tag('md5_donnees', commun.empreinte(args.donnees))
        df = chronometrer('chargement', commun.charger, args.donnees)

        problemes = chronometrer('controle', controler, df)
        if problemes:
            mlflow.set_tag('decision', 'donnees refusees')
            print('DONNEES REFUSEES\n - ' + '\n - '.join(problemes))
            return 1

        Xtr, Xte, ytr, yte = commun.decouper(df)
        foret = RandomForestClassifier(n_estimators=params['entrainement']['n_estimators'],
                                       max_depth=params['entrainement']['max_depth'],
                                       random_state=params['preparation']['random_state'])
        chronometrer('entrainement', foret.fit, Xtr, ytr)
        scores = chronometrer('evaluation', commun.mesurer, foret, Xte, yte)
        mlflow.log_metrics(scores)
        print({k: round(v, 4) for k, v in scores.items()})

        if scores['f1'] < args.f1_min:
            mlflow.set_tag('decision', 'modele refuse')
            print(f"MODELE REFUSE : F1 {scores['f1']:.4f} < {args.f1_min}")
            return 1
        joblib.dump(foret, 'models/tp2_foret.joblib')
        mlflow.set_tag('decision', 'modele accepte')
        print('MODELE ACCEPTE -> models/tp2_foret.joblib')
        return 0


if __name__ == '__main__':
    sys.exit(main())
