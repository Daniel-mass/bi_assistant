# app/crew_agents.py
from crewai import Agent, LLM
import os
from dotenv import load_dotenv
from app.crew_tools import (
    crew_new_customers_today,
    crew_top_customers,
    crew_revenue_today,
    crew_revenue_last_7_days,
    crew_total_orders_today,
    crew_usd_to_inr,
    crew_revenue_growth,
    crew_top_categories,
    crew_average_order_value,
    verify_data_integrity_tool  # 1. ADD THIS IMPORT
)

load_dotenv()

groq_llm = LLM(
    model="groq/meta-llama/llama-4-scout-17b-16e-instruct", # Ensure this model name is correct for your plan
    temperature=0.0,
    api_key=os.getenv("GROQ_API_KEY")
)

data_agent = Agent(
    role="Business Intelligence Clerk",
    goal="Retrieve accurate metrics and growth data using tools.",
    backstory="You are a data literalist. You provide real numbers from tools. You stop immediately once you have the data.",
    llm=groq_llm,
    verbose=True,
    max_iter=5, # Increased from 2 to give it room to handle tool calls
    allow_delegation=False, 
    tools=[
        verify_data_integrity_tool, # 2. ADD THIS TO THE TOOLS LIST
        crew_new_customers_today,
        crew_top_customers,
        crew_revenue_today,
        crew_revenue_last_7_days,
        crew_total_orders_today,
        crew_usd_to_inr,
        crew_revenue_growth,
        crew_top_categories,
        crew_average_order_value
    ]
)


insight_agent = Agent(
    role="Senior Business Strategist",
    goal="Transform raw metrics into executive-level decisions.",
    backstory="""You are a no-nonsense strategist. You take the data provided and 
    tell the CEO exactly what is happening. You do not make excuses for missing data; 
    you maximize the insights from the data you DO have.""",
    llm=groq_llm,
    verbose=True,
    allow_delegation=False
)