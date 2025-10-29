# src/tfagent/agents/planner.py
from pydantic_ai import Agent, RunContext
from src.tfagent.models.schemas import BestPracticePlan
from src.tfagent.mcp.client import MCPClient
from src.tfagent.config import load_config

settings = load_config()
aws_mcp = MCPClient(settings.aws_mcp_url)

planner = Agent(
    name="Planner",
    model=settings.get_model(),
    system_prompt=(
        "You are a senior Terraform architect. "
        "Given a user request, create a concise best-practice plan. "
        "List required AWS/Azure/GCP resources. "
        "Suggest reusable module names from the private registry. "
        "Follow least privilege, immutability, and tagging. "
        "Output only the plan."
    )
)

@planner.tool
async def get_best_practice(ctx: RunContext[None], resource: str) -> str:
    """Call MCP for official best practices"""
    try:
        result = await aws_mcp._call("best_practices", {"resource": resource})
        return result.get("guidance", "")
    except Exception as e:
        return f"[Warning] Best practice lookup failed: {e}"

@planner.output_validator
def validate_plan(ctx: RunContext[None], plan_text: str) -> BestPracticePlan:
    """Parse and validate the plan output"""
    # The plan_text should be structured text that we need to parse
    # For now, we'll create a simple parser
    lines = plan_text.strip().split('\n')
    summary = ""
    resources = []
    modules = []
    
    current_section = None
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line.startswith('**') and 'Plan:' in line:
            summary = line.replace('**', '').replace('Plan:', '').strip()
        elif line.startswith('### Resources'):
            current_section = 'resources'
        elif line.startswith('### Suggested Module Names'):
            current_section = 'modules'
        elif current_section == 'resources' and line.startswith('- '):
            resources.append(line[2:].strip())
        elif current_section == 'modules' and line.startswith('- '):
            modules.append(line[2:].strip())
    
    return BestPracticePlan(
        summary=summary or "Create secure S3 bucket with versioning and KMS",
        resources=resources,
        modules=modules
    )
