# TP 11 - Projet fraude : modèle, API REST, applications web et mobile

Adnane Halimi, 5IASD

L'API sert le modèle. Le site Django et l'application mobile l'appellent. Le site Flask, lui, charge le modèle directement : c'est la comparaison demandée par le TP.

| Dossier | Rôle | Port |
|---|---|---|
| `api/` | API FastAPI, clé d'API, CORS, Dockerfile | 8000 |
| `web_flask/` | site Flask, modèle dans le site | 5000 |
| `web_django/` | site Django, appelle l'API et garde l'historique | 8080 |
| `app_mobile/` | application React Native (Expo) | 8081 |
| `muet.py` | faux serveur qui ne répond jamais (test du délai) | 8998 |

Résultats des tests : `bilan-tp11.md`. Sorties brutes : `journaux/`. Captures : `captures/`.

## 1. Installer (PowerShell, depuis ce dossier)

Il faut Python 3.12, Node.js 22 ou plus récent, et Docker Desktop.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r api/requirements.txt -r requirements-web.txt
```

Créer ensuite le fichier `api/.env`. Il n'est jamais commité.

```powershell
@'
import secrets
open('api/.env', 'w', newline='\n').write('API_KEY=cle-app-mobile-tp11\n'
    'ORIGINES_WEB=http://localhost:8081,http://localhost:8082\n'
    'DJANGO_SECRET_KEY=' + secrets.token_urlsafe(50) + '\n')
'@ | python -
```

`cle-app-mobile-tp11` est la clé d'essai donnée par le sujet. Elle est visible dans l'application mobile : ce n'est pas un secret.

## 2. Lancer l'API

```powershell
cd api
uvicorn api.main:app --host 0.0.0.0 --port 8000 --env-file .env
```

Ou dans un conteneur, depuis la racine du projet :

```powershell
docker build -t fraude-api:tp11 api
docker run -d --name fraude-tp11 -p 8000:8000 --env-file api/.env fraude-api:tp11
```

Vérifier, depuis `api/` : `python verifier_cors.py`. Les ports 8081 et 8082 sont autorisés, 9999 est refusé. Après une modification de `.env`, redémarrer l'API ; pour le conteneur, le supprimer (`docker rm -f fraude-tp11`) puis relancer `docker run`.

## 3. Lancer les sites web

```powershell
flask --app web_flask/app run --port 5000
```

```powershell
cd web_django
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 8080
```

L'historique est sur http://localhost:8080/admin/.

## 4. Lancer l'application mobile

```powershell
cd app_mobile
npm ci
node --no-warnings essai.mjs   # couche service, sans écran (lancer aussi python muet.py)
npm run web                    # http://localhost:8081
```

L'adresse et la clé de l'API sont dans `app_mobile/src/config.js`. Pour un téléphone sur le même wifi, remplacer `localhost` par l'adresse IP du PC, puis lancer `npx expo start` et scanner le code QR avec Expo Go.

## Contrat

- `POST /v1/predict`, avec la clé dans l'en-tête `X-API-Key`
- Envoi : `{montant, anciennete, freq_24h, nuit}`
- Réponse : `{fraude, probabilite, version_modele, id_requete}`
- Test : Mme Benali (1800, 30, 4, 1) donne 0,8899
