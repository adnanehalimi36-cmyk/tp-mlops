# TP 7 : Prefect, Node-RED et intégration continue

| | Prefect (orchestrateur) | Node-RED (low-code) | Chaîne d'intégration continue (GitHub Actions, GitLab CI) |
|---|---|---|---|
| Ce qui déclenche l'exécution | une planification (cron du lundi 6 h), un clic sur Quick run, un appel à son API | un événement : un bouton, une minuterie (toutes les 10 s), une erreur reçue | un `git push` ou une demande de fusion |
| Qui peut la modifier | une personne qui écrit du Python (`flow_mlops.py`) | une personne du métier, à la souris dans l'éditeur | l'équipe de développement, dans un fichier YAML du dépôt |
| En cas d'échec | réessais (2 sur la tâche du pipeline), état Failed en rouge, tâche fautive et journal visibles dans l'interface | le nœud catch récupère l'erreur, qui peut déclencher une alerte et un journal (`reports/alertes.log`) | la vérification est en rouge et le code n'est pas fusionné |
| Comment on la versionne | le fichier Python dans Git | export `nodered/flows.json` dans Git | le fichier YAML dans Git |
| Pour quel type de tâche | traitements récurrents et longs : réentraînement, rapports | brancher des traitements sur des événements, surveiller, alerter | vérifier le code à chaque changement : tests, qualité, construction |

Conclusion : Prefect exécute et surveille des traitements récurrents écrits en Python. Node-RED branche ces traitements sur des événements, sans code. Une chaîne d'intégration continue vérifie le code à chaque modification. Les trois sont complémentaires.

Ce que j'ai observé : l'exécution planifiée et l'exécution lancée par le bouton passent par le même déploiement et le même worker. Si le worker est arrêté, l'exécution reste « Scheduled » et rien ne s'affiche en rouge. Il faut donc aussi surveiller que le worker tourne.
