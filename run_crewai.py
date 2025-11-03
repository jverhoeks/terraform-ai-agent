import asyncio
from crewai_tfagent.main import run_crew_agent

asyncio.run(run_crew_agent(
    user_request="Create an S3 bucket with versioning",
    repo_url="https://github.com/your-org/terraform-repo",
    interactive=True
))
