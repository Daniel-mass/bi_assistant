import pandas as pd
from app.database import engine

# Global variable to hold the CSV data in memory
UPLOADED_DATA = None 

def get_data_source():
    """
    Traffic controller: 
    Returns CSV if a file was uploaded, otherwise queries the local SQL DB.
    """
    global UPLOADED_DATA
    if UPLOADED_DATA is not None:
        print("INFO: Using Universal CSV Source")
        return UPLOADED_DATA
    
    print("INFO: No upload detected. Defaulting to Production SQL.")
    with engine.connect() as connection:
        return pd.read_sql("SELECT * FROM orders", connection)

def set_uploaded_data(df: pd.DataFrame):
    global UPLOADED_DATA
    UPLOADED_DATA = df

def clear_data():
    global UPLOADED_DATA
    UPLOADED_DATA = None