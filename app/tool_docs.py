# app/tool_docs.py

TOOL_DOCS = {
    "new_customers_today": {
        "description": "Returns the number of new customers who signed up today.",
        "inputs": None,
        "output": {"new_customers_today": "int"}
    },
    "top_customers": {
        "description": "Returns a list of top customers by revenue, with their total revenue.",
        "inputs": {"limit": "int, optional, default 5"},
        "output": {"top_customers": [{"name": "str", "total_revenue": "float"}]}
    },
    "revenue_today": {
        "description": "Returns total revenue of orders completed today.",
        "inputs": None,
        "output": {"revenue_today": "float"}
    },
    "revenue_last_7_days": {
        "description": "Returns total revenue of orders completed in the last 7 days.",
        "inputs": None,
        "output": {"revenue_last_7_days": "float"}
    },
    "total_orders_today": {
        "description": "Returns total number of completed orders today.",
        "inputs": None,
        "output": {"total_orders_today": "int"}
    },
    "usd_to_inr_rate": {
        "description": "Returns the current USD to INR exchange rate.",
        "inputs": None,
        "output": {"usd_to_inr": "float"}
    },
    "revenue_growth": {
        "description": "Returns the percentage growth in revenue comparing today vs yesterday.",
        "inputs": None,
        "output": {"today_revenue": "float", "yesterday_revenue": "float", "growth_percentage": "float"}
    },
    "average_order_value": {
        "description": "Returns the average monetary value of each order completed.",
        "inputs": None,
        "output": {"average_order_value": "float"}
    },
    "top_categories": {
        "description": "Returns the highest revenue-generating product categories.",
        "inputs": {"limit": "int, optional, default 3"},
        "output": {"top_categories": [{"category": "str", "revenue": "float"}]}
    }
}
