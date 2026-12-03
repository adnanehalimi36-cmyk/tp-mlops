"""Etape 3 du pipeline : mesure le modele sur le test."""
import json
from pathlib import Path

import joblib
import pandas as pd

import commun

test = pd.read_csv('data/prepare/test.csv')
scores = commun.mesurer(joblib.load('models/model.pkl'), test[commun.ENTREES], test[commun.CIBLE])
scores = {nom: round(valeur, 4) for nom, valeur in scores.items()}
Path('reports/metrics.json').write_text(json.dumps(scores, indent=2))
print('evaluation :', scores)
