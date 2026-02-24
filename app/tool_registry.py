# app/tool_registry.py
from app.tools.customer_tools import tool_new_customers_today, tool_top_customers
from app.tools.revenue_tools import (
    tool_revenue_today, 
    tool_revenue_last_7_days, 
    tool_total_orders_today,
    tool_revenue_growth,
    tool_average_order_value
)
from app.tools.external_tools import tool_usd_to_inr
from app.tools.product_tools import tool_top_categories
# IMPORT THE RAW LOGIC FUNCTION, NOT THE CREW TOOL
from app.logic.data_health import get_health_summary 

TOOLS = {
    "new_customers_today": tool_new_customers_today,
    "top_customers": tool_top_customers,
    "revenue_today": tool_revenue_today,
    "revenue_last_7_days": tool_revenue_last_7_days,
    "total_orders_today": tool_total_orders_today,
    "usd_to_inr_rate": tool_usd_to_inr,
    "revenue_growth": tool_revenue_growth,
    "average_order_value": tool_average_order_value,
    "top_categories": tool_top_categories,
    "verify_data_integrity": get_health_summary  # Use the raw function here
}