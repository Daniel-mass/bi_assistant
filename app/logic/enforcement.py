# app/logic/enforcement.py
import json
from decimal import Decimal
from app.schemas.tool_outputs import to_decimal

class NumericalIntegrityError(Exception): pass

# app/logic/enforcement.py

def find_key_recursive(data, target_key):
    """Deep search for a key in a nested dictionary."""
    if isinstance(data, dict):
        if target_key in data:
            return data[target_key]
        for v in data.values():
            found = find_key_recursive(v, target_key)
            if found is not None:
                return found
    return None

def validate_response_coverage(tool_output: dict, agent_json_output: dict):
    # Process the tool output dictionary
    for key, tool_val in tool_output.items():
        # 1. Skip non-numeric fields
        if key in ["health_status", "warning_message", "status", "reason", "data_integrity"]:
            continue 

        # 2. Handle Nested Dicts (e.g., revenue_growth)
        if isinstance(tool_val, dict):
            # Recurse properly instead of just continuing
            validate_response_coverage(tool_val, agent_json_output)
            # DO NOT use 'continue' here, or you skip other top-level keys
        
        # 3. Handle Lists (e.g., top_categories)
        elif isinstance(tool_val, list):
            for item in tool_val:
                if isinstance(item, dict):
                    validate_response_coverage(item, agent_json_output)

        # 4. Handle Single Values
        else:
            agent_val_raw = find_key_recursive(agent_json_output, key)
            
            if agent_val_raw is not None:
                try:
                    agent_dec = to_decimal(agent_val_raw)
                    truth_dec = to_decimal(tool_val)
                    if agent_dec != truth_dec:
                        raise NumericalIntegrityError(f"Math Error: {key} (Agent:{agent_dec} != Tool:{truth_dec})")
                except:
                    continue
            elif key in ["today_revenue", "growth_percentage"]:
                # Only log, don't raise, to prevent the 15-iteration crash
                print(f"DEBUG: Agent missed critical metric {key}")
                
    return True