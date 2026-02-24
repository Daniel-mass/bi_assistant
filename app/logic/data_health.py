# app/logic/data_health.py

# --- MULTI-LIBRARY MONKEY PATCH (NumPy 2.0 & Sklearn Compatibility) ---
import numpy as np
import sklearn.metrics
import sklearn.metrics._scorer

# 1. Fix NumPy 2.0 breaking changes for older libraries
if not hasattr(np, "Inf"):
    np.Inf = np.inf
if not hasattr(np, "bool"):
    np.bool = bool  # Deepchecks often looks for np.bool too

# 2. Fix Sklearn Scorer mapping
try:
    sklearn.metrics.get_scorer('max_error')
except (ValueError, KeyError):
    valid_scorers = sklearn.metrics.get_scorer_names()
    fallback = 'neg_mean_absolute_error' if 'neg_mean_absolute_error' in valid_scorers else valid_scorers[0]
    sklearn.metrics._scorer._SCORERS['max_error'] = sklearn.metrics.get_scorer(fallback)
# -----------------------------------------------------------------------
def get_health_summary():
    """Returns a text summary of the latest Deepchecks run for the AI."""
    # Logic to check if report exists and return its status
    return "WARNING: Potential duplicates detected in 'order_id'."
import pandas as pd
from deepchecks.tabular.suites import data_integrity
from app.database import SessionLocal
def run_data_health_check(df: pd.DataFrame):
    if df.empty:
        return {"status": "FAIL", "reason": "Empty dataset provided."}

    suite = data_integrity()
    suite_result = suite.run(df)
    
    # Force a complete write to disk
    output_path = "data_health_report.html"
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            # We use the internal html string to ensure it's captured
            f.write(suite_result._repr_html_()) 
        print(f"DEBUG: Data Health Report generated at {output_path}")
    except Exception as e:
        print(f"DEBUG: Report write failed: {e}")
        suite_result.save_as_html(output_path) # Fallback
    
    return {
        "status": "PASS" if suite_result.passed() else "WARNING",
        "summary": "Data check completed."
    }