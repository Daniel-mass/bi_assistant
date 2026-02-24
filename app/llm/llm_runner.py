# app/llm/llm_runner.py
import os
from app.tool_registry import TOOLS
from app.tool_docs import TOOL_DOCS
from groq import GroqClient
from dotenv import load_dotenv

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = GroqClient(api_key=GROQ_API_KEY)

def llm_decide_tool(user_query: str):
    """
    Sends the query + tool docs to Groq LLM and asks it which tool to call.
    Returns the tool name as a string.
    """
    system_prompt = "You are a business analytics assistant. Only call tools listed. If out of scope, return 'none'."
    
    # Prepare the tools as context for LLM
    tools_description = "\n".join([f"{name}: {desc}" for name, desc in TOOL_DOCS.items()])
    
    prompt = f"{system_prompt}\nAvailable tools:\n{tools_description}\n\nUser Query: {user_query}\nWhich tool should be called?"
    
    response = client.predict(prompt)
    
    tool_name = response.text.strip().lower()
    if tool_name == "none":
        return None
    return tool_name

def call_tool(user_query: str):
    """
    LLM decides the tool → call the tool → return structured response
    """
    tool_name = llm_decide_tool(user_query)
    if not tool_name or tool_name not in TOOLS:
        return {"error": "This assistant handles business analytics queries only."}
    
    tool_func = TOOLS[tool_name]
    result = tool_func()
    return result
