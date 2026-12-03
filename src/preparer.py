"""Etape 1 du pipeline : separe les transactions en train et test."""
from pathlib import Path

import commun

Xtr, Xte, ytr, yte = commun.decouper(commun.charger())
sortie = Path('data/prepare')
sortie.mkdir(parents=True, exist_ok=True)
Xtr.assign(fraude=ytr).to_csv(sortie / 'train.csv', index=False)
Xte.assign(fraude=yte).to_csv(sortie / 'test.csv', index=False)
print(f'preparation : {len(Xtr)} lignes train, {len(Xte)} lignes test')
