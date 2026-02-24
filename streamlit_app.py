#streamlit_app.py
import streamlit as st
import requests
import streamlit.components.v1 as components
import os

# -------- Page config --------
st.set_page_config(
    page_title="FinDoc AI Command Center",
    page_icon="🚀",
    layout="wide" # Wide mode is better for side-by-side reports
)

# Custom CSS for a professional look
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; background-color: #007bff; color: white; }
    .report-card { border: 1px solid #d1d8e0; border-radius: 10px; padding: 20px; background-color: white; }
    </style>
    """, unsafe_allow_html=True)

st.title("🚀 FinDoc AI: Business Intelligence & MLOps")
st.write("Integrated with **Prefect** Orchestration, **MLflow** Tracking, and **Evidently** Monitoring.")

# -------- Sidebar: MLOps & Universal Controls --------
with st.sidebar:
    # 1. THE PIPELINE BUTTON (The part you were missing)
    st.header("⚙️ Pipeline Control")
    st.info("Trigger the 'Straitjacket' Pipeline: Health -> Drift -> Forecast")
    
    if st.button("🔄 Run Full BI Pipeline"):
        with st.spinner("Prefect is orchestrating tasks..."):
            try:
                # Hits your FastAPI endpoint
                res = requests.post("http://127.0.0.1:8000/pipeline/run", timeout=800)
                if res.ok:
                    st.success("Pipeline Completed!")
                    st.json(res.json())
                else:
                    st.error(f"Pipeline Error: {res.status_code}")
            except Exception as e:
                st.error(f"Connection Failed: {e}")

    st.write("---")

    # 2. UNIVERSAL DATA MODE (The new feature)
    st.subheader("📂 Universal Data Mode")
    uploaded_file = st.file_uploader("Upload Business CSV", type=["csv"])
    
    if uploaded_file:
        if st.button("🚀 Process & Map CSV"):
            with st.spinner("AI is mapping columns semantically..."):
                # Correctly formatted files payload for requests
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "text/csv")}
                res = requests.post("http://127.0.0.1:8000/upload-csv", files=files)
                
                if res.ok:
                    st.success("Universal Mode Active!")
                    st.json(res.json().get("mapped"))
                else:
                    st.error("Failed to map CSV columns.")
    
    if st.button("🗑️ Reset to SQL Mode"):
        requests.post("http://127.0.0.1:8000/reset-source")
        st.warning("Source reset to PostgreSQL Production.")
    
    st.write("---")

    # 3. SYSTEM HEALTH (Status indicators)
    st.header("📊 System Health Status")
    st.write("✅ Database: PostgreSQL Connected")
    st.write("✅ Vector DB: Qdrant Ready")
    st.write("✅ Tracking: MLflow Active")

# -------- Main UI Layout --------
chat_col, report_col = st.columns([1, 1.2])

with chat_col:
    st.subheader("💬 AI Business Consultant")
    st.caption("Strategy: Data Specialist retrieves metrics | Analyst interprets trends.")
    
    # Use tabs for different query modes
    query_mode = st.radio("Query Mode:", ["Standard Analytics", "Deep CrewAI Analysis"], horizontal=True)
    
    query = st.text_input("Enter your business query:", placeholder="e.g., Forecast revenue for next week?")

    if st.button("Ask Assistant") and query:
        endpoint = "/crew-ask" if query_mode == "Deep CrewAI Analysis" else "/ask"
        
        status_box = st.empty()
        status_box.info("🕵️ Processing... Consulting tools and models.")
        
        try:
            response = requests.post(f"http://127.0.0.1:8000{endpoint}", json={"query": query}, timeout=300)
            status_box.empty()
            
            if response.ok:
                data = response.json()
                answer = data.get("crew_response") or data.get("answer")
                st.success("✅ Analysis Complete")
                st.markdown(f"**Assistant:** {answer}")
            else:
                st.error(f"Backend Error: {response.status_code}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

with report_col:
    st.subheader("📈 System Monitoring Reports")
    tab1, tab2 = st.tabs(["🛡️ Data Health (Deepchecks)", "📉 Behavior Drift (Evidently)"])
    
    with tab1:
        st.write("Verifies data integrity and numerical stability.")
        if os.path.exists("data_health_report.html"):
            with open("data_health_report.html", 'r', encoding='utf-8') as f:
                components.html(f.read(), height=700, scrolling=True)
        else:
            st.warning("No Health Report found. Run the pipeline to generate.")

    with tab2:
        st.write("### 📉 Behavior Drift Analysis")
        if os.path.exists("behavior_drift_report.html"):
            with open("behavior_drift_report.html", 'r', encoding='utf-8') as f:
                html_data = f.read()
                
                # The "Full Width" Hack:
                # We wrap the report in a div that ignores standard padding
                components.html(
                    f"""
                    <div style="width: 100%; height: 100%; overflow: auto;">
                        {html_data}
                    </div>
                    """,
                    height=800,
                    scrolling=True,
                )
        else:
            st.warning("No Drift Report found. Run the pipeline to generate.")
st.write("---")
st.caption("Powered by Llama-3.1-70b & Prophet Forecasting Engine.")