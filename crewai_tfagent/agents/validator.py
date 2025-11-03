from crewai import Agent
from crewai.tools import tool
from crewai_tfagent.config import load_config
from crewai_tfagent.mcp.client import MCPClient
import asyncio

settings = load_config()
terraform_mcp = MCPClient(settings.terraform_mcp_url)


@tool("poll_run_status")
def poll_run_status(run_id: str, timeout: int = 300) -> dict:
    """Poll TFC run until planned"""
    deadline = asyncio.get_event_loop().time() + timeout
    while asyncio.get_event_loop().time() < deadline:
        status = asyncio.run(terraform_mcp.get_run_status(run_id))
        if status["status"] in ["planned_and_finished", "errored", "canceled"]:
            return status
        asyncio.sleep(6)
    raise TimeoutError("Run did not finish in time")


@tool("get_detailed_plan")
def get_detailed_plan(plan_data: dict) -> str:
    """Parse plan data"""
    if isinstance(plan_data, dict) and "plan_json" in plan_data:
        return plan_data["plan_json"]
    return str(plan_data)


ValidatorAgent = Agent(
    role="Security and Compliance Gatekeeper",
    goal="Analyze TFC plan JSON and ensure security/compliance",
    backstory="You are a security and compliance gatekeeper who analyzes TFC plan JSON, failing if there are public IPs, unencrypted volumes, missing tags, >10 changes, or destroy actions. You only pass safe, minimal changes.",
    llm=settings.get_llm(),
    tools=[poll_run_status, get_detailed_plan],
    allow_delegation=False,
    verbose=True,
)
