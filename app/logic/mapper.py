# app/logic/mapper.py
import os
import pandas as pd
from groq import Groq

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def get_semantic_mapping(columns: list):
    """
    Uses LLM to identify which columns represent the date and the target value.
    """
    prompt = f"""
    Given these business dataset columns: {columns}
    Identify:
    1. The 'date' column (for time series).
    2. The 'target' column (the numerical value like Revenue, Sales, or Amount).
    
    Return ONLY a JSON-style response like: 
    {{"ds": "column_name", "y": "column_name"}}
    """
    
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0
    )
    
    import json
    try:
        mapping = json.loads(response.choices[0].message.content.strip())
        return mapping
    except:
        # Fallback logic if LLM fails
        return {"ds": columns[0], "y": columns[-1]}