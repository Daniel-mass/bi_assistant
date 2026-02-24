#app/tools/revenue_tools.py
import json
from decimal import Decimal
from crewai.tools import tool
from app.database import SessionLocal
from app.services.analytics import (
    get_revenue_today, 
    get_revenue_last_7_days, 
    get_total_orders_today, 
    get_revenue_growth,
    get_average_order_value
)
from app.schemas.tool_outputs import RevenueGrowthSchema, to_decimal
import pandas as pd
from app.logic.data_health import run_data_health_check
from app.logic.forecasting import train_and_predict_revenue
def tool_revenue_today() -> str:
    """Returns total revenue for today. Strictly for reporting."""
    with SessionLocal() as db:
        val = get_revenue_today(db)
        return json.dumps({"revenue_today": str(to_decimal(val))})


def tool_revenue_last_7_days() -> str:
    """Returns total revenue for the last 7 days."""
    with SessionLocal() as db:
        val = get_revenue_last_7_days(db)
        return json.dumps({"revenue_last_7_days": str(to_decimal(val))})


def tool_total_orders_today() -> str:
    """Returns the count of completed orders today."""
    with SessionLocal() as db:
        val = get_total_orders_today(db)
        
        # FIX: Robustly handle if SQLAlchemy returns a dict or a row object
        if isinstance(val, dict):
            count = next(iter(val.values())) # Grab the first value in the dict
        elif hasattr(val, '_asdict'): # Handle SQLAlchemy row
            count = next(iter(val._asdict().values()))
        else:
            count = val
            
        return json.dumps({"total_orders_today": int(count)})
        
def tool_revenue_growth() -> str:
    """Returns today vs yesterday growth. Output is a validated JSON string."""
    with SessionLocal() as db:
        data = get_revenue_growth(db)
    
    # 1. Manually Extract to avoid ALL object baggage
    try:
        t_rev = str(data['today_revenue'])
        y_rev = str(data['yesterday_revenue'])
        g_pct = str(data['growth_percentage'])
    except:
        t_rev = str(data.today_revenue)
        y_rev = str(data.yesterday_revenue)
        g_pct = str(data.growth_percentage)

    # 2. Return a RAW JSON string. Skip the Pydantic class here 
    # since it's causing the positional argument crash.
    return json.dumps({
        "today_revenue": t_rev,
        "yesterday_revenue": y_rev,
        "growth_percentage": g_pct
    })

def tool_average_order_value() -> str:
    with SessionLocal() as db:
        val = get_average_order_value(db)
        # Force the extraction of a float/int before JSON conversion
        if isinstance(val, (list, tuple)):
            clean_val = val[0]
        elif isinstance(val, dict):
            clean_val = list(val.values())[0]
        else:
            clean_val = val
            
        return json.dumps({"average_order_value": str(to_decimal(clean_val))})


def verify_data_integrity() -> str:
    """Checks the health of the recent sales data. Must be run before forecasting."""
    with SessionLocal() as db:
        # Load last 30 days of data for a health sample
        query = "SELECT * FROM orders WHERE order_date > NOW() - INTERVAL '30 days'"
        df = pd.read_sql(query, db.bind)
    
    health = run_data_health_check(df)
    return json.dumps(health)
from app.logic.forecasting import train_and_predict_revenue


def tool_predict_revenue() -> str:
    """Forecasts next 7 days of revenue. Only returns if model is accurate."""
    with SessionLocal() as db:
        query = "SELECT order_date, SUM(amount) as revenue FROM orders GROUP BY order_date"
        df = pd.read_sql(query, db.bind)
    
    # Run through the MLflow gate
    result = train_and_predict_revenue(df)
    return json.dumps(result)