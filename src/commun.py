"""Fonctions partagees par les TP 2 a 5 (Adnane Halimi)."""
import hashlib
from pathlib import Path

import pandas as pd
import yaml
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

SERVEUR = 'http://127.0.0.1:5000'
DONNEES = 'data/transactions.csv'
ENTREES = ['montant', 'anciennete', 'freq_24h', 'nuit']
CIBLE = 'fraude'


def lire_params():
    return yaml.safe_load(Path('params.yaml').read_text(encoding='utf-8'))


def decouper(df):
    """Meme decoupage que le TP 1, pour que les F1 restent comparables."""
    p = lire_params()['preparation']
    return train_test_split(df[ENTREES], df[CIBLE],
                            test_size=p['test_size'], random_state=p['random_state'])


def mesurer(modele, X, y):
    pred = modele.predict(X)
    return {'f1': f1_score(y, pred), 'precision': precision_score(y, pred),
            'rappel': recall_score(y, pred)}


def empreinte(fichier=DONNEES):
    """MD5 du jeu de donnees : dit sur quelles donnees un modele a ete entraine."""
    return hashlib.md5(Path(fichier).read_bytes()).hexdigest()


def charger(fichier=DONNEES):
    return pd.read_csv(fichier)
