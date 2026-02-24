import json
import re
import time
import ast  # <--- CRITICAL: For handling single-quote JSON
from crewai import Crew, Process
from app.crew_agents import data_agent, insight_agent
from app.crew_tasks import create_tasks
from app.logic.enforcement import validate_response_coverage, NumericalIntegrityError

def extract_json_from_text(text):
    """Hybrid extraction: Handles standard JSON and Python-style dicts."""
    if not text: return None
    
    # 1. Find the block between { and }
    match = re.search(r"(\{.*\})", text, re.DOTALL)
    if not match: return None
    
    json_str = match.group(1)
    
    # 2. Strip comments and markdown noise
    json_str = re.sub(r"#.*", "", json_str)
    json_str = json_str.replace('```json', '').replace('```', '').strip()
    
    try:
        # 3. Attempt 1: Standard JSON (double quotes)
        return json.loads(json_str)
    except Exception:
        try:
            # 4. Attempt 2: ast.literal_eval (Handles single quotes & Python syntax)
            # This is the "Magic" fix for the "bitch code" error
            return ast.literal_eval(json_str)
        except Exception as e:
            print(f"DEBUG: Ultimate JSON failure: {e}")
            return None

def run_crew(user_query):
    data_task, insight_task = create_tasks(user_query)

    # 2. Setup Crew (ULTRA-SAFE FOR SCREEN RECORDING)
    crew = Crew(
        agents=[data_agent, insight_agent],
        tasks=[data_task, insight_task],
        process=Process.sequential,
        # 15s delay ensures you never hit the rate limit during the demo
        step_callback=lambda x: time.sleep(15), 
        max_rpm=1, 
        verbose=True
    )

    # 3. Execute with Cooldown
    try:
        print("Cooling down API for 10 seconds before recording take...")
        time.sleep(10)
        result = crew.kickoff()
        result_text = str(result)
    except Exception as e:
        if "None or empty" in str(e):
             return "API REJECTED REQUEST. Wait 2 minutes for the rate limit to reset."
        return f"CRITICAL: {str(e)}"

    # 4. --- THE DETERMINISTIC GATE ---
    try:
        agent_metrics = extract_json_from_text(result_text)
        
        try:
            actual_tool_data = json.loads(data_task.output.raw)
        except:
            actual_tool_data = {} 

        if agent_metrics and actual_tool_data:
            validate_response_coverage(actual_tool_data, agent_metrics)
        elif not agent_metrics:
            raise NumericalIntegrityError("Agent provided the block but in invalid syntax. Check logs.")
            
        return result_text

    except NumericalIntegrityError as nie:
        return f"Numerical Integrity Violation: {str(nie)}"
    except Exception as e:
        return f"Validation Error: {str(e)}"