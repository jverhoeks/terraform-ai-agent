# src/tfagent/agents/module_finder.py
from pydantic_ai import Agent, RunContext
from src.tfagent.models.schemas import ModuleInfo
from src.tfagent.mcp.client import MCPClient
from src.tfagent.config import load_config
from typing import List

settings = load_config()
aws_mcp = MCPClient(settings.aws_mcp_url)

finder = Agent(
    name="ModuleFinder",
    model=settings.get_model(),
    system_prompt=(
        "You are a module librarian. "
        "Given a resource (e.g., 'S3 bucket with versioning'), "
        "search the private TFC registry first, then public. "
        "Pick the most specific, recent, and compliant module. "
        "Return only the top 1–2 matches with source and version."
    )
)

@finder.tool
async def search_private_modules(ctx: RunContext[None], query: str) -> List[ModuleInfo]:
    """Search TFC private registry"""
    try:
        return await aws_mcp.search_modules(query, private=True)
    except Exception:
        return []

@finder.tool
async def search_public_modules(ctx: RunContext[None], query: str) -> List[ModuleInfo]:
    """Fallback to public registry"""
    try:
        return await aws_mcp.search_modules(query, private=False)
    except Exception:
        return []
