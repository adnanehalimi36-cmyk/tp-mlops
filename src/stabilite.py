import pandas as pd, numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score
df=pd.read_csv('data/transactions.csv'); X,y=df.drop(columns='fraude'),df['fraude']
def f(seed,st):
    a,b,c,d=train_test_split(X,y,test_size=.25,random_state=seed,stratify=y if st else None)
    return f1_score(d,RandomForestClassifier(300,max_depth=12,random_state=42).fit(a,c).predict(b)),int(d.sum())
print('42 sans',f(42,False),'42 avec',f(42,True))
r=[f(s,True)[0] for s in range(10)]; print('stratifie, 10 graines',np.round(r,3),min(r),max(r),np.mean(r))
