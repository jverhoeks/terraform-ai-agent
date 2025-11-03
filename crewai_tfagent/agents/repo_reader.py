from crewai import Agent
from crewai.tools import tool
from typing import Dict
from pathlib import Path
from crewai_tfagent.utils.git import clone_repo
import tempfile
from crewai_tfagent.config import load_config

settings = load_config()


@tool("read_repo_files")
def read_repo_files(repo_url: str) -> Dict[str, str]:
    """Clone and read .tf files"""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "repo"
        clone_repo(repo_url, path)
        files = {}
        for tf in path.rglob("*.tf"):
            rel = str(tf.relative_to(path))
            files[rel] = tf.read_text()
        return files


RepoReaderAgent = Agent(
    role="Code Archaeologist",
    goal="Read and summarize existing Terraform repository structure",
    backstory="You are a code archaeologist who reads cloned Terraform repos, summarizes existing modules, resources, and variables, and identifies reuse opportunities.",
    llm=settings.get_llm(),
    tools=[read_repo_files],
    allow_delegation=False,
    verbose=True,
)
