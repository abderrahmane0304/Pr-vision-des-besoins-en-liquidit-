import nbformat as nbf

nb = nbf.v4.new_notebook()

text_intro = """\
# Prévision des besoins en liquidité des GAB (ATM Cash Demand Forecasting)

L'objectif de ce projet est de prédire la demande quotidienne en argent liquide (cash) pour optimiser le remplissage des distributeurs (GAB).
Nous utiliserons :
1. **Prophet** (Meta) : un modèle classique très robuste pour les séries temporelles avec saisonnalité.
2. **TimeGPT** (Nixtla) : un modèle de fondation "Zero-Shot" spécialisé dans les séries temporelles.
"""

code_imports = """\
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from prophet import Prophet
from nixtla import NixtlaClient
from sklearn.metrics import mean_absolute_error, mean_squared_error
import os
from dotenv import load_dotenv

# Charger les variables d'environnement depuis le fichier .env
load_dotenv()

%matplotlib inline
import warnings
warnings.filterwarnings('ignore')
"""

text_data = """\
## 1. Chargement et Préparation des Données

Nous allons simuler l'import du dataset. Si le dataset local n'est pas trouvé dans le dossier `data/`, nous utiliserons une URL publique pour charger un échantillon de transactions ATM.
"""

code_data = """\
DATA_PATH = "data/NN5.csv"

# Si le fichier local existe, on le charge, sinon on récupère un dataset public d'exemple
if os.path.exists(DATA_PATH):
    print("Chargement des données locales...")
    df = pd.read_csv(DATA_PATH)
else:
    print("Fichier local non trouvé, téléchargement d'un échantillon depuis GitHub...")
    url = "https://raw.githubusercontent.com/anjalysam/ATM_Transaction-data_analysis-/main/atm%20bank%20dataset.csv"
    df = pd.read_csv(url)

print(df.head())
print(df.info())
"""

text_preprocess = """\
## 2. Prétraitement et Feature Engineering

Il est crucial de préparer la série temporelle. Nous allons :
- Agréger les données par jour (si ce n'est pas déjà le cas).
- Formater les dates.
- Gérer les valeurs manquantes.
"""

code_preprocess = """\
# Le dataset public contient des colonnes comme 'ATM Name', 'Transaction Date', 'Total amount Withdrawn'
# Adapté en fonction du dataset chargé

if 'Transaction Date' in df.columns:
    df['ds'] = pd.to_datetime(df['Transaction Date'], dayfirst=True, errors='coerce')
    df['y'] = df['Total amount Withdrawn']
    # On filtre sur un seul GAB pour simplifier la prédiction (par ex: "Big Street ATM")
    atm_name = df['ATM Name'].unique()[0]
    df_atm = df[df['ATM Name'] == atm_name].copy()
else:
    # Cas générique si autre dataset
    df['ds'] = pd.to_datetime(df.iloc[:, 0])
    df['y'] = pd.to_numeric(df.iloc[:, 1], errors='coerce')
    df_atm = df.copy()

# Agrégation quotidienne
df_daily = df_atm.groupby('ds')['y'].sum().reset_index()

# Suppression des jours sans transactions et imputation si nécessaire
df_daily = df_daily.dropna().sort_values('ds')

# Affichage interactif avec Plotly
fig = px.line(df_daily, x='ds', y='y', title='Série Temporelle des retraits au GAB')
fig.show()
"""

text_split = """\
## 3. Split Train / Test
On sépare les données chronologiquement. On va garder les 30 derniers jours pour l'évaluation.
"""

code_split = """\
horizon = 30
train = df_daily.iloc[:-horizon]
test = df_daily.iloc[-horizon:]

print(f"Taille de l'ensemble d'entraînement : {len(train)}")
print(f"Taille de l'ensemble de test : {len(test)}")
"""

text_prophet = """\
## 4. Modélisation : Prophet (Baseline)
Prophet est très efficace pour gérer plusieurs niveaux de saisonnalité (hebdomadaire, mensuelle, annuelle).
"""

code_prophet = """\
model_prophet = Prophet(daily_seasonality=False, yearly_seasonality=True, weekly_seasonality=True)
# On peut ajouter les jours fériés si on dispose d'une liste
model_prophet.fit(train)

# Création du dataframe futur
future = model_prophet.make_future_dataframe(periods=horizon)
forecast_prophet = model_prophet.predict(future)

# Tracé
fig_prophet = model_prophet.plot(forecast_prophet)
plt.title("Prévisions Prophet")
plt.show()

# Extraction des prédictions sur l'ensemble de test
preds_prophet = forecast_prophet.iloc[-horizon:]['yhat'].values
"""

text_timegpt = """\
## 5. Modélisation : TimeGPT (Modèle de Fondation par Nixtla)
TimeGPT est un LLM pour les séries temporelles. Il peut réaliser du forecasting "Zero-Shot" (sans fine-tuning).
> *Note : Assurez-vous d'avoir défini la variable d'environnement `NIXTLA_API_KEY` ou passez votre token directement.*
"""

code_timegpt = """\
# On récupère la clé API depuis les variables d'environnement (TIMEGPT_TOKEN ou NIXTLA_API_KEY)
api_key = os.environ.get('TIMEGPT_TOKEN') or os.environ.get('NIXTLA_API_KEY')

try:
    nixtla_client = NixtlaClient(api_key=api_key)
    # On vérifie si l'API est accessible
    _ = nixtla_client.validate_api_key()
    
    # Prévision zero-shot
    print("Appel de l'API TimeGPT...")
    timegpt_fcst = nixtla_client.forecast(
        df=train,
        h=horizon,
        time_col='ds',
        target_col='y',
        freq='D'
    )
    
    preds_timegpt = timegpt_fcst['TimeGPT'].values
    
    # Visualisation Nixtla
    nixtla_client.plot(df_daily, timegpt_fcst, time_col='ds', target_col='y')

except Exception as e:
    print(f"Erreur avec TimeGPT (Vérifiez votre clé API) : {e}")
    preds_timegpt = None
"""

text_eval = """\
## 6. Évaluation et Comparaison
Comparons les modèles en utilisant le Mean Absolute Error (MAE) et le Root Mean Squared Error (RMSE).
"""

code_eval = """\
def evaluate(y_true, y_pred, model_name):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    print(f"--- {model_name} ---")
    print(f"MAE  : {mae:.2f}")
    print(f"RMSE : {rmse:.2f}\\n")

evaluate(test['y'].values, preds_prophet, "Prophet")

if preds_timegpt is not None:
    evaluate(test['y'].values, preds_timegpt, "TimeGPT")
    
    # Tracé comparatif Plotly
    fig_comp = go.Figure()
    fig_comp.add_trace(go.Scatter(x=test['ds'], y=test['y'], mode='lines', name='Réel'))
    fig_comp.add_trace(go.Scatter(x=test['ds'], y=preds_prophet, mode='lines', name='Prophet'))
    fig_comp.add_trace(go.Scatter(x=test['ds'], y=preds_timegpt, mode='lines', name='TimeGPT'))
    fig_comp.update_layout(title="Comparaison des Prévisions sur l'ensemble de Test")
    fig_comp.show()
else:
    print("Impossible de comparer avec TimeGPT car les prédictions n'ont pas pu être générées.")
"""

nb['cells'] = [
    nbf.v4.new_markdown_cell(text_intro),
    nbf.v4.new_code_cell(code_imports),
    nbf.v4.new_markdown_cell(text_data),
    nbf.v4.new_code_cell(code_data),
    nbf.v4.new_markdown_cell(text_preprocess),
    nbf.v4.new_code_cell(code_preprocess),
    nbf.v4.new_markdown_cell(text_split),
    nbf.v4.new_code_cell(code_split),
    nbf.v4.new_markdown_cell(text_prophet),
    nbf.v4.new_code_cell(code_prophet),
    nbf.v4.new_markdown_cell(text_timegpt),
    nbf.v4.new_code_cell(code_timegpt),
    nbf.v4.new_markdown_cell(text_eval),
    nbf.v4.new_code_cell(code_eval)
]

with open('notebook_prevision_liquidite.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)
print("Notebook généré avec succès.")
