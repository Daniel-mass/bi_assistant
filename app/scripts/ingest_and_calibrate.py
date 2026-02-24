import numpy as np
from qdrant_client import QdrantClient

# 1. Setup Local Qdrant
client = QdrantClient(path="./qdrant_data")
COLLECTION_NAME = "business_context"

def ingest_text(text, source_name):
    """
    Using client.add automatically handles vector dimensions.
    It's the safest way to avoid 'AssertionError' with FastEmbed.
    """
    print(f"Ingesting: {source_name}...")
    client.add(
        collection_name=COLLECTION_NAME,
        documents=[text],
        metadata=[{"source": source_name, "effective_date": "2026-02-21"}]
    )

def run_calibration():
    """Finds the 'Noise Floor' to prevent hallucinations."""
    print("Running Calibration (Identifying Junk Gap)...")
    junk_queries = ["How to cook pasta", "What color is Mars", "XJ-99 logic"]
    scores = []
    
    # We query the collection with nonsense to see what 'wrong' looks like
    for q in junk_queries:
        results = client.query(
            collection_name=COLLECTION_NAME, 
            query_text=q, 
            limit=3
        )
        scores.extend([r.score for r in results])
    
    if not scores:
        print("Warning: No scores found. Setting default safe threshold.")
        return 0.55

    # We take the top of the 'junk' scores and add a safety margin
    threshold = np.percentile(scores, 95) + 0.05
    print(f"\n--- CALIBRATION COMPLETE ---")
    print(f"LOCKED THRESHOLD: {threshold:.4f}")
    return threshold

if __name__ == "__main__":
    # Wipe the old collection to avoid dimension conflicts
    if client.collection_exists(COLLECTION_NAME):
        client.delete_collection(COLLECTION_NAME)
        print("Cleaned up old vector data.")

    # 1. Ingest valid business context
    ingest_text(
        "Our server maintenance is scheduled every third Thursday, causing temporary revenue drops.", 
        "Ops_Manual_2026.pdf"
    )
    
    # 2. Find the Junk Gap
    LOCKED_THRESHOLD = run_calibration()