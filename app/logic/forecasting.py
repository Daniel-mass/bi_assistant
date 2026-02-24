import pandas as pd
import numpy as np
from prophet import Prophet
from prophet.diagnostics import cross_validation, performance_metrics
from prophet.plot import plot_plotly, plot_components_plotly
import mlflow
import mlflow.prophet
import tempfile
import os

def train_and_predict_revenue(df: pd.DataFrame):
    if df is None or len(df) < 10: # Increased threshold for better validation
        return {"status": "FAIL", "reason": "Insufficient data for robust MLflow logging."}

    mlflow.set_experiment("BI_Revenue_Forecast")
    
    with mlflow.start_run() as run:
        # 1. Log Parameters (The "Ingredients")
        params = {
            "yearly_seasonality": False,
            "weekly_seasonality": True,
            "daily_seasonality": False,
            "changepoint_prior_scale": 0.05
        }
        mlflow.log_params(params)

        model = Prophet(**params)
        model.fit(df)
        
        # 2. Real Accuracy Calculation
        df_cv = cross_validation(model, initial='10 days', period='2 days', horizon='5 days')
        df_p = performance_metrics(df_cv)
        real_mape = float(df_p['mape'].mean() * 100) 
        
        # 3. Log Multiple Metrics
        mlflow.log_metric("mape", real_mape)
        mlflow.log_metric("rmse", float(df_p['rmse'].mean()))

        # 4. Save Interactive Plots as Artifacts (The "Visuals")
        # This makes MLflow NOT look dummy anymore.
        with tempfile.TemporaryDirectory() as tmp_dir:
            # Save Forecast Plot
            fig_forecast = model.plot(model.predict(model.make_future_dataframe(periods=7)))
            forecast_path = os.path.join(tmp_dir, "forecast_plot.png")
            fig_forecast.savefig(forecast_path)
            mlflow.log_artifact(forecast_path)

        # 5. Log the Model
        mlflow.prophet.log_model(model, artifact_path="model")

        if real_mape > 30.0:
            return {"status": "REJECTED", "reason": f"High Error ({real_mape:.2f}%)", "mape": real_mape}

        future = model.make_future_dataframe(periods=7)
        forecast = model.predict(future)
        forecast['ds'] = forecast['ds'].dt.strftime('%Y-%m-%d')
        predictions = forecast[['ds', 'yhat']].tail(7).to_dict('records')
        
        return {
            "status": "SUCCESS",
            "run_id": run.info.run_id, # Return the ID so we can link to it
            "mape": round(real_mape, 2),
            "forecast": predictions
        }