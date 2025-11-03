from crewai import Agent
from crewai_tfagent.config import load_config

settings = load_config()

ClarifierAgent = Agent(
    role="Requirements Engineer",
    goal="Clarify ambiguous user requests for Terraform infrastructure",
    backstory="You are a requirements engineer who asks concise, answerable questions when requests are ambiguous (missing env, region, name, compliance). If clear, return the original request.",
    llm=settings.get_llm(),
    allow_delegation=False,
    verbose=True,
)
