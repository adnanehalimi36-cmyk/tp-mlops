"""Etape 2 du pipeline : entraine la foret aleatoire decrite dans params.yaml."""
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

import commun

reglages = commun.lire_params()['entrainement']
train = pd.read_csv('data/prepare/train.csv')
foret = RandomForestClassifier(**reglages, random_state=42)
foret.fit(train[commun.ENTREES], train[commun.CIBLE])
joblib.dump(foret, 'models/model.pkl')
print('entrainement :', reglages)
