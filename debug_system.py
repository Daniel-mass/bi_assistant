# debug_system.py
import json
from app.crew_tasks import create_tasks
from app.tools.revenue_tools import tool_revenue_growth, tool_total_orders_today

def test_pydantic_tools():
    print("--- Testing Tool: Revenue Growth ---")
    try:
        res = tool_revenue_growth()
        print(f"SUCCESS: {res}")
    except Exception as e:
        print(f"CRASH IN tool_revenue_growth: {str(e)}")
        import traceback
        traceback.print_exc()

    print("\n--- Testing Tool: Total Orders ---")
    try:
        res = tool_total_orders_today()
        print(f"SUCCESS: {res}")
    except Exception as e:
        print(f"CRASH IN tool_total_orders_today: {str(e)}")
        import traceback
        traceback.print_exc()

def test_task_initialization():
    print("\n--- Testing Task Initialization ---")
    try:
        query = "Test query for trust"
        data_task, insight_task = create_tasks(query)
        print("SUCCESS: Tasks created without Pydantic errors.")
    except Exception as e:
        print(f"CRASH IN create_tasks: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_pydantic_tools()
    test_task_initialization()