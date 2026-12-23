# TP 9 : Docker et Kubernetes, synthèse et réponses

Toutes les sorties sont dans `reports/tp9_sorties.txt`.

Machine : Windows 11, 8 Go de mémoire, Docker Desktop 29.4.3 (WSL 2), kubectl 1.34.1, kind 0.33.0 (nœud Kubernetes v1.37.0).

## Incidents rencontrés

- Docker Desktop restait bloqué sur « Starting the Docker Engine ». Le disque C: n'avait plus que 2 Go libres, et le disque de données de Docker était passé en lecture seule (`read-only file system`). J'ai libéré de la place (caches, installateurs) et recréé le disque Docker.
- Avec 8 Go de mémoire, le cluster kind en prend environ 4. Les pods mettent plus d'une minute à démarrer, et sous la charge leur sonde `/health` dépasse parfois 1 s : ils repassent alors à 0/1.
- Au premier essai de l'étape 15, toutes les requêtes ont échoué, car le PC était saturé. Après l'arrêt des services des TP précédents et quelques minutes de calme, tout a fonctionné.
- Les clients des étapes 18 et 19 ont tourné 120 s et 150 s au lieu de 40 s et 50 s, pour couvrir des mises à jour plus lentes que dans le sujet.

## Résultats

| Mesure | Sujet | Mon résultat |
|---|---|---|
| Mme Benali sur ma machine (TP 8) | 0,8899 | 0,8899 |
| Mme Benali dans Docker (étape 7) | 0,8899 | 0,8899 |
| Mme Benali dans Kubernetes (étape 14) | 0,8899 | 0,8899 |
| Requête sans « nuit » | 422 | 422 |
| Première construction de l'image | 46,5 s | environ 108 s : pip install 52,8 s, puis export de l'image 53,1 s (tp9_build_10.txt) |
| Taille de l'image | 918 Mo / 229 Mo | 691 Mo / 157 Mo |
| Mémoire du conteneur | 138,9 Mo | 141,7 Mo |
| Reconstruction, bon ordre, après modification du code | 0,6 s | 10,3 s (pip install repris du cache) ; refaite le 05/12 avec le cache rempli : 59,2 s, dont 42,7 s d'export (tp9_docker_refait.txt) |
| Reconstruction, mauvais ordre, après modification du code | 50,3 s | 264,1 s (pip install refait : 138,6 s) |
| Fichier .tar de l'image | 219 Mo | 150 Mo, même identifiant 0c0c8b0cad92 après rechargement |
| Répartition sur 2 pods (étape 15) | 67 / 67 | 37 / 30 |
| 4 pods (étape 16) | 4 pods répondent | 4 pods répondent (3, 6, 2, 1 réponses) |
| Auto-réparation (étape 17) | un pod recréé | b4c5s supprimé, zppp6 recréé tout seul |
| Mise à jour 2.0 (étape 18) | 0 erreur sur 538 | 15 erreurs sur 933, pendant le démarrage du nouveau pod (PC saturé) |
| Version 2.1 en panne (étape 19) | aucune requête vers 2.1 | aucune réponse v2.1 sur 1 105 ; 19 erreurs du client au début (démarrage du pod client, PC saturé), puis 0 ; pod en Error puis redémarré ; FileNotFoundError models/modele.pkl |
| Retour arrière | révisions 1, 3, 4 | révisions 1, 3, 4 |

## Réponses aux questions

**1. Image et conteneur.** L'image `python:3.12-slim` est un modèle figé, qui ne s'exécute pas. Un conteneur est une copie de l'image en train de tourner. À l'étape 1, la même image a donné plusieurs conteneurs : deux avec `--rm`, supprimés aussitôt, et `essai`, qui est resté en « Exited » jusqu'au `docker rm`. Après une modification de `api/main.py`, il faut reconstruire l'image (`docker build`), puis supprimer l'ancien conteneur et en lancer un nouveau. Un conteneur ne relit jamais le code de mon disque.

**2. Pourquoi `==` ?** Pour que l'image installe toujours exactement les mêmes versions, aujourd'hui comme dans un an. Le modèle a été enregistré (pickle) avec scikit-learn 1.9.1. Sans version figée, pip installerait la dernière version. Le chargement pourrait alors échouer (classes internes modifiées), afficher un avertissement de version, ou donner des probabilités légèrement différentes. On n'aurait plus 0,8899.

**3. Durées de l'étape 9 : 10,3 s contre 264,1 s.** Chaque instruction du Dockerfile crée une couche, et Docker réutilise une couche tant que ce qu'elle reçoit n'a pas changé. Dans le bon ordre, `requirements.txt` est copié seul et n'a pas changé : la couche `pip install` est reprise du cache (« CACHED »), et seules les petites couches de code sont refaites. Dans le mauvais ordre, `COPY . .` copie aussi `main.py` : modifier le code invalide cette couche et toutes celles d'après, donc pip réinstalle tout (138,6 s). Partie Docker refaite le 05/12 : première construction 141,6 s, puis reconstruction avec le cache rempli 59,2 s, dont 42,7 s pour exporter l'image (tp9_docker_refait.txt). Sur mon PC, l'export de l'image pèse autant que pip install.

**4. RUN, CMD, 0.0.0.0, EXPOSE.**
- `RUN` s'exécute une seule fois, pendant la construction de l'image (installer les bibliothèques).
- `CMD` est la commande lancée à chaque démarrage d'un conteneur (uvicorn).
- `--host 0.0.0.0` fait écouter le service sur toutes les interfaces du conteneur. Avec 127.0.0.1, seul le conteneur lui-même pourrait le joindre.
- `EXPOSE 8000` ne fait que documenter le port. Il faut `-p 8000:8000` pour relier le port de ma machine à celui du conteneur.

**5. Deployment, Service, étiquette.** Le Deployment décrit l'état voulu : 2 pods à partir de `fraude-api:1.0`. Il les recrée s'ils disparaissent et gère les mises à jour. Le Service donne une adresse fixe (`http://fraude-api`) et répartit les requêtes entre les pods. L'étiquette `app: fraude-api` est le lien entre les deux : le Deployment la pose sur ses pods, le Service s'en sert pour les trouver. Avec `app: fraude` dans le selector, le Service ne trouverait aucun pod : aucune adresse derrière lui, et chaque requête serait refusée (« connection refused »), alors que les pods tournent.

**6. 0/1 avant 1/1, et sans readinessProbe ?** Le conteneur est lancé (Running), mais uvicorn met du temps à démarrer et à charger le modèle. Tant que `/health` ne répond pas, le pod n'est pas prêt et ne reçoit aucun trafic. Sans readinessProbe, Kubernetes aurait considéré le pod 2.1 prêt dès son démarrage, et le Service lui aurait envoyé une partie des requêtes. Comme il plantait au chargement du modèle, ces clients auraient reçu des erreurs. Kubernetes aurait aussi continué la mise à jour et arrêté les pods 2.0 : panne complète. Avec la sonde, 1 105 réponses, toutes en v2.0.

**7. Erreurs pendant la mise à jour de l'étape 18 et rôle de preStop.** 15 erreurs sur 933 requêtes. Elles tombent pendant les ~25 s où le nouveau pod démarre et charge le modèle : mon PC (8 Go) sature, et des réponses dépassent les 2 s du client. Pendant le passage de v1.0 à v2.0 lui-même, 2 erreurs seulement. `preStop: sleep 5` fait attendre 5 s un pod qu'on arrête : le temps que le Service le retire de sa liste et qu'il finisse les requêtes en cours. Sans elle, des requêtes partent encore vers un pod déjà arrêté. Le sujet mesure 7 erreurs sur 533. Je n'ai pas fait l'essai facultatif, faute de mémoire.

**8. Tableau avantage / mesure obtenue.**

| Avantage | Mesure obtenue |
|---|---|
| Cohérence | 0,8899 pour Mme Benali sur ma machine (TP 8), dans Docker (étape 7) et dans Kubernetes (étape 14) ; scikit-learn 1.9.1 partout |
| Portabilité | l'image tient dans un fichier de 150 Mo ; après suppression et rechargement, même identifiant 0c0c8b0cad92 ; elle tourne telle quelle dans le cluster kind |
| Évolutivité | 2 pods se partagent les requêtes (37 / 30) ; une commande passe à 4 pods qui répondent tous ; un pod supprimé est recréé tout seul en quelques secondes |
