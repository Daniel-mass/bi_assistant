#app/tools/product_tools.py
from app.services.analytics import get_top_categories
from app.database import SessionLocal

def tool_top_categories(limit: int = 3):
    with SessionLocal() as db:
        return get_top_categories(db, limit)