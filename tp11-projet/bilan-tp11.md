# TP 11 - Bilan

Parcours mobile : React Native (Expo). Appareil : navigateur (Edge, écran de 390 x 700) ; le téléphone sert seulement au test 8.

**Environnement des mesures :** mon PC Windows 11 (8 Go), le 23/12/2026 entre 15 h 49 et 16 h 09 : Python 3.12.10, Node 22.13.1, Docker Desktop 29.10.1. Les formulaires ont été remplis par un navigateur Edge piloté par un script ; les journaux bruts sont dans `journaux/pc_windows/`.

| Étape | Durée mesurée sur mon PC |
|---|---|
| `pip install` des deux fichiers requirements dans `.venv` | 4 min 34 s |
| `npm ci` dans `app_mobile` | 1 min 38 s |
| `docker build -t fraude-api:tp11 api` | 6,9 s (couches `pip install` reprises du cache de Docker) ; image de 691 Mo sur le disque, 157 Mo de contenu |
| prédiction Benali depuis l'application | 324 ms au premier appel |

## Contrat (étape 3)

| Champ envoyé | Type | Bornes | | Champ renvoyé | Type |
|---|---|---|---|---|---|
| montant | nombre réel | > 0 et <= 1 000 000 | | fraude | booléen |
| anciennete | entier | 0 à 600 | | probabilite | nombre réel |
| freq_24h | entier | 0 à 500 | | version_modele | texte |
| nuit | entier | 0 ou 1 | | id_requete | texte |

Codes : 200 prédiction, 401 clé absente ou fausse, 422 données refusées, 429 plus de 60 requêtes par minute.

## Flask et Django (étapes 4 à 9)

| Test | Flask v1 | Flask v2 | Django |
|---|---|---|---|
| Mme Benali | Fraude probable, 0.8899 | Fraude probable, 0.8899 | Fraude probable, 0,8899, modèle 1.0.0, référence 1d7e2e77 |
| montant = -5 | **Transaction normale, 0.0011** (absurde) | Valeur hors bornes : montant | Assurez-vous que cette valeur est supérieure ou égale à 0.01. |
| montant = abc | Tous les champs doivent être des nombres. | Tous les champs doivent être des nombres. | non testé |
| 250, 84, 1, jour | - | - | Transaction normale, 0,0, référence 3c4b3700 |
| 12000, 2, 15, nuit | - | - | Fraude probable, 1,0, référence 9068ee43 |
| API arrêtée | sans objet | sans objet | Service de prediction indisponible, reessayez plus tard. |

Flask v2, dossier de jour : Transaction normale, 0.0981. Le navigateur refuse aussi -5 sur Django avant l'envoi (« La valeur doit être supérieure ou égale à 0,01. ») ; le message de Django s'affiche après `document.forms[0].noValidate = true`. L'administration montre les trois vérifications avec les mêmes références que le journal de l'API (`django_admin.png`, `journaux/pc_windows/api.log`).

Sur mon PC, le port 5000 était tenu par un ancien serveur MLflow bloqué : Flask v1 a tourné sur le port 5050 et Flask v2 sur le port 5051. Le code n'a pas changé.

## Couche service sans écran (étape 12)

Les cinq cas donnent le message attendu (`journaux/pc_windows/etape12_service.txt`) : Benali 0.8899 en 287 ms, -5 « Donnees saisies invalides. », mauvaise clé « Application non autorisee. », API arrêtée « Pas de connexion au service. », API muette « Le service ne repond pas, reessayez. » après 3 012 ms, pour un délai réglé à 3 s.

## Plan de tests (étape 17)

| # | Test | Message attendu | Obtenu | Capture |
|---|---|---|---|---|
| 1 | Mme Benali | verdict, 0.8899, version, référence | conforme, réf. f99fbb2e (324 ms) | plan1_mobile_benali.png, mobile_etat1_repos.png |
| 2 | montant = -5 | Donnees saisies invalides. | conforme ; le formulaire resservi avec 1800 redonne 0.8899 | plan2_mobile_moins5.png, plan2b_reutilisable.png |
| 3 | mauvaise clé | Application non autorisee. | conforme (clé « cle-perdue » dans config.js, Expo relancé) | plan3_mauvaise_cle.png |
| 4 | conteneur arrêté | Pas de connexion / Service indisponible | conforme, mobile et Django | plan4_conteneur_arrete.png, plan4_django_conteneur_arrete.png |
| 5 | API muette (port 8998) | Le service ne repond pas, reessayez. | conforme après 8,0 s, bouton désactivé pendant l'appel (aria-disabled = true) | plan5_api_muette.png, mobile_etat2_chargement.png |
| 6 | sans CORS (web) | Pas de connexion au service. | conforme ; `OPTIONS /v1/predict` 400 dans le journal du conteneur | plan6_sans_cors.png, plan6b_retour_normal.png |
| 7 | Django, montant -5 | refusé, aucune ligne dans le journal | conforme ; 5 lignes `prediction` avant et 5 après | plan7_django_moins5.png |
| 8 | mode avion (téléphone) | Pas de connexion au service. | **non réalisé : demande mon téléphone** | - |

Premier essai des tests 3 et 5 : en changeant `config.js` pendant qu'Expo tournait, la page gardait l'ancienne configuration et affichait 0.8899. Je n'ai pas gardé ces résultats ; j'ai relancé Expo avec `--clear` après chaque changement et vérifié dans le code envoyé au navigateur que la nouvelle valeur y était.

## Trace (étape 16)

Référence application : dd34944d. Référence Django : d12065c8. Lignes du journal du conteneur (`journaux/pc_windows/etape16_docker_logs.txt`, capture `trace_journal_conteneur.png`) :

```
2026-12-23 16:06:25,805 INFO prediction id=dd34944d version=1.0.0 proba=0.8899 duree_ms=73.1
2026-12-23 16:06:29,050 INFO prediction id=d12065c8 version=1.0.0 proba=0.8899 duree_ms=17.3
```

Dans le conteneur, `whoami` répond `app` (pas root).

## Écarts avec le sujet

- La liste « Operation de nuit » du site Flask revenait toujours à « oui » après l'envoi. Elle garde maintenant le choix fait.
- La clé secrète de Django est lue dans `api/.env` au lieu d'être écrite dans `settings.py`.
- Sur mon PC, `docker build` a marché avec le `Dockerfile` livré, sans ligne de certificat.
- Flask sur les ports 5050 et 5051 au lieu de 5000 (port occupé, voir plus haut).
- Le mot de passe du compte d'administration Django est rangé dans `api/.env`, qui n'est pas dans le dépôt.
