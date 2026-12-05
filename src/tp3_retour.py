from mlflow import MlflowClient
import mlflow, pandas as pd
mlflow.set_tracking_uri('http://127.0.0.1:5000')
c = MlflowClient()
X = pd.DataFrame([{'montant': 8500.0, 'anciennete': 3, 'freq_24h': 9, 'nuit': 1}])
for version in (2, 1):                                    # promotion de la v2, puis retour arriere
    c.set_registered_model_alias('fraude', 'production', version)
    v = c.get_model_version_by_alias('fraude', 'production').version
    print('production = version', v, '| servi :', mlflow.pyfunc.load_model('models:/fraude@production').predict(X))
