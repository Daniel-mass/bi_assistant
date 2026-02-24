# app/crew_tasks.py
from crewai import Task
from app.crew_agents import data_agent, insight_agent

def create_tasks(user_query):
    # FIX: Use EXPLICIT keyword arguments only. No Task(...) shorthand.
    data_task = Task(
        description="""
        1. Run 'verify_data_integrity' to check for duplicates/errors.
        2. Fetch revenue growth, top categories, and order counts.
        3. Return results as a strictly validated JSON.
        """,
        expected_output="Validated metrics JSON with health_status.",
        agent=data_agent
    )

    insight_task = Task(
        description=f"""
        USER QUESTION: {user_query}
        
        1. Direct Answer: Answer the user's question using strategic reasoning.
        2. Comparison: Compare MLflow accuracy against Data Health status.
        3. Context: Use 'get_business_context' for drops > 10%.
        4. Briefing: Provide a concise summary of growth and category risks.
        
        CRITICAL: End with the METRICS_CHECK JSON block.
        """,
        expected_output="A strategic answer followed by an executive summary and JSON block.",
        agent=insight_agent,
        context=[data_task] # Linking tasks
    )

    return data_task, insight_task