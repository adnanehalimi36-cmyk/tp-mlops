from mlflow import MlflowClient
import mlflow; mlflow.set_tracking_uri('http://127.0.0.1:5000')
c = MlflowClient()
c.set_registered_model_alias('fraude', 'staging', 2)      # v2 en pre-production
c.set_registered_model_alias('fraude', 'production', 1)   # v1 en production
c.update_model_version('fraude', 1, description='meilleur F1 des trois (0.8669), mise en production au TP 3')
c.update_model_version('fraude', 2, description='candidate en pre-production (F1 0.8636)')
for a in ['staging', 'production']:
    v = c.get_model_version_by_alias('fraude', a)
    print(a, '->  version', v.version)
