import pandas as pd
import numpy as np
from app.logic.data_health import run_data_health_check
from app.logic.forecasting import train_and_predict_revenue
from app.logic.drift_monitoring import check_customer_drift
from prefect import flow, task

# 1. Mock Data Generation (Simulating "Old" vs "New" behavior)
def get_mock_data():
    dates = pd.date_range(start='2026-01-01', periods=30)
    # Reference data (Normal behavior)
    ref_df = pd.DataFrame({
        'order_date': dates,
        'revenue': np.random.normal(1000, 100, 30),
        'customer_id': np.random.randint(1, 100, 30)
    })
    # Current data (Simulating a "Drift" - higher revenue/behavior change)
    cur_df = pd.DataFrame({
        'order_date': pd.date_range(start='2026-02-01', periods=30),
        'revenue': np.random.normal(1500, 200, 30), # Shifted Mean
        'customer_id': np.random.randint(1, 100, 30)
    })
    return ref_df, cur_df

@task(name="Phase 2: Health Check")
def health_task(df):
    return run_data_health_check(df)

@task(name="Phase 3: MLflow Forecast")
def forecast_task(df):
    return train_and_predict_revenue(df)

@task(name="Monitoring: Evidently Drift")
def drift_task(ref, cur):
    return check_customer_drift(ref, cur)

@flow(name="Master_BI_Validation")
def integration_flow():
    print("🚀 Starting Master Integration Test...")
    ref_df, cur_df = get_mock_data()

    # Test Phase 2
    print("\n--- Testing Phase 2 (Deepchecks) ---")
    health = health_task(cur_df)
    print(f"✅ Health Status: {health['status']}")

    # Test Phase 3
    print("\n--- Testing Phase 3 (MLflow/Prophet) ---")
    forecast = forecast_task(cur_df)
    print(f"✅ Forecast Status: {forecast['status']}")

    # Test Monitoring
    print("\n--- Testing Monitoring (Evidently) ---")
    drift = drift_task(ref_df, cur_df)
    print("✅ Drift Report Generated.")

if __name__ == "__main__":
    integration_flow()