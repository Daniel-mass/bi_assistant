#app/flows/bi_pipeline.py
from prefect import flow, task
from prefect.artifacts import create_markdown_artifact
from app.logic.data_health import run_data_health_check
from app.logic.forecasting import train_and_predict_revenue
import pandas as pd
from app.database import SessionLocal
from prefect.artifacts import create_image_artifact
@task(name="Data Integrity Audit")
def validate_data_task():
    with SessionLocal() as db:
        df = pd.read_sql("SELECT * FROM orders", db.bind)
    health = run_data_health_check(df)
    
    # NEW: Push Health Status to Prefect UI
    create_markdown_artifact(
        key="data-health-report",
        markdown=f"## Data Health: {health['status']}\n{health.get('message', 'No issues.')}",
        description="Deepchecks Integrity Result"
    )
    return health

@task(name="MLflow Forecasting")
def update_forecast_task():
    with SessionLocal() as db:
        # Use 'as y' so Prophet recognizes the values
        df = pd.read_sql("SELECT created_at::date as ds, SUM(amount) as y FROM orders GROUP BY ds", db.bind)
    result = train_and_predict_revenue(df)
    
    # NEW: Push MAPE to Prefect UI
    create_markdown_artifact(
        key="forecast-performance",
        markdown=f"## Prophet Model Accuracy\n**MAPE:** {result['mape']}%\n**Run ID:** {result['run_id']}",
        description="MLflow Tracking Integration"
    )
    return result
    # Inside update_forecast_task, after generating the plot:
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        fig_forecast.savefig(tmp.name)
        create_image_artifact(
        image_path=tmp.name,
        key="revenue-forecast-plot",
        description="7-Day Revenue Prediction Graph"
    )

@flow(name="Master BI Pipeline")
def bi_pipeline_flow():
    health = validate_data_task()
    if health["status"] != "FAIL":
        update_forecast_task()

if __name__ == "__main__":
    # To see today's run, execute this script while 'prefect server start' is running
    bi_pipeline_flow()