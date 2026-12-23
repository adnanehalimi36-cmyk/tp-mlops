# TP 11 - Synthèse : applications web et mobile pour le modèle

Machine : mon PC Windows 11 (8 Go de mémoire), le 23/12/2026 de 15 h 49 à 16 h 09 ; Python 3.12.10, Node 22.13.1, Docker Desktop 29.10.1. Parcours mobile : React Native (Expo), testé dans le navigateur Edge (écran de 390 x 700). Projet : dossier tp11-projet, bilan détaillé dans tp11-projet/bilan-tp11.md, journaux bruts dans tp11-projet/journaux/pc_windows/.

## Écarts avec le sujet

- Le port 5000 était tenu par un ancien serveur MLflow bloqué : Flask v1 a tourné sur le port 5050 et Flask v2 sur le port 5051, sans changer le code.
- Les formulaires ont été remplis et envoyés par un navigateur Edge piloté par un script (vrais clics de souris), pour avoir les mêmes captures à chaque essai.
- Tests 3 et 5 : un premier essai, avec config.js changé pendant qu'Expo tournait, gardait l'ancienne configuration. Ces résultats n'ont pas été gardés ; Expo a été relancé avec --clear après chaque changement.
- Le test 8 (mode avion sur un vrai téléphone) : non réalisé à la date de ce compte rendu.
- La construction de l'image Docker a pris 6,9 s parce que les couches pip install étaient déjà dans le cache de Docker sur mon PC.

## Résultats

| Étape | Test | Résultat sur mon PC |
|---|---|---|
| 2 | API sans ORIGINES_WEB | origines web autorisées : AUCUNE ; 8081, 8082 et 9999 refusées (400) |
| 2 | API avec .env | health 200 ; Benali 0.8899 ; mauvaise clé 401 ; montant=-5 422 ; 8081 et 8082 autorisées, 9999 refusée |
| 4 | Flask v1, montant -5 | Transaction normale : probabilite 0.0011 (absurde) |
| 5 | Flask v2, montant -5 | Valeur hors bornes : montant |
| 5 | Flask v1 et v2, Benali | 0.8899 |
| 9 | Django, Benali | Fraude probable, 0,8899, modèle 1.0.0, référence 1d7e2e77 |
| 9 | Django, -5 (serveur) | Assurez-vous que cette valeur est supérieure ou égale à 0.01. |
| 9 | Django, 250/84/1/jour et 12000/2/15/nuit | 0,0 (3c4b3700) et 1,0 (9068ee43) |
| 9 | Django, API arrêtée | Service de prediction indisponible, reessayez plus tard. |
| 12 | couche service, 5 cas | 0.8899 en 287 ms ; invalides ; non autorisée ; pas de connexion ; ne répond pas après 3 012 ms |
| 15 | conteneur fraude-tp11 | Benali 0.8899 ; whoami : app ; image 691 Mo sur le disque |
| 16 | trace | application dd34944d et Django d12065c8, retrouvées dans docker logs |
| 17 | plan de tests | tests 1 à 7 conformes ; test 8 non réalisé |

## Réponses aux questions

**1. Pourquoi le modèle ne proteste-t-il pas devant un montant de -5 ? Où vérifie-t-on maintenant les données ?** Le modèle ne fait que des calculs sur des nombres : il n'a aucune idée de ce qu'est un montant réel. -5 est un nombre comme un autre, il donne donc une probabilité (0.0011 dans mon essai). La vérification se fait maintenant à trois endroits : dans le formulaire (bornes du navigateur et de Flask v2, forms.py de Django), dans la couche service de l'application mobile, et surtout dans l'API (bornes Pydantic, réponse 422), qui reste la dernière barrière pour tous les clients.

**2. Flask charge model.pkl, Django appelle l'API. Que se passe-t-il quand un nouveau modèle est livré ?** Avec Flask, il faut copier le nouveau model.pkl dans le site et le redémarrer ; chaque application qui a sa copie doit être mise à jour, avec le risque d'avoir deux versions en même temps. Avec Django, on change seulement l'API : le site, l'application mobile et les autres clients reçoivent la nouvelle version sans être touchés, et la version du modèle est renvoyée dans chaque réponse.

**3. Rôle des fichiers de Django ; que garde la base que le journal ne garde pas ?** models.py décrit la table Verification ; forms.py décrit le formulaire et ses bornes ; views.py reçoit la requête, vérifie le formulaire, appelle l'API et enregistre le résultat ; urls.py relie les adresses aux vues (page de contrôle, admin) ; admin.py affiche l'historique dans l'administration. La base garde le dossier complet (montant, ancienneté, opérations, nuit, probabilité, verdict, date) ; le journal de l'API ne garde que la référence, la version, la probabilité et la durée. C'est voulu : l'API sert tout le monde et ne doit pas stocker de données personnelles ; c'est l'application métier qui garde son historique, et la référence permet de faire le lien.

**4. Pourquoi CORS pour le navigateur et pas pour Django ou le téléphone ? Et une page sur le port 8090 ?** C'est le navigateur qui applique CORS : une page venant de localhost:8081 qui appelle localhost:8000 change d'origine, et le navigateur demande d'abord à l'API si cette origine est permise (requête OPTIONS). Django appelle l'API depuis le serveur, et l'application sur téléphone n'est pas une page web : aucun navigateur ne fait ce contrôle. Pour une page sur le port 8090, on ajoute http://localhost:8090 dans ORIGINES_WEB du fichier .env et on relance l'API, sans toucher au code.

**5. localhost dans l'émulateur Android, 10.0.2.2, kIsWeb, vrai téléphone ?** Dans l'émulateur, localhost désigne l'émulateur lui-même, pas le PC ; 10.0.2.2 est l'adresse spéciale qui mène au PC. Dans Chrome sur le PC, 10.0.2.2 ne mène nulle part, d'où l'échec. kIsWeb (Flutter) permet de choisir localhost quand l'application tourne dans le navigateur et 10.0.2.2 dans l'émulateur. Dans mon parcours React Native, l'adresse est dans src/config.js. Pour un vrai téléphone sur le même wifi, on met l'adresse IP du PC, chez moi http://172.22.50.56:8000.

**6. Pourquoi tester la couche service avant l'écran ? Et le cas 5 sans délai ?** On vérifie que les appels et les messages sont justes sans écran, en quelques secondes, et une erreur trouvée ensuite vient forcément de l'écran. Sans délai d'attente, au cas 5 (serveur muet) l'appel ne finirait jamais : la roue tournerait sans fin et l'utilisateur n'aurait aucun message. Avec le délai de 3 s, le message est arrivé après 3 012 ms.

**7. Les quatre états de l'écran ; pourquoi désactiver le bouton ?** Repos (formulaire), chargement (roue, bouton désactivé), résultat (verdict, probabilité, version, référence) et erreur (message clair). Le bouton est désactivé pendant l'appel pour éviter les doubles envois : plusieurs clics créeraient plusieurs prédictions, plusieurs lignes dans le journal et pourraient atteindre la limite de 60 requêtes par minute.

**8. Pourquoi l'API a-t-elle pu passer d'uvicorn à un conteneur sans modifier les applications ?** Les applications ne connaissent que le contrat (adresse, en-tête X-API-Key, champs envoyés et renvoyés). Le conteneur publie le même port 8000 et lit le même fichier .env : pour les clients, rien ne change.

**9. La clé est dans .env pour Django mais écrite dans l'application mobile. Quand reste-t-elle secrète ? Que faire pour le grand public ?** Elle reste secrète seulement si personne d'autre ne reçoit l'application (usage interne, appareils de la banque). Toute application distribuée peut être décompilée et la clé lue. Pour le grand public, il faut une vraie connexion de l'utilisateur (compte et jeton à durée courte, par exemple OAuth), une clé par utilisateur révocable, la limite de requêtes et, si besoin, un serveur intermédiaire qui garde la clé.

**10. Que changer avant de publier, côté API et côté application, puisqu'Android refuse le HTTP en clair ?** Côté API : la servir en HTTPS avec un vrai certificat (nom de domaine, comme au TP 10), derrière un serveur public. Côté application : remplacer l'adresse http://IP_DU_POSTE:8000 par l'adresse https, ne pas autoriser le trafic en clair dans la configuration Android, et livrer une version de production signée.
