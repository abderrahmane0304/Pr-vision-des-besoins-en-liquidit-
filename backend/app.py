import os
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from prophet import Prophet
from typing import List, Dict, Any

app = FastAPI(title="Liquidity Forecasting API")

# Allow CORS for local frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ForecastRequest(BaseModel):
    horizon: int = 30

def load_and_preprocess_data():
    # If starting from root directory, path is "data/NN5.csv"
    # If starting from backend directory, path is "../data/NN5.csv"
    data_path = "data/NN5.csv"
    if not os.path.exists(data_path):
        data_path = "../data/NN5.csv"
        
    if os.path.exists(data_path):
        df = pd.read_csv(data_path)
    else:
        # Fallback to public dataset
        url = "https://raw.githubusercontent.com/anjalysam/ATM_Transaction-data_analysis-/main/atm%20bank%20dataset.csv"
        df = pd.read_csv(url)
        
    if 'Transaction Date' in df.columns:
        df['ds'] = pd.to_datetime(df['Transaction Date'], dayfirst=True, errors='coerce')
        df['y'] = df['Total amount Withdrawn']
        atm_name = df['ATM Name'].unique()[0]
        df_atm = df[df['ATM Name'] == atm_name].copy()
    else:
        df['ds'] = pd.to_datetime(df.iloc[:, 0])
        df['y'] = pd.to_numeric(df.iloc[:, 1], errors='coerce')
        df_atm = df.copy()

    df_daily = df_atm.groupby('ds')['y'].sum().reset_index()
    df_daily = df_daily.dropna().sort_values('ds')
    return df_daily

@app.get("/api/data")
def get_historical_data():
    try:
        df = load_and_preprocess_data()
        # Convert datetime to string for JSON serialization
        df['ds'] = df['ds'].dt.strftime('%Y-%m-%d')
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/forecast")
def get_forecast(req: ForecastRequest):
    try:
        df = load_and_preprocess_data()
        
        # Train Prophet model
        model = Prophet(daily_seasonality=False, yearly_seasonality=True, weekly_seasonality=True)
        model.fit(df)
        
        # Forecast
        future = model.make_future_dataframe(periods=req.horizon)
        forecast = model.predict(future)
        
        # We only want the future predictions
        future_forecast = forecast.tail(req.horizon)
        
        result = pd.DataFrame({
            'ds': future_forecast['ds'].dt.strftime('%Y-%m-%d'),
            'yhat': future_forecast['yhat'],
            'yhat_lower': future_forecast['yhat_lower'],
            'yhat_upper': future_forecast['yhat_upper']
        })
        
        return result.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
