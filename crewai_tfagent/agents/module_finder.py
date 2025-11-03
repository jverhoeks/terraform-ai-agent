from crewai import Agent
from crewai.tools import tool
from crewai_tfagent.models.schemas import ModuleInfo
from crewai_tfagent.mcp.client import MCPClient
from crewai_tfagent.config import load_config
from typing import List

settings = load_config()
aws_mcp = MCPClient(settings.aws_mcp_url)


@tool("search_private_modules")
def search_private_modules(query: str) -> List[ModuleInfo]:
    """Search TFC private registry"""
    import asyncio

    try:
        raw = asyncio.run(
            aws_mcp._call("search_modules", {"query": query, "private": True})
        )
        return [ModuleInfo(**m) for m in raw]
    except Exception:
        return []


@tool("search_public_modules")
def search_public_modules(query: str) -> List[ModuleInfo]:
    """Fallback to public registry"""
    import asyncio

    try:
        raw = asyncio.run(
            aws_mcp._call("search_modules", {"query": query, "private": False})
        )
        return [ModuleInfo(**m) for m in raw]
    except Exception:
        return []


ModuleFinderAgent = Agent(
    role="Module Librarian",
    goal="Find the most specific, recent, and compliant Terraform modules",
    backstory="You are a module librarian who searches private TFC registry first, then public, picking the most specific, recent, and compliant modules with exact source/version.",
    llm=settings.get_llm(),
    tools=[search_private_modules, search_public_modules],
    allow_delegation=False,
    verbose=True,
)
