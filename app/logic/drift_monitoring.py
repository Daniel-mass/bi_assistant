# app/logic/drift_monitoring.py
from evidently.legacy.report import Report  # FIXED: Pointing to the legacy path
from evidently.legacy.metric_preset import DataDriftPreset
import pandas as pd

def check_customer_drift(reference_df, current_df):
    """
    Compares 'Old' behavior (Reference) to 'New' behavior (Current).
    """
    # Initialize the Evidently Report using the legacy API
    report = Report(metrics=[DataDriftPreset()])
    
    # Run the drift analysis
    report.run(reference_data=reference_df, current_data=current_df)
    
    # Save the drift report as HTML for our dashboard
    report.save_html("behavior_drift_report.html")
    
    # Return as dict for the Prefect/MLflow logs
    return report.as_dict()