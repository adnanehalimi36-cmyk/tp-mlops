# Fiche modele - detection-fraude (foret du TP 3)
## Usage prevu
Signaler une transaction pour verification humaine. Le client recoit une raison et un contrefactuel.
## Usages exclus
Blocage definitif sans revue humaine (loi 09-08, art. 11). Octroi de credit.
## Donnees
transactions.csv, 5 000 lignes, 11,4 % de fraudes, version DVC du TP 4.
## Performances (test, 1 250 transactions)
F1 0.8636 - precision 0.8769 - rappel 0.8507.
## Explicabilite
SHAP (TreeExplainer) par decision ; graphiques globaux journalises dans MLflow.
Variables les plus influentes : montant, puis anciennete, nuit, freq_24h.
## Equite (groupe A/B fictif du TP)
Fausses alertes : A 1,08 % ; B 2,13 %. Variable proxy identifiee : anciennete.
## Alternatives interpretables mesurees
Logistique + log(montant) : F1 0.8593. EBM : F1 0.8538.
## Limites connues
- Environ 15 % des fraudes du test passent sans alerte (rappel 0,85).
- Les clients recents (anciennete faible) recoivent plus de fausses alertes : l'anciennete sert de variable proxy (groupe B : 2,13 % contre 1,08 %).
- Les paiements de nuit pesent tres lourd : la meme transaction de jour passe de P = 0,89 a P = 0,098.
- Sans contrainte de monotonie, le risque estime n'est pas toujours decroissant avec l'anciennete (remontee vers 45 mois).
- LIME est instable sur les petites contributions (anciennete, freq_24h) : seules montant et nuit peuvent etre communiquees au client.
- Donnees synthetiques de 5 000 lignes : le modele doit etre reevalue sur des donnees reelles et surveille (derive des montants).
## Revue
Auteurs : Adnane Halimi - revue prevue dans 6 mois.
