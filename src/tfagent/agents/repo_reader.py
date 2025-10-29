# src/tfagent/agents/repo_reader.py
from pydantic_ai import Agent, RunContext
from typing import Dict
from pathlib import Path
from src.tfagent.utils.git import clone_repo
import tempfile
from src.tfagent.config import load_config

settings = load_config()

repo_reader = Agent(
    name="RepoReader",
    model=settings.get_model(),
    system_prompt=(
        "You are a code archaeologist. "
        "Read the cloned Terraform repo. "
        "Summarize existing modules, resources, and variables. "
        "Identify reuse opportunities. "
        "Return a JSON map: {path: content, summary: text}"
    )
)

@repo_reader.tool
async def read_repo_files(ctx: RunContext[None], repo_url: str) -> Dict[str, str]:
    """Clone and read .tf files"""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "repo"
        clone_repo(repo_url, path)
        files = {}
        for tf in path.rglob("*.tf"):
            rel = str(tf.relative_to(path))
            files[rel] = tf.read_text()
        return files
