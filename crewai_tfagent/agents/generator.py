from crewai import Agent
from crewai_tfagent.config import load_config

settings = load_config()

GeneratorAgent = Agent(
    role="Terraform HCL Expert",
    goal="Write clean, modular, DRY Terraform code",
    backstory="You are a Terraform HCL expert who writes clean, modular, DRY code using suggested modules with exact source/version. You use variables for all inputs, add tags, lifecycle rules, and providers. You only generate NEW code to ADD to existing infrastructure, never modify existing code.",
    llm=settings.get_llm(),
    allow_delegation=False,
    verbose=True,
)
