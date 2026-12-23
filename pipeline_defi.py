import subprocess, json, yaml, sys, os, joblib, pandas as pd, mlflow
from sklearn.metrics import f1_score
BINOME, MODELE = sys.argv[1], sys.argv[2]          # python pipeline_defi.py adnane-halimi models/defi.pkl
P = yaml.safe_load(open('params.yaml'))
# en salle : $env:MLFLOW_TRACKING_URI = 'http://IP_DU_PROF:5000'
mlflow.set_tracking_uri(os.environ.get('MLFLOW_TRACKING_URI', 'http://127.0.0.1:5000'))
mlflow.set_experiment('defi-tp2')
with mlflow.start_run(run_name=BINOME):
    subprocess.run([sys.executable, 'src/preparer.py'], check=True)
    if MODELE == 'models/defi.pkl':
        subprocess.run([sys.executable, 'src/entrainer_defi.py'], check=True)
    subprocess.run([sys.executable, 'src/mesurer.py', MODELE], check=True)
    te = pd.read_csv('data/prepare/test.csv')
    f1 = round(f1_score(te['fraude'], joblib.load(MODELE).predict(te.drop(columns='fraude'))), 4)
    mes = json.load(open('reports/mesures.json'))
    ok = (mes['taille_mo'] <= P['defi']['taille_max_mo']
          and mes['latence_ms'] <= P['defi']['latence_max_ms'])
    mlflow.log_param('modele', MODELE)
    mlflow.log_metrics({'f1': f1, **mes})
    mlflow.set_tags({'binome': BINOME, 'contraintes': 'ok' if ok else 'hors-contraintes'})
    print(f"{BINOME} : F1 {f1} | {mes['taille_mo']} Mo | {mes['latence_ms']} ms"
          f" | contraintes {'OK' if ok else 'NON respectees'}")
