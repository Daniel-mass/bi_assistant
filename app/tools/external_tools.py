# app/tools/external_tools.py
import os
import requests
import json
from dotenv import load_dotenv
from crewai.tools import tool
from qdrant_client import QdrantClient

load_dotenv()

# Setup Local Qdrant Client
# Ensure this matches the path used in your ingestion script
client = QdrantClient(path="./qdrant_data")
COLLECTION_NAME = "business_context"

# IMPORTANT: Replace this with the value printed by your calibration script
CALIBRATED_THRESHOLD = 0.7880


def tool_usd_to_inr() -> str:
    """Returns the current USD to INR exchange rate."""
    url = "http://api.exchangerate.host/live"
    params = {
        "access_key": os.getenv("EXCHANGE_API_KEY"),
        "source": "USD",
        "currencies": "INR",
        "format": 1
    }
    try:
        response = requests.get(url, params=params)
        data = response.json()
        if "quotes" in data and "USDINR" in data["quotes"]:
            return json.dumps({"usd_to_inr": data["quotes"]["USDINR"]})
        return json.dumps({"error": "Rate not found in API response"})
    except Exception as e:
        return json.dumps({"error": str(e)})


def get_business_context(query: str) -> str:
    """
    Searches business manuals and strategy docs for the 'Why' behind data trends.
    Use this when revenue drops or spikes unexpectedly.
    """
    try:
        # Using FastEmbed internally if configured in Qdrant, or basic search
        results = client.query(
            collection_name=COLLECTION_NAME,
            query_text=query,
            limit=1
        )
        
        # The Hard Gate: Prevent hallucination if the match is weak
        if not results or results[0].score < CALIBRATED_THRESHOLD:
            return json.dumps({
                "context": "NO_CONTEXT_FOUND", 
                "instruction": "No documented business rule found. Do not speculate."
            })
        
        return json.dumps({
            "context": results[0].document,
            "source": results[0].metadata.get("source", "Unknown"),
            "relevance_score": round(results[0].score, 4)
        })
    except Exception as e:
        return json.dumps({"error": f"Qdrant Search Failed: {str(e)}"})