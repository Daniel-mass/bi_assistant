import pandas as pd
from app.crew_runner import run_crew
from app.logic.enforcement import validate_response_coverage, NumericalIntegrityError
from decimal import Decimal

def test_numerical_integrity_gate():
    print("\n[TEST 1] Testing Phase 0: Numerical Integrity Gate...")
    # Mock data: Tool says 100, Agent says 101
    tool_truth = {"revenue": Decimal("100.00")}
    agent_lie = {"revenue": Decimal("101.00")}
    
    try:
        validate_response_coverage(tool_truth, agent_lie)
        print("❌ FAIL: Gate allowed a numerical mismatch!")
    except NumericalIntegrityError:
        print("✅ PASS: Gate successfully blocked numerical mismatch.")

def test_data_health_ui():
    print("\n[TEST 2] Testing Phase 2: Deepchecks UI Generation...")
    # Create junk data with nulls and duplicates
    junk_data = pd.DataFrame({
        'order_id': [1, 1, 2], # Duplicate
        'amount': [100.0, 100.0, None], # Null
        'date': ['2026-02-21', '2026-02-21', '2026-02-21']
    })
    
    from app.logic.data_health import run_data_health_check
    result = run_data_health_check(junk_data)
    
    import os
    if os.path.exists("data_health_report.html"):
        print("✅ PASS: Deepchecks UI (HTML) generated successfully.")
        print(f"   Status: {result['status']} - {result['summary']}")
    else:
        print("❌ FAIL: No HTML report found.")

def test_qdrant_zero_speculation():
    print("\n[TEST 3] Testing Phase 1: Qdrant Zero-Speculation...")
    from app.tools.external_tools import get_business_context
    import json
    
    # Query something clearly not in your documents
    # In test_v2_system.py, change the call to:
    res = json.loads(get_business_context.func("How to build a nuclear reactor?"))
# OR
# res = json.loads(get_business_context._run("How to build a nuclear reactor?"))
    
    if res.get("context") == "NO_CONTEXT_FOUND":
        print("✅ PASS: System refused to speculate on unknown context.")
    else:
        print(f"❌ FAIL: System returned weak context: {res}")

if __name__ == "__main__":
    test_numerical_integrity_gate()
    test_data_health_ui()
    test_qdrant_zero_speculation()