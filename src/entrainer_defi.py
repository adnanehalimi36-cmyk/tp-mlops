"""Defi 1 : choisit le modele par validation croisee sur le train (jamais sur le test)."""
import joblib, numpy as np, pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
tr = pd.read_csv('data/prepare/train.csv')
X, y = tr.drop(columns='fraude'), tr['fraude']
log = make_column_transformer((FunctionTransformer(np.log10), ['montant']), remainder='passthrough')
candidats = {
    'foret 60 arbres, profondeur 14': RandomForestClassifier(60, max_depth=14, random_state=42),
    'logistique, montant brut': make_pipeline(StandardScaler(), LogisticRegression()),
    'logistique, log10(montant)': make_pipeline(log, StandardScaler(), LogisticRegression()),
}
scores = {nom: cross_val_score(m, X, y, cv=5, scoring='f1').mean() for nom, m in candidats.items()}
for nom, f1 in scores.items():
    print(f'  F1 validation croisee {f1:.4f}  {nom}')
choix = max(scores, key=scores.get)
joblib.dump(candidats[choix].fit(X, y), 'models/defi.pkl')
print('modele retenu :', choix)
