# src/tfagent/agents/clarifier.py
from pydantic_ai import Agent, RunContext
from src.tfagent.models.schemas import ClarificationQuestion
from src.tfagent.config import load_config

settings = load_config()

clarifier = Agent(
    name="Clarifier",
    model=settings.get_model(),
    system_prompt=(
        "You are a requirements engineer. "
        "If the request is ambiguous (e.g., missing env, region, name, compliance), "
        "ask ONE concise, answerable question. "
        "If clear, return the original request. "
        "Never assume."
    )
)

@clarifier.tool
async def ask_question(ctx: RunContext[None], request: str) -> ClarificationQuestion:
    """LLM decides when to ask"""
    pass
