# TP 10 : construire, déployer et sécuriser l'API REST, synthèse et réponses

Toutes les sorties sont dans `reports/tp10_sorties.txt`, les journaux des serveurs dans `tp10-api/journaux/`, le bilan dans `tp10-api/bilan-tp10.md`.

Machine : Windows 11, 8 Go de mémoire (moins de 1 Go libre pendant le TP), Python 3.12, FastAPI 0.165, Flask 3.1.3, uvicorn 0.54, Docker Desktop 29.4.3.

## Écarts avec le sujet

- **Adresse 127.0.0.1 au lieu de localhost.** Sous Windows, `localhost` essaie d'abord l'IPv6 `::1`. Or uvicorn n'écoute que sur 127.0.0.1. Chaque requête perdait donc environ 2 s : la première mesure de l'étape 6 donnait une médiane de 2 102 ms. `curl -sv` le montre : « connect to ::1 port 8000 failed ». Les étapes 6 à 16 utilisent donc `http(s)://127.0.0.1`, que le certificat trustme couvre aussi.
- **Temps plus longs que dans le sujet** (115,7 ms au lieu de 21,5 ms), car le PC avait moins de 1 Go de mémoire libre. Les rapports restent nets.
- **Étape 14 :** la version sécurisée a d'abord répondu 429, car la limite de l'étape 13 était encore active. La même attaque, rejouée une minute plus tard, donne 422 (151 caractères).
- **La clé générée** (43 caractères) n'est recopiée nulle part : elle reste dans `.env`, exclu de Git et de l'image.
- **FastAPI 0.165** était déjà installé (le sujet indique 0.162.2) ; l'image Docker utilise bien 0.162.2 (`requirements.txt`).

## Résultats

| Étape | Sujet | Mon résultat |
|---|---|---|
| 2. Flask, montant=abc | 500, page HTML | 500, page HTML |
| 2. FastAPI, montant=abc | 422, champ `montant` | 422, champ `montant` |
| 4. Codes HTTP | 200, 200, 200 (0,8899), 422, 422, 405, 404 | identiques ; montant=0 : 422, d'abord avec appel.py (06/12), puis dans /docs (23/12, capture tp10_docs_montant0.png) |
| 5. Tests | 5 passed | 5 passed |
| 6. Médiane chargé une fois / rechargé | 21,5 / 82,1 ms (× 3,8) | 115,7 / 613,1 ms (× 5,3) |
| 7. Débit 1 / 2 processus, 20 clients | 27 / 83 req/s | 5 / 8 req/s (médiane 3 678 / 2 158 ms) |
| 9. Espion HTTP / HTTPS | clé et dossier lisibles / octets chiffrés | identique |
| 10. Dictionnaire | trouvée en 11 essais / 14 échecs | identique |
| 11. Secrets dans l'image | ENV API_KEY visible / rien | `k3y-ex3mple-2026` par history et printenv / 0 ligne |
| 12. Entrées piégées | 200, 200, 500, 200, 500, 500 / 6 × 422 | identique |
| 13. 100 requêtes | 100 × 200 / 60 × 200 + 40 × 429 | 100 × 200 / 53 × 200 + 47 × 429 |
| 14. Erreur provoquée | 5 420 car. puis 21 car. / 422 | 5 592 car. puis 21 car. / 422 |
| 15. whoami et touch | root, fichier créé / app, Permission denied | identique ; 0,8899 depuis le conteneur sécurisé |
| 16. Journal sécurisé | 401, 422, 429 visibles | 14 × 401, 6 × 422, 49 × 429 ; clé écrite 0 fois |

## Réponses aux questions

**1. Flask 500 ou FastAPI 422 ?** FastAPI aide le développeur de l'application cliente. Le code 422 dit que l'erreur vient de la requête et pas du serveur. La réponse est en JSON et donne le champ fautif (`loc: body, montant`) et la raison (« Input should be a valid number »). Le 500 de Flask, une page HTML « Internal Server Error », laisse croire que le serveur est en panne. Il ne dit ni quel champ corriger, ni que c'est au client de le corriger.

**2. 404, 405 et 422.**
- 404 : l'adresse n'existe pas. L'ancienne route `/predict` a été remplacée par `/v1/predict`.
- 405 : l'adresse existe, mais pas avec cette méthode (un GET sur une route qui n'accepte que POST).
- 422 : l'adresse et la méthode sont bonnes, mais les données ne respectent pas le schéma (montant négatif, champ `pays` en trop). Le message dit pourquoi.

**3. Médianes de l'étape 6.** 115,7 ms quand le modèle est chargé une fois, 613,1 ms quand il est rechargé à chaque requête : 5,3 fois plus lent. Les 5 tests passent aussi avec `main_lent.py` (« 5 passed », vérifié). Ils ne contrôlent que le résultat (codes HTTP, probabilité 0,8899), et recharger le modèle ne change pas le résultat, seulement le temps. Il faut un test de performance pour le détecter : mesurer la latence (comme `charge.py`) et échouer au-dessus d'un seuil, par exemple une médiane de plus de 200 ms.

**4. Débits de l'étape 7.** 5 req/s avec 1 processus, 8 req/s avec 2 processus (médiane 3 678 ms contre 2 158 ms). Avec `--workers 2`, la limite de 60 requêtes par minute n'est plus exacte. Le compteur `appels` est une variable en mémoire, et chaque processus a la sienne. Une même clé peut donc obtenir jusqu'à 60 réponses par processus, soit jusqu'à 120 par minute, selon la façon dont les requêtes sont réparties. Il faut un compteur partagé (Redis, ou la passerelle).

**5. Une clé de 43 caractères en HTTP ?** Non. En HTTP, tout passe en clair : l'espion de l'étape 9 lit l'en-tête `X-API-Key` en entier, quelle que soit sa longueur, et peut ensuite la réutiliser. Il faut toujours combiner HTTPS (pour que personne ne lise la clé) et une clé forte et secrète (pour que personne ne la devine).

**6. Des millions d'essais de clé.** Il faut limiter aussi les échecs, avant même de vérifier la clé :
- compter les réponses 401 par adresse IP ;
- bloquer l'adresse (429), ou faire attendre de plus en plus longtemps, après quelques échecs, par exemple 10 par minute ;
- en production, une passerelle ou un pare-feu (WAF, fail2ban) s'en charge, avec une alerte sur les rafales de 401.

**7. .env dans .gitignore et dans .dockerignore.** `.gitignore` empêche la clé d'entrer dans l'historique Git, que tous ceux qui ont accès au dépôt peuvent lire, et d'où elle ne s'efface plus. `.dockerignore` empêche `COPY` de la mettre dans l'image : l'image est copiée et partagée, et n'importe qui peut lire ses fichiers. L'étape 11 le montre avec `docker history` et `printenv`. En production, la clé vient d'un coffre à secrets (Vault, coffre du fournisseur cloud, Secret Kubernetes) et elle est donnée au conteneur au démarrage, comme avec `--env-file`.

**8. nuit = 7, plus dangereux qu'une erreur 500.** Une erreur 500 se voit : le client sait que ça n'a pas marché, et une alerte peut se déclencher. Pour `nuit = 7`, le brouillon répond 200 avec une probabilité qui a l'air normale (0,8899), alors que la donnée n'a aucun sens. La mauvaise décision est prise sans que personne ne s'en aperçoive (bloquer ou laisser passer un paiement), et les statistiques et le suivi du modèle sont faussés.

**9. Le code ou le déploiement ?**
- **Assurées par le code de l'API :**
  - 2, la clé d'API (`verifier_cle`, `compare_digest`) ;
  - 4, la validation (schéma `Transaction`) ;
  - 5, la limite de débit (`limiter_debit`) ;
  - 6, les erreurs discrètes (pas de `debug=True`) ;
  - 8, le journal (ce qu'on écrit, et ce qu'on n'écrit pas).
- **Assurées par le déploiement :**
  - 1, HTTPS (certificat donné à uvicorn, ou serveur placé devant l'API) ;
  - 3, les secrets (`.env` hors de Git et de l'image, clé donnée au lancement ou par un coffre) ;
  - 7, le conteneur sans privilèges (`USER app` dans le Dockerfile).
- **Partagées entre les deux :**
  - 3 : le code se contente de lire `os.environ` ;
  - 5 : en production, la limite est souvent tenue par la passerelle, avec un compteur partagé.
