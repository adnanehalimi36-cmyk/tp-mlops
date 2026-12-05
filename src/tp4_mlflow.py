"""TP 4 : copie dans MLflow les resultats des experiences DVC, lus dans Git (rien n'est reentraine)."""
import json, subprocess, mlflow, yaml
mlflow.set_tracking_uri('http://127.0.0.1:5000')
mlflow.set_experiment('tp4-dvc')
lire = lambda rev, f: subprocess.run(['git', 'show', f'{rev}:{f}'], capture_output=True, text=True, check=True).stdout
for rev in ['71396f3', '5f95c09', 'c9e2014', 'e39db72', 'd291e78']:
    p = yaml.safe_load(lire(rev, 'params.yaml'))['entrainement']
    m = json.loads(lire(rev, 'reports/metrics.json'))
    md5 = yaml.safe_load(lire(rev, 'data/transactions.csv.dvc'))['outs'][0]['md5']
    with mlflow.start_run(run_name=f"dvc-{p['n_estimators']}-{p['max_depth']}"):
        mlflow.log_params(p)
        mlflow.log_metrics(m)
        mlflow.set_tags({'auteur': 'Adnane Halimi', 'commit': rev, 'donnees_md5': md5, 'source': 'experience DVC'})
        for f in ['dvc.yaml', 'dvc.lock']:
            mlflow.log_text(lire(rev, f), f)
    print(rev, p, m, md5[:8])
