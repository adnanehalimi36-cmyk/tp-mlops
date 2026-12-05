import joblib,time,statistics as st,pandas as pd
X=pd.read_csv('data/prepare/test.csv').drop(columns='fraude')
m={'base':joblib.load('models/model.pkl'),'defi':joblib.load('models/defi.pkl')}
t={k:[] for k in m}
for i in range(31):
    for k in m:
        a=time.perf_counter(); m[k].predict(X); t[k].append((time.perf_counter()-a)*1000)
print('latence alternee, mediane de 30 :',{k:round(st.median(v[1:]),1) for k,v in t.items()},'ms')
