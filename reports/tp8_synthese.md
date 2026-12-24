# TP 8 : techniques XAI, synthèse et réponses

Toutes les sorties sont dans `reports/tp8_sorties.txt` (partie A), `reports/tp8_h2o_brut.txt` (H2O) et `reports/tp8_prefect_brut.txt` (Prefect). Les chiffres de la partie A sont identiques à ceux du sujet. Seul l'EBM diffère de quelques centièmes (montant 5,68 au lieu de 5,69, constante −7,71 au lieu de −7,73), avec la même probabilité de 0,984.

## Phrase et contrefactuel pour Mme Benali

> « Votre paiement de 1 800 MAD a été mis en attente surtout parce qu'il a été fait de nuit et que son montant est élevé pour votre compte. Le même paiement fait en journée serait passé. »

Contrefactuel proposé : « payez en journée » (P passe de 0,89 à 0,098). Une autre option est de payer en plusieurs fois moins de 530 MAD (P = 0,415).

## Stabilité de LIME (dossier de Mme Benali)

| Voisins | montant | nuit | anciennete | freq_24h |
|---|---|---|---|---|
| 500 | +0,384 à +0,499 | +0,189 à +0,245 | −0,007 à +0,060 (change de signe) | −0,035 à −0,018 |
| 2 000 | +0,429 à +0,483 | +0,180 à +0,236 | +0,020 à +0,034 | −0,037 à +0,012 (change de signe) |

## Équité par groupe (groupe A/B fictif)

| Groupe | Taux d'alerte | Fausses alertes | Rappel | Taux réel de fraude |
|---|---|---|---|---|
| A | 7,83 % | 1,08 % | 0,8462 | 8,07 % |
| B | 15,06 % | 2,13 % | 0,8551 | 15,51 % |

## Le même dossier, cinq outils

| Outil | P(fraude) | Deux causes principales | Forme | Exacte ? | Code |
|---|---|---|---|---|---|
| Forêt + SHAP (Python) | 0,890 | nuit +0,37, montant +0,36 | probabilité | exacte (TreeExplainer) | Python |
| Forêt + LIME (Python) | 0,890 | montant +0,46, nuit +0,24 (graine 0, 500 voisins) | règles + poids | approchée, instable | Python |
| EBM (InterpretML) | 0,984 | montant +5,68, nuit +4,36 | log-cote | exacte (le modèle est l'explication) | Python |
| Orange, Explain | 0,91 | montant +0,38, nuit +0,35 (0,18 + 0,17) | probabilité | approchée (SHAP échantillonné) | sans code |
| H2O GBM_1 (pas de XGBoost sous Windows) | 0,968 | montant +4,41, nuit +3,65 | log-cote | exacte (TreeSHAP) | Python |

## Réponses aux questions

**1.** La phrase et le contrefactuel sont plus haut. « Ayez 92 mois d'ancienneté » n'est pas actionnable : la cliente ne peut pas changer son ancienneté. Payer de jour ou payer un montant plus petit, elle peut le faire.

**2.** Le classement n'est pas le même. MDI place l'ancienneté 2e (0,236), la permutation place freq_24h 2e (0,265, presque à égalité avec l'ancienneté, 0,263), et SHAP global donne montant > anciennete > nuit > freq_24h. Pour nuit : MDI compte les coupures faites dans les arbres. Une variable binaire n'offre qu'un seul seuil, donc peu de coupures et peu de MDI (0,093). La permutation mesure ce qu'on perd en F1 quand on mélange la colonne, et nuit pèse beaucoup sur les fraudes (0,193).

**3.** Montant et nuit sont stables : toujours positifs, et toujours les deux plus grands. L'ancienneté change de signe avec 500 voisins, freq_24h avec 2 000. Règle : ne communiquer au client que les contributions qui gardent le même signe sur plusieurs tirages, ou vérifier avec SHAP.

**4.** C'est l'importance par permutation : `statut_enquete` vaut 0,754, contre 0,285 pour le montant. Un F1 de 0,93, alors que le meilleur modèle honnête plafonne vers 0,86, est un saut trop beau pour être vrai. Il fallait chercher une variable qui « connaît » la réponse. Ici, c'est le résultat de l'enquête, qui n'existe pas encore au moment du paiement.

**5.** La logistique avec log(montant). Elle perd seulement 0,004 de F1 (0,8593 contre 0,8636), et chaque coefficient se lit directement : la cote est multipliée par 0,928 par mois d'ancienneté et par 4,76 par transaction en 24 h. Pour bloquer un paiement, il faut pouvoir justifier chaque décision (loi 09-08, art. 11) : la lisibilité vaut plus que 0,004 de F1.

**6.** Le groupe B est plus fréquent chez les clients récents, et l'ancienneté fait monter le risque calculé par le modèle. L'ancienneté sert donc de variable proxy du groupe : même sans voir le groupe, le modèle alerte plus souvent le groupe B. Métrique choisie : l'écart de taux de fausses alertes (égalité des chances côté négatif). C'est le préjudice subi par les clients honnêtes (paiement bloqué), et ici il double (2,13 % contre 1,08 %). Le taux d'alerte brut ne convient pas, car le groupe B a réellement plus de fraudes.

**7.** Il faut ramener tout le monde à la même échelle et au même découpage. On additionne les colonnes d'Orange (nuit=0 + nuit=1 = +0,35). On passe les log-cotes de H2O et de l'EBM en probabilité, ou l'on compare seulement le classement et le signe des causes, pas les valeurs. Enfin, on note que ce ne sont pas les mêmes modèles (100 ou 300 arbres, GBM, EBM). La conclusion qui se compare honnêtement, c'est le diagnostic : montant et nuit en tête dans les cinq outils.

**8.** Le garde-fou 2, sur la part de la variable en tête : 0,754 / (0,754 + 0,285 + 0,056 + 0,046 + 0,045) = 0,754 / 1,186 = 64 %. C'est plus que le seuil de 60 %, donc le modèle serait refusé même sous un nom autorisé. Le bon modèle reste à 44 %.

**9.** Il faut :
- la version du modèle, dans le registre MLflow et dans DVC ;
- la version des données, dans DVC ;
- le code, dans Git ;
- le run `xai-foret-v1` de l'expérience `tp8-explicabilite`, avec les graphiques SHAP, la fiche modèle et l'écart d'équité ;
- les scripts `xai_commun.py` et `xai_local.py`, qui recalculent exactement les contributions du dossier, car TreeSHAP est déterministe ;
- les exécutions Prefect du garde-fou.

## Écarts avec le sujet

- H2O : XGBoost n'existe pas sous Windows. `get_best_model(algorithm='xgboost')` renvoie None, donc le script explique le meilleur GBM (GBM_1). Résultats : P = 0,968, et −5,846 + 4,407 + 1,327 − 0,128 + 3,648 = 3,408, puis 1 / (1 + e^−3,408) = 0,968.
- Le garde-fou a aussi été ajouté au flux `reentrainement-fraude` du TP 7 (`flow_mlops.py`), entre la validation et la notification (run smooth-bloodhound, Completed).

## Arbre de profondeur 3 réécrit en règles (étape 9)

Sortie de `src/lisibles.py` (F1 0,5737, 8 feuilles). Trois feuilles prédisent la fraude :

- **Règle 1 :** SI montant > 1 505,7 MAD ET nuit = 0 ET ancienneté ≤ 69,5 mois ALORS fraude.
- **Règle 2 :** SI montant > 1 505,7 MAD ET nuit = 1 ET ancienneté ≤ 64 mois ALORS fraude.
- **Règle 3 :** SI montant > 1 505,7 MAD ET nuit = 1 ET ancienneté > 64 mois ALORS fraude.

Les règles 2 et 3 se résument à « SI montant > 1 505,7 ET nuit = 1 ALORS fraude ». Sous 1 505,7 MAD, l'arbre ne prédit jamais la fraude, d'où son F1 bas. Mme Benali : 1 800 > 1 505,7, nuit = 1, ancienneté 30 ≤ 64, donc feuille 13, règle 2, P = 0,983.

## Sortie brute de `src/orange_xai.py` (étape 12)

Relancé le 23/12/2026 avec l'environnement Orange (50 s). Fichier complet : `reports/tp8_orange_xai_brut.txt`. Valeurs : prédiction 0,91, valeur de base 0,11 ; montant +0,38, nuit=0 +0,18, nuit=1 +0,17, anciennete +0,09, freq_24h −0,03. Feature Importance : montant 0,275 > nuit 0,094 > freq_24h 0,083 > anciennete 0,058.

## Orange : captures de l'interface (24/12/2026)

Workflow ouvert dans Orange, classe cible 1. Valeurs affichées identiques à la sortie du script.

- `reports/orange_tp8_workflow.png` : workflow complet (8 widgets)
- `reports/orange_explain_prediction.png` : Mme Benali, prédiction 0,91, base 0,11
- `reports/orange_explain_model.png` : nuage SHAP, classe 1
- `reports/orange_ice.png` : ICE sur le montant, centré
- `reports/orange_feature_importance.png` : montant > nuit > freq_24h > anciennete
