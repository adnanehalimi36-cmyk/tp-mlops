# TP 6 : comparaison des trois modèles en service

Mesures faites sur mon PC (Windows, 8 Go de mémoire, dont moins de 1 Go libre). La latence est mesurée par `src/client.py` : la médiane de 50 appels HTTP, sur trois séries.

| Critère | Manuel (TP 3) | H2O AutoML | FLAML |
|---|---|---|---|
| F1 sur le jeu de test | 0,8669 | 0,8613 | 0,8359 |
| Modèle retenu | forêt de 500 arbres, profondeur 16 | Stacked Ensemble (10 modèles) | LightGBM |
| Latence médiane | 77 à 100 ms | 125 à 381 ms | 16 à 23 ms |
| Latence p95 | 121 à 237 ms | 350 à 712 ms | 31 à 40 ms |
| Taille du modèle | 22,2 Mo (format skops) | 5,2 Mo (dossier MLflow) | 43 Ko |
| Dépendances en production | Python | Python, Java 17 et un serveur H2O lancé | Python |
| Survit au redémarrage d'un autre service | oui | non : le modèle disparaît avec H2O | oui |
| Explicabilité | bonne : importance des variables | faible : un méta-modèle au-dessus de 10 modèles | bonne : un seul modèle à arbres |

Les trois modèles donnent la même décision (fraude) pour la transaction test : 8 500 MAD, client récent, la nuit.

Écarts avec le sujet :
- Sous Windows, H2O n'a pas XGBoost (« XGBoost is not available; skipping it »). La recherche a donc pris d'autres modèles GBM : le F1 du Stacked Ensemble vaut 0,8613 au lieu de 0,8464. Le meilleur modèle simple est GBM_1, et non XGBoost_2.
- Le sujet donne 7,8 Mo pour le modèle manuel : c'est la forêt de 300 arbres de `models/model.pkl`. Le modèle du TP 3 en production est la forêt de 500 arbres, qui pèse 22,2 Mo.

Commentaire : AutoML n'a pas battu le réglage manuel, et l'écart de F1 entre les trois modèles reste petit (0,031). En production, c'est le reste qui décide. FLAML répond 5 à 20 fois plus vite que les deux autres, pèse 43 Ko et ne dépend d'aucun serveur. Le modèle H2O est le plus lent, il faut Java et un serveur H2O à côté, et il tombe en panne quand H2O redémarre.
