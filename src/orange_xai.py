"""TP 8, etape 12 : construit le workflow Orange Explain avec les vrais widgets.

A lancer avec l'environnement d'Orange, depuis la racine du projet :
    ~/orange-env/Scripts/python.exe src/orange_xai.py
Produit workflows/explication-tp8.ows et affiche les valeurs a relever.
"""
import os
import sys
import time
from pathlib import Path

import numpy as np
from AnyQt.QtCore import QCoreApplication, Qt
QCoreApplication.setAttribute(Qt.AA_ShareOpenGLContexts)
from AnyQt.QtWidgets import QApplication
from orangecanvas.registry import WidgetRegistry
from orangecanvas.utils import name_lookup as name_to_class
from orangewidget.workflow.discovery import WidgetDiscovery
from orangewidget.workflow.widgetsscheme import WidgetsScheme
import Orange.widgets
import orangecontrib.explain.widgets
from Orange.widgets.utils.domaineditor import Column

RACINE = Path.cwd()
app = QApplication(sys.argv)
registre = WidgetRegistry()
Orange.widgets.widget_discovery(WidgetDiscovery(registre))
WidgetDiscovery(registre).process_category_package(orangecontrib.explain.widgets)
types = {d.name: d for d in registre.widgets()}
schema = WidgetsScheme()
schema.title = 'explication-tp8'
noeuds = {}


def attendre(condition=lambda: True, delai=300, mini=0.5):
    debut = time.time()
    while time.time() - debut < mini or not condition():
        app.processEvents()
        time.sleep(0.01)
        if time.time() - debut > delai:
            raise TimeoutError('Orange n\'a pas termine a temps')


def poser(nom, x, y, titre=None, **reglages):
    if reglages:
        reglages['__version__'] = name_to_class(types[nom].qualified_name).settings_version
    cle = titre or nom
    noeuds[cle] = schema.new_node(types[nom], title=titre, position=(x, y),
                                  properties=reglages or None)
    return schema.widget_for_node(noeuds[cle])


def relier(a, sortie, b, entree):
    schema.new_link(noeuds[a], sortie, noeuds[b], entree)


def charger(widget, chemin, cible=None):
    widget.add_path(str(chemin))
    widget.source = widget.LOCAL_FILE
    widget.load_data()
    if cible:
        table = widget.domain_editor.model()
        ligne = [v[Column.name] for v in table.variables].index(cible)
        table.setData(table.index(ligne, Column.tpe), 'categorical')
        table.setData(table.index(ligne, Column.place), 'target')
        widget.apply_domain_edit()


# 2. File + Data Sampler (75 %, replicable, stratified)
f = poser('File', 60, 250)
charger(f, RACINE / 'data' / 'transactions.csv', 'fraude')
poser('Data Sampler', 230, 250, sampling_type=0, sampleSizePercentage=75,
      use_seed=True, stratify=True)
relier('File', 'Data', 'Data Sampler', 'Data')
# 3. Random Forest : 100 arbres, Replicable training
foret = poser('Random Forest', 420, 120, n_estimators=100, use_random_state=True)
relier('Data Sampler', 'Data Sample', 'Random Forest', 'Data')
# 4. Feature Importance, Explain Model, ICE (Model + Remaining Data)
fi = poser('Feature Importance', 650, 40)
em = poser('Explain Model', 650, 160, target_index=1)
ice = poser('ICE', 650, 280, target_index=1)
for w in ('Feature Importance', 'Explain Model', 'ICE'):
    relier('Random Forest', 'Model', w, 'Model')
    relier('Data Sampler', 'Remaining Data', w, 'Data')
# 5. Explain Prediction : Model, Background Data, Data (Mme Benali)
fb = poser('File', 420, 420, titre='File (Mme Benali)')
charger(fb, RACINE / 'data' / 'benali.csv')
ep = poser('Explain Prediction', 650, 400, target_index=1)
relier('Random Forest', 'Model', 'Explain Prediction', 'Model')
relier('Data Sampler', 'Data Sample', 'Explain Prediction', 'Background Data')
relier('File (Mme Benali)', 'Data', 'Explain Prediction', 'Data')

# 6. classe cible 1 partout, ICE sur le montant
res_ep = lambda: getattr(ep, '_OWExplainPrediction__results', None)
attendre(lambda: res_ep() is not None and fi.results is not None and ice.model is not None,
         mini=5)
for w in (em, ice, ep):
    w.target_index = 1
ice.feature = ice.data.domain['montant']
ice._OWICE__on_feature_changed() if hasattr(ice, '_OWICE__on_feature_changed') else None
attendre(mini=5)

# 7. Valeurs a relever
r = res_ep()
noms = [a.name for a in r.transformed_data.domain.attributes]
vals = r.values[1][0, :]
print('Explain Prediction (Mme Benali), classe 1')
print('  prediction    :', round(float(r.predictions[0, 1]), 2))
print('  valeur de base:', round(float(r.base_value[1]), 2))
for i in np.argsort(-np.abs(vals)):
    print(f'  {noms[i]:12s}: {vals[i]:+.2f}')
x = fi.results.x.mean(axis=1)
print('Feature Importance (', fi.controls.score_index.currentText()
      if hasattr(fi.controls, 'score_index') else 'score', ',', fi.n_repeats, 'permutations )')
for i in np.argsort(-x):
    print(f'  {fi.results.names[i]:12s} {x[i]:.3f}')

(RACINE / 'workflows').mkdir(exist_ok=True)
schema.sync_node_properties()
with open(RACINE / 'workflows' / 'explication-tp8.ows', 'wb') as fic:
    schema.save_to(fic, pretty=True, pickle_fallback=True)
print('workflow :', len(schema.nodes), 'widgets,', len(schema.links), 'liens')
sys.stdout.flush()
os._exit(0)
