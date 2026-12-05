import os, sys, json, time, statistics, joblib, pandas as pd
chemin = sys.argv[1] if len(sys.argv) > 1 else 'models/model.pkl'
m = joblib.load(chemin)
X = pd.read_csv('data/prepare/test.csv').drop(columns='fraude')
taille = os.path.getsize(chemin) / 1e6                      # taille en Mo
m.predict(X)                                                # premier appel : chauffe
t = []
for _ in range(20):                                         # 20 mesures, on garde la mediane
    d = time.perf_counter(); m.predict(X); t.append((time.perf_counter() - d) * 1000)
latence = statistics.median(t)                              # ms pour les 1 250 lignes
json.dump({'taille_mo': round(taille, 4), 'latence_ms': round(latence, 1)},
          open('reports/mesures.json', 'w'), indent=2)
print(f'taille : {taille:.4f} Mo | latence : {latence:.1f} ms pour {len(X)} lignes')
