
from fastapi import FastAPI, HTTPException
from mcp_agent.graph import run_mcp_agent
from pydantic import BaseModel, Field


# Request schema
class McpRequest(BaseModel):
    query: str = Field(..., min_length=1)


# Initialize FastAPI
app = FastAPI(title="MCP Agent API")


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "MCP API is running successfully"
    }


# MCP Agent endpoint
@app.post("/mcp_agent")
async def mcp_agent_api(request: McpRequest):

    try:
        response = await run_mcp_agent(request.query)

        return {
            "success": True,
            "query": request.query,
            "response": response
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"MCP Agent execution failed: {str(e)}"
        )
