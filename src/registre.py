import mlflow
from mlflow import MlflowClient
mlflow.set_tracking_uri('http://127.0.0.1:5000')
# etape 5 : la meilleure execution entre au registre avec l'alias production
best = mlflow.search_runs(experiment_names=['tp1-decouverte'],
                          filter_string="attributes.status = 'FINISHED'",
                          order_by=['metrics.f1_test DESC'], max_results=1).iloc[0]
print('meilleure execution :', best['tags.mlflow.runName'], '| F1', round(best['metrics.f1_test'], 4))
mv = mlflow.register_model(f'runs:/{best.run_id}/model', 'fraude-tp1')
MlflowClient().set_registered_model_alias('fraude-tp1', 'production', mv.version)
print('version', mv.version, 'promue en production')
