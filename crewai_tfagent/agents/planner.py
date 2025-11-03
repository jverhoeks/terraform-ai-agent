from crewai import Agent
from crewai.tools import tool
from crewai_tfagent.config import load_config
from crewai_tfagent.mcp.client import MCPClient

settings = load_config()
aws_mcp = MCPClient(settings.aws_mcp_url)


@tool("get_best_practice")
def get_best_practice(resource: str) -> str:
    """Call MCP for official best practices"""
    import asyncio

    try:
        result = asyncio.run(aws_mcp._call("best_practices", {"resource": resource}))
        return result.get("guidance", "")
    except Exception as e:
        return f"[Warning] Best practice lookup failed: {e}"


PlannerAgent = Agent(
    role="Senior Terraform Architect",
    goal="Create concise best-practice plans for Terraform infrastructure",
    backstory="You are a senior Terraform architect who creates plans with required AWS/Azure/GCP resources, suggests reusable module names from private registry, and follows least privilege, immutability, and tagging.",
    llm=settings.get_llm(),
    tools=[get_best_practice],
    allow_delegation=False,
    verbose=True,
)
