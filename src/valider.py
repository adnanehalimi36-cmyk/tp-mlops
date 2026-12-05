import sys, pandas as pd
fichier = sys.argv[1] if len(sys.argv) > 1 else 'data/transactions.csv'
df = pd.read_csv(fichier)
attendues = ['montant', 'anciennete', 'freq_24h', 'nuit', 'fraude']
absentes = [c for c in attendues if c not in df.columns]
erreurs = []
if absentes:                                        # inutile de controler plus loin
    erreurs.append(f'colonnes absentes : {absentes}')
else:
    if df.isna().any().any():
        erreurs.append(f'valeurs manquantes : {int(df.isna().sum().sum())}')
    if (df['montant'] <= 0).any():
        erreurs.append(f"montants <= 0 : {int((df['montant'] <= 0).sum())} lignes")
    if not df['nuit'].isin([0, 1]).all():
        erreurs.append('nuit doit valoir 0 ou 1')
    if (df['freq_24h'] < 1).any():
        erreurs.append('freq_24h doit valoir au moins 1')
    if not 0.01 <= df['fraude'].mean() <= 0.50:
        erreurs.append(f"taux de fraude anormal : {df['fraude'].mean():.1%}")
if erreurs:
    print('VALIDATION ECHOUEE'); [print(' -', e) for e in erreurs]; sys.exit(1)
print(f'validation OK : {len(df)} lignes, taux de fraude {df.fraude.mean():.1%}')
