"""TP 5, partie A : construit le workflow Orange avec les vrais widgets.

A lancer avec l'environnement d'Orange, depuis la racine du projet :
    ~/orange-env/Scripts/python.exe src/orange_workflow.py
Produit workflows/fraude-tp5.ows, models/fraude-gb.pkcls et les captures
reports/orange_*.png.
"""
import sys
import time
from pathlib import Path

from AnyQt.QtCore import QCoreApplication, Qt
QCoreApplication.setAttribute(Qt.AA_ShareOpenGLContexts)
from AnyQt.QtWidgets import QApplication, QPushButton
from orangecanvas.document.schemeedit import SchemeEditWidget
from orangecanvas.registry import WidgetRegistry
from orangecanvas.utils import name_lookup as name_to_class
from orangewidget.workflow.discovery import WidgetDiscovery
from orangewidget.workflow.widgetsscheme import WidgetsScheme
import Orange.widgets
from Orange.widgets.utils.domaineditor import Column

RACINE = Path.cwd()
CAPTURES = RACINE / 'reports'

app = QApplication(sys.argv)
registre = WidgetRegistry()
Orange.widgets.widget_discovery(WidgetDiscovery(registre))
types = {d.name: d for d in registre.widgets()}
schema = WidgetsScheme()
schema.title = 'fraude-tp5'
noeuds = {}


def attendre(condition=lambda: True, delai=180, mini=0.5):
    """Laisse Orange travailler jusqu'a ce que la condition soit vraie."""
    debut = time.time()
    while time.time() - debut < mini or not condition():
        app.processEvents()
        time.sleep(0.01)
        if time.time() - debut > delai:
            raise TimeoutError('Orange n\'a pas termine a temps')


def poser(nom, x, y, **reglages):
    if reglages:                                     # sinon Orange croit lire un vieux fichier
        reglages['__version__'] = name_to_class(types[nom].qualified_name).settings_version
    noeuds[nom] = schema.new_node(types[nom], position=(x, y), properties=reglages or None)
    return schema.widget_for_node(noeuds[nom])


def relier(a, sortie, b, entree):
    schema.new_link(noeuds[a], sortie, noeuds[b], entree)


def capturer(widget, fichier, largeur, hauteur):
    widget.setAttribute(Qt.WA_DontShowOnScreen)      # dessine sans ouvrir de fenetre
    widget.resize(largeur, hauteur)
    widget.show()
    attendre(mini=1.5)
    for bouton in widget.findChildren(QPushButton):   # ferme les bandeaux d'aide
        if bouton.text() == 'Ok, got it' and bouton.isVisible():
            bouton.click()
    attendre(mini=1)
    widget.grab().save(str(CAPTURES / fichier))
    widget.hide()


def scores(titre):
    print(titre)
    modele = tests.score_table.view.model()
    vue = tests.score_table.view
    visibles = [c for c in range(modele.columnCount()) if not vue.isColumnHidden(c)]
    entetes = [str(modele.headerData(c, Qt.Horizontal)) for c in visibles]
    print('  ' + ' | '.join(entetes))
    for ligne in range(modele.rowCount()):
        valeurs = [modele.index(ligne, c).data() for c in visibles]
        print('  ' + ' | '.join(f'{v:.3f}' if isinstance(v, float) else str(v) for v in valeurs))


def tests_finis():
    return (len(tests.learners) == 5
            and all(s.results is not None for s in tests.learners.values())
            and not tests.isBlocking() and not tests.isInvalidated())


# --- Etape 4 : donnees et cible -------------------------------------------
fichier = poser('File', 60, 250)
fichier.add_path(str(RACINE / 'data' / 'transactions.csv'))
fichier.source = fichier.LOCAL_FILE
fichier.load_data()
table = fichier.domain_editor.model()
ligne = [v[Column.name] for v in table.variables].index('fraude')
table.setData(table.index(ligne, Column.tpe), 'categorical')
table.setData(table.index(ligne, Column.place), 'target')
fichier.apply_domain_edit()
poser('Data Table', 60, 420)
relier('File', 'Data', 'Data Table', 'Data')

# --- Etape 5 : partage 75/25 et cinq modeles ------------------------------
poser('Data Sampler', 230, 250, sampling_type=0, sampleSizePercentage=75,
      use_seed=True, stratify=True)
relier('File', 'Data', 'Data Sampler', 'Data')
tests = poser('Test and Score', 620, 250, resampling=5)          # 5 = test on test data
relier('Data Sampler', 'Data Sample', 'Test and Score', 'Data')
relier('Data Sampler', 'Remaining Data', 'Test and Score', 'Test Data')
MODELES = ['Logistic Regression', 'kNN', 'Tree', 'Random Forest', 'Gradient Boosting']
for i, nom in enumerate(MODELES):
    reglages = {'use_random_state': True} if nom == 'Random Forest' else {}
    poser(nom, 420, 20 + 110 * i, **reglages)
    relier(nom, 'Learner', 'Test and Score', 'Learner')
attendre(tests_finis, mini=3)
tests.class_selection = '1'                                      # la classe fraude
tests._on_target_class_changed()
attendre(tests_finis, mini=1)
capturer(fichier, 'orange_file.png', 620, 680)
scores('Etape 5 - avant amelioration')
capturer(tests, 'orange_test_score_avant.png', 900, 760)

# --- Etape 6 : normalisation pour kNN, 100 arbres pour la foret -----------
preproc = poser('Preprocess', 250, 60, storedsettings={
    'name': '', 'preprocessors': [('orange.preprocess.scale', {'method': 2})]})
relier('Preprocess', 'Preprocessor', 'kNN', 'Preprocessor')
foret = schema.widget_for_node(noeuds['Random Forest'])
foret.n_estimators = 100
foret.settings_changed()
attendre(tests_finis, mini=5)
scores('Etape 6 - apres amelioration')
capturer(tests, 'orange_test_score_apres.png', 900, 760)

matrice = poser('Confusion Matrix', 800, 180)
relier('Test and Score', 'Evaluation Results', 'Confusion Matrix', 'Evaluation Results')
roc = poser('ROC Analysis', 800, 340)
relier('Test and Score', 'Evaluation Results', 'ROC Analysis', 'Evaluation Results')
attendre(lambda: matrice.results is not None and roc.results is not None, mini=2)
matrice.selected_learner = [MODELES.index('Gradient Boosting')]
matrice._learner_changed()
roc.target_index = 1
roc._on_target_changed()
capturer(matrice, 'orange_matrice.png', 720, 420)
capturer(roc, 'orange_roc.png', 900, 560)
resultats = matrice.results
pred = resultats.predicted[MODELES.index('Gradient Boosting')]
for reel in (0, 1):
    print(f'  reel {reel} :', [int(((resultats.actual == reel) & (pred == p)).sum()) for p in (0, 1)])

# --- Modele sur disque, predictions, workflow -----------------------------
relier('Data Sampler', 'Data Sample', 'Gradient Boosting', 'Data')
sauver = poser('Save Model', 620, 480)
relier('Gradient Boosting', 'Model', 'Save Model', 'Model')
attendre(lambda: sauver.data is not None, mini=2)
sauver.filename = str(RACINE / 'models' / 'fraude-gb.pkcls')
sauver.save_file()
poser('Predictions', 620, 590)
relier('Gradient Boosting', 'Model', 'Predictions', 'Predictors')
relier('Data Sampler', 'Remaining Data', 'Predictions', 'Data')
attendre(mini=3)

(RACINE / 'workflows').mkdir(exist_ok=True)
schema.sync_node_properties()
with open(RACINE / 'workflows' / 'fraude-tp5.ows', 'wb') as f:
    schema.save_to(f, pretty=True, pickle_fallback=True)

editeur = SchemeEditWidget()
editeur.setRegistry(registre)
editeur.setScheme(schema)
capturer(editeur, 'orange_workflow.png', 1150, 800)
print('modele   :', (RACINE / 'models' / 'fraude-gb.pkcls').stat().st_size, 'octets')
print('workflow :', len(schema.nodes), 'widgets,', len(schema.links), 'liens')
sys.stdout.flush()
import os
os._exit(0)                                                      # fermeture rapide de Qt
