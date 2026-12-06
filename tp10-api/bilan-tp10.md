# TP 10 - Bilan

Adresse utilisee : http://127.0.0.1 (sous Windows, "localhost" essaie d'abord l'IPv6 ::1 et perd ~2 s par requete).
PC : 8 Go de memoire, moins de 1 Go libre pendant les mesures.

## Mesures (etapes 6 et 7)
| Mesure                          | req/s | mediane    | p95        |
|---------------------------------|-------|------------|------------|
| Modele charge une seule fois    | 8     | 115.7 ms   | 161.7 ms   |
| Modele recharge a chaque appel  | 1     | 613.1 ms   | 1494.9 ms  |
| 1 processus, 20 clients         | 5     | 3677.6 ms  | 9885.3 ms  |
| 2 processus, 20 clients         | 8     | 2157.8 ms  | 4142.7 ms  |

## Securite (etapes 9 a 16)
| Pratique             | Attaque            | Brouillon                                   | Version securisee                              |
|----------------------|--------------------|---------------------------------------------|------------------------------------------------|
| 1 HTTPS              | espion             | lit "X-API-Key: admin" et le dossier en clair | ne voit que des octets chiffres (16 03 01 ...) |
| 2 Cle d'API          | dictionnaire       | cle trouvee en 11 essais ('admin')          | 14 essais, tous 401                            |
| 3 Secrets            | docker history     | CLE_API = "admin" dans le code ; image mauvais : ENV API_KEY=k3y-ex3mple-2026 lu par history et printenv | cle lue dans l'environnement ; image securisee : 0 ligne, printenv vide |
| 4 Validation         | entrees piegees    | 3 x 200 (montant negatif, nuit = 7, champ en plus), 3 x 500 | 6 x 422                       |
| 5 Limite de debit    | 100 requetes       | 100 x 200 en 12.6 s                         | 53 x 200, 47 x 429 en 6.8 s                    |
| 6 Erreurs discretes  | montant = abc      | 500, 5592 caracteres (chemin, ligne, bibliotheques) ; corrige (debug=False) : 21 caracteres | 422, 151 caracteres |
| 7 Sans privileges    | touch dans models/ | root : modele_pirate.pkl cree               | app : Permission denied                        |
| 8 Journal            | lecture des logs   | cle=admin et dossier du client ecrits       | id, version, proba, duree ; 14 x 401, 6 x 422, 49 x 429 visibles ; cle jamais ecrite |
