
import os
from pathlib import Path

from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain.mcp import MCPAdapter

from mcp_agent.mcp_prompts import MCP_AGENT_PROMPT
from pathlib import Path

# ---------------------------------------
# 1. LOAD ENVIRONMENT VARIABLES
# ---------------------------------------

load_dotenv()


# ---------------------------------------
# 2. CONFIGURATION
# ---------------------------------------

# BASE_DIR = Path(__file__).resolve().parent

MCP_SERVER_PATH = Path(r"C:\Users\kores\OneDrive\Desktop\Project\mcp_servers\database_server.py")



# ---------------------------------------
# 3. INITIALIZE LLM
# ---------------------------------------

def get_llm():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing")

    return ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0,
        api_key=api_key
    )


# ---------------------------------------
# 4. CREATE MCP AGENT
# ---------------------------------------

async def create_mcp_agent():

    if not MCP_SERVER_PATH.exists():
        raise FileNotFoundError(
            f"MCP server not found: {MCP_SERVER_PATH}"
        )

    # Connect to MCP server
    async with MCPAdapter(MCP_SERVER_PATH) as adapter:

        # Dynamically discover tools
        tools = await adapter.list_tools()

        print("\nDiscovered MCP tools:")

        for tool in tools:
            print(f"- {tool.name}")

        # Initialize LLM
        llm = get_llm()

        # Create LangGraph-backed agent
        agent = create_agent(
            model=llm,
            tools=tools,
            system_prompt=MCP_AGENT_PROMPT
        )

        return agent


# ---------------------------------------
# 5. EXECUTE USER QUERY
# ---------------------------------------

async def run_mcp_agent(query: str):

    agent = await create_mcp_agent()

    result = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": query
                }
            ]
        }
    )

    # Extract final response
    final_message = result["messages"][-1]

    return final_message.content
