# app/tools/customer_tools.py
from app.services.analytics import get_new_customers_today, get_top_customers_by_revenue
from app.database import SessionLocal

def tool_new_customers_today():
    with SessionLocal() as db:
        return get_new_customers_today(db)

def tool_top_customers(limit: int = 5):
    with SessionLocal() as db:
        return get_top_customers_by_revenue(db, limit)
