"""TP 4 - les trois etapes du pipeline DVC (voir dvc.yaml).

python src/tp4_etapes.py decouper|entrainer|evaluer
"""
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

import commun

SORTIE = Path('data/decoupe')
MODELE = 'models/tp4_foret.joblib'


def lire(nom):
    df = pd.read_csv(SORTIE / f'{nom}.csv')
    return df[commun.ENTREES], df[commun.CIBLE]


def decouper():
    Xtr, Xte, ytr, yte = commun.decouper(commun.charger())
    SORTIE.mkdir(parents=True, exist_ok=True)
    Xtr.assign(fraude=ytr).to_csv(SORTIE / 'train.csv', index=False)
    Xte.assign(fraude=yte).to_csv(SORTIE / 'test.csv', index=False)


def entrainer():
    p = commun.lire_params()
    foret = RandomForestClassifier(n_estimators=p['foret']['arbres'],
                                   max_depth=p['foret']['profondeur'],
                                   random_state=p['donnees']['graine'])
    joblib.dump(foret.fit(*lire('train')), MODELE)


def evaluer():
    scores = commun.mesurer(joblib.load(MODELE), *lire('test'))
    Path('reports/tp4_scores.json').write_text(
        json.dumps({k: round(v, 4) for k, v in scores.items()}, indent=2))


if __name__ == '__main__':
    {'decouper': decouper, 'entrainer': entrainer, 'evaluer': evaluer}[sys.argv[1]]()
