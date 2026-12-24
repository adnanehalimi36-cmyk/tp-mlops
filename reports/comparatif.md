# Comparatif des approches (TP 5)

| Approche | F1 cl. 1 | Temps humain | Temps machine | Coût | Explicabilité | Export |
|---|---|---|---|---|---|---|
| Manuel (TP 3) | 0,8669 | ~2 h (énoncé) | 5 min (énoncé) | 0 MAD | totale | MLflow |
| Manuel (forêt du TP 4) | 0,8636 | non mesuré | non mesuré | 0 MAD | bonne | .pkl |
| FLAML 60 s | 0,8359 | 5 min (énoncé) | 1 min | 0 MAD | bonne | MLflow |
| Orange, Grad. Boosting | 0,837 | 45 min (prévu par l'énoncé) | 2 s | 0 MAD | moyenne | .pkcls |
| KNIME, Random Forest | 0,857 | 45 min (prévu par l'énoncé) | moins de 1 s | 0 MAD | moyenne | .knwf |
| KNIME, composant AutoML | non réalisé | non réalisé | non réalisé | 0 MAD | non réalisé | non réalisé |

« Énoncé » signale une valeur reprise du sujet et non mesurée. Le temps machine d'Orange et de KNIME est celui de l'entraînement du modèle seul.

- Réglage manuel : quand le modèle est important, doit être expliqué et qu'on a du temps.
- FLAML : pour obtenir vite un bon point de départ quand on sait coder en Python.
- Orange : pour explorer des données et présenter une démarche à des personnes qui ne codent pas.
- KNIME : pour une équipe métier qui répète un traitement et veut le documenter par un schéma.
- Composant AutoML de KNIME : pour comparer plusieurs modèles sans coder (avis fondé sur l'énoncé).
