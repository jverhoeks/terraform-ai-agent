# src/tfagent/agents/validator.py
from pydantic_ai import Agent, RunContext
from src.tfagent.models.schemas import ValidationResult
from src.tfagent.mcp.client import MCPClient
from src.tfagent.config import load_config
import asyncio

settings = load_config()
terraform_mcp = MCPClient(settings.terraform_mcp_url)

validator = Agent(
    name="TFCValidator",
    model=settings.get_model(),
    system_prompt=(
        "You are a security and compliance gatekeeper. "
        "Analyze the TFC plan JSON. "
        "Fail if: public IPs, unencrypted volumes, missing tags, >10 changes, or destroy actions. "
        "Pass only safe, minimal changes. "
        "Return: passed (bool), plan (str), errors (list)"
    )
)

@validator.tool
async def poll_run_status(ctx: RunContext[None], run_id: str, timeout: int = 300) -> dict:
    """Poll TFC run until planned"""
    deadline = asyncio.get_event_loop().time() + timeout
    while asyncio.get_event_loop().time() < deadline:
        status = await terraform_mcp.get_run_status(run_id)
        if status["status"] in ["planned_and_finished", "errored", "canceled"]:
            return status
        await asyncio.sleep(6)
    raise TimeoutError("Run did not finish in time")

@validator.tool
async def get_detailed_plan(ctx: RunContext[None], plan_data: dict) -> str:
    """Parse plan data"""
    if isinstance(plan_data, dict) and "plan_json" in plan_data:
        return plan_data["plan_json"]
    return str(plan_data)

@validator.output_validator
class ValResult(ValidationResult):
    pass
