# app/main.py
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
import os
import pandas as pd
from app.logic.source_manager import get_data_source, set_uploaded_data
from fastapi import File, UploadFile
import io
# New Imports for Phase 3 + Monitoring + Orchestration
from app.logic.data_health import run_data_health_check
from app.logic.forecasting import train_and_predict_revenue
from app.logic.drift_monitoring import check_customer_drift
from app.database import SessionLocal, engine, Base, get_db
from app.logic.source_manager import clear_data
# Original Imports
from app.crew_runner import run_crew
from app.schemas.customer import CustomerCreate, CustomerResponse
from app.crud.customer import create_customer, get_customer, get_customers
from app.services.analytics import (
    get_new_customers_today,
    get_revenue_today,
    get_revenue_last_7_days,
    get_total_orders_today,
    get_top_customers_by_revenue
)
from app.tool_registry import TOOLS
from app.tool_docs import TOOL_DOCS
from groq import Groq
from fastapi import FastAPI, Depends, HTTPException, File, UploadFile
from app.logic.source_manager import get_data_source, set_uploaded_data
from app.logic.mapper import get_semantic_mapping
import io
# ------------------------
# FastAPI setup
# ------------------------
app = FastAPI(title="FinDoc AI Business Intelligence System")

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {
        "status": "BI Assistant API running",
        "features": ["Deepchecks Health", "MLflow Forecasting", "Evidently Drift", "CrewAI"]
    }

# ... (Previous imports remain same)

@app.post("/upload-csv")
async def upload_csv(file: UploadFile = File(...)):
    """The Gate: Processes any CSV and forces it into the BI pipeline."""
    try:
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))
        
        # 1. Use Semantic Mapper to find Time and Value columns
        mapping = get_semantic_mapping(df.columns.tolist())
        
        # 2. Standardize column names so Phase 2/3 logic doesn't break
        df = df.rename(columns={mapping['ds']: 'created_at', mapping['y']: 'amount'})
        df['created_at'] = pd.to_datetime(df['created_at'])
        
        # 3. Save to memory
        set_uploaded_data(df)
        return {"status": "Universal Mode Active", "source": "CSV", "mapped": mapping}
    except Exception as e:
        return {"status": "error", "message": f"Mapping failed: {str(e)}"}
from app.logic.source_manager import clear_data

@app.post("/reset-source")
def reset_source():
    clear_data()
    return {"status": "Reset to SQL Production Mode"}
@app.post("/pipeline/run")
def run_bi_pipeline():
    """
    Agnostic Pipeline: Doesn't care about the source, just the data structure.
    """
    try:
        # MAGIC LINE: get_data_source() handles the SQL-vs-CSV logic automatically
        df = get_data_source()
        
        if df.empty:
            return {"status": "error", "message": "No data found to process."}

        # 2. Phase 2: Data Health (Deepchecks)
        health = run_data_health_check(df)
        
        # 3. Monitoring: Behavior Drift (Evidently)
        # We compare the last 7 days (Current) against the 30 days before that (Reference)
        reference_df = df.iloc[:-7] # Everything except the last 7 rows
        current_df = df.iloc[-7:]   # Only the last 7 rows
        
        if not reference_df.empty and not current_df.empty:
            drift = check_customer_drift(reference_df, current_df)
        else:
            # Fallback if dataset is too small
            drift = check_customer_drift(df, df)
        
        # 4. Phase 3: Forecasting (MLflow) - THE REPAIR
        # Force conversion to datetime to avoid '.dt' accessor errors
        df['created_at'] = pd.to_datetime(df['created_at'])
        
        # Aggregate by date: Prophet needs unique 'ds' entries
        # We sum the 'amount' for each day
        ts_df = df.groupby(df['created_at'].dt.date)['amount'].sum().reset_index()
        
        # Rename to the standard names forecasting.py now expects
        ts_df = ts_df.rename(columns={'created_at': 'ds', 'amount': 'y'})
        
        # Ensure 'ds' is back to datetime objects after grouping
        ts_df['ds'] = pd.to_datetime(ts_df['ds'])

        # Check if we have enough historical days to actually forecast
        if not ts_df.empty and len(ts_df) >= 2:
            forecast_result = train_and_predict_revenue(ts_df)
            # Pull the 'mape' value directly from the SUCCESS dictionary
            mape_val = forecast_result.get("mape", "N/A")
        else:
            mape_val = "Insufficient Data (Need >= 2 days)"

        return {
            "pipeline_status": "Completed",
            "health_check": health["status"],
            "forecast_mape": mape_val,
            "drift_report": "Generated"
        }
    except Exception as e:
        # Detailed error logging
        print(f"PIPELINE CRASH: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Pipeline failed: {str(e)}")

# ... (rest of the code remains untouched)

# ------------------------
# Customer & Analytics Endpoints (Untouched)
# ------------------------
@app.post("/customers", response_model=CustomerResponse)
def create_customer_endpoint(customer: CustomerCreate, db: Session = Depends(get_db)):
    db_customer = create_customer(db, customer)
    if not db_customer:
        raise HTTPException(status_code=400, detail="Email already exists")
    return db_customer

@app.get("/customers", response_model=List[CustomerResponse])
def read_customers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_customers(db, skip=skip, limit=limit)

@app.get("/customers/{customer_id}", response_model=CustomerResponse)
def read_customer(customer_id: int, db: Session = Depends(get_db)):
    db_customer = get_customer(db, customer_id)
    if not db_customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return db_customer

@app.get("/analytics/new-customers-today")
def new_customers_today(db: Session = Depends(get_db)):
    return get_new_customers_today(db)

@app.get("/analytics/revenue-today")
def revenue_today(db: Session = Depends(get_db)):
    return get_revenue_today(db)

@app.get("/analytics/revenue-last-7-days")
def revenue_last_7_days(db: Session = Depends(get_db)):
    return get_revenue_last_7_days(db)

@app.get("/analytics/orders-today")
def orders_today(db: Session = Depends(get_db)):
    return get_total_orders_today(db)

@app.get("/analytics/top-customers")
def top_customers(db: Session = Depends(get_db)):
    return get_top_customers_by_revenue(db)

@app.get("/analytics/revenue-growth")
def revenue_growth_endpoint(db: Session = Depends(get_db)):
    from app.services.analytics import get_revenue_growth
    return get_revenue_growth(db)

@app.get("/analytics/top-categories")
def top_categories_endpoint(limit: int = 3, db: Session = Depends(get_db)):
    from app.services.analytics import get_top_categories
    return get_top_categories(db, limit)

# ------------------------
# Groq LLM Integration
# ------------------------
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY)

class QueryRequest(BaseModel):
    query: str

def llm_decide_tool(user_query: str):
    system_prompt = "You are a business analytics assistant. Only return the tool name. If out of scope, return 'none'."
    tools_description = "\n".join([f"{name}: {desc}" for name, desc in TOOL_DOCS.items()])
    
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Available tools:\n{tools_description}\n\nUser Query: {user_query}"}
        ],
        temperature=0.0
    )
    tool_name = response.choices[0].message.content.strip().lower()
    return None if "none" in tool_name else tool_name

def call_tool(user_query: str):
    tool_name = llm_decide_tool(user_query)
    
    if not tool_name:
        return {"error": "This assistant handles business analytics queries only."}
    
    if tool_name not in TOOLS:
        return {"error": f"Tool '{tool_name}' not recognized or implemented."}
    
    tool_func = TOOLS[tool_name]
    try:
        tool_result = tool_func()
    except Exception as e:
        return {"error": f"Error executing tool '{tool_name}': {str(e)}"}

    system_prompt = (
        "You are a helpful business assistant. "
        "The system has verified data health via Deepchecks and monitored drift via Evidently. "
        "Use the tool result to answer the user naturally. If they ask about trends, "
        "mention that we have a Prophet forecasting model active via MLflow."
    )

    user_content = f"User Query: {user_query}\nTool Result: {tool_result}"

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ],
        temperature=0.1
    )

    answer_text = response.choices[0].message.content.strip()
    return {"tool": tool_name, "answer": answer_text}

@app.post("/ask")
def ask_business_query(request: QueryRequest):
    return call_tool(request.query)

@app.post("/crew-ask")
def crew_ask(request: QueryRequest):
    """
    Executes a multi-agent strategy. 
    Includes a safety gate for LLM 'Brain Freeze' (ValueErrors).
    """
    try:
        result = run_crew(request.query)
        return {"status": "success", "crew_response": result}
    except ValueError as ve:
        # Specifically catches the 'Invalid response from LLM - None or empty' error
        return {
            "status": "warning",
            "crew_response": "The Agent reached its reasoning limit. Please check the 'Standard Analytics' mode for raw numbers or simplify your query."
        }
    except Exception as e:
        # General catch-all to prevent 500 errors
        return {"status": "error", "crew_response": f"Backend Error: {str(e)}"}