# app/services/analytics.py
from sqlalchemy import text
from sqlalchemy.orm import Session

def get_new_customers_today(db: Session):
    query = text("""
        SELECT COUNT(*) 
        FROM customers 
        WHERE created_at::date = CURRENT_DATE
    """)
    result = db.execute(query).scalar()
    return {"new_customers_today": result}

def get_revenue_today(db: Session):
    query = text("""
        SELECT COALESCE(SUM(amount), 0)
        FROM orders
        WHERE created_at::date = CURRENT_DATE
          AND status = 'completed'
    """)
    result = db.execute(query).scalar()
    return {"revenue_today": float(result)}

def get_revenue_last_7_days(db: Session):
    query = text("""
        SELECT COALESCE(SUM(amount), 0)
        FROM orders
        WHERE created_at >= CURRENT_DATE - INTERVAL '7 days'
          AND status = 'completed'
    """)
    result = db.execute(query).scalar()
    return {"revenue_last_7_days": float(result)}

def get_total_orders_today(db: Session):
    query = text("""
        SELECT COUNT(*)
        FROM orders
        WHERE created_at::date = CURRENT_DATE
          AND status = 'completed'
    """)
    result = db.execute(query).scalar()
    return {"total_orders_today": result}
def get_top_customers_by_revenue(db: Session, limit: int = 5):
    query = text("""
        SELECT c.name, SUM(o.amount) as total_revenue
        FROM customers c
        JOIN orders o ON c.id = o.customer_id
        WHERE o.status = 'completed'
        GROUP BY c.name
        ORDER BY total_revenue DESC
        LIMIT :limit
    """)
    result = db.execute(query, {"limit": limit}).fetchall()

    return {
        "top_customers": [
            {"name": row[0], "total_revenue": float(row[1])}
            for row in result
        ]
    }
# ... existing functions ...

def get_top_categories(db: Session, limit: int = 3):
    """Returns top categories specifically for TODAY to match total revenue."""
    query = text("""
        SELECT p.category, SUM(oi.quantity * oi.unit_price) as category_revenue
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        JOIN orders o ON oi.order_id = o.id
        WHERE o.status = 'completed'
          AND o.created_at::date = CURRENT_DATE  -- Added this filter
        GROUP BY p.category
        ORDER BY category_revenue DESC
        LIMIT :limit
    """)
    result = db.execute(query, {"limit": limit}).fetchall()
    return {
        "top_categories": [
            {"category": row[0], "revenue": float(row[1])}
            for row in result
        ]
    }

def get_revenue_growth(db: Session):
    """Calculates the percentage growth between today and yesterday."""
    query = text("""
        WITH daily_rev AS (
            SELECT 
                SUM(CASE WHEN created_at::date = CURRENT_DATE THEN amount ELSE 0 END) as today,
                SUM(CASE WHEN created_at::date = CURRENT_DATE - INTERVAL '1 day' THEN amount ELSE 0 END) as yesterday
            FROM orders
            WHERE status = 'completed'
        )
        SELECT 
            today, 
            yesterday,
            CASE 
                WHEN yesterday = 0 THEN 100 
                ELSE ((today - yesterday) / yesterday) * 100 
            END as growth_percentage
        FROM daily_rev
    """)
    row = db.execute(query).fetchone()
    return {
        "today_revenue": float(row[0] or 0),
        "yesterday_revenue": float(row[1] or 0),
        "growth_percentage": round(float(row[2] or 0), 2)
    }

def get_average_order_value(db: Session):
    """Calculates the average spend per order."""
    query = text("""
        SELECT COALESCE(AVG(amount), 0)
        FROM orders
        WHERE status = 'completed'
    """)
    result = db.execute(query).scalar()
    return {"average_order_value": round(float(result), 2)}

