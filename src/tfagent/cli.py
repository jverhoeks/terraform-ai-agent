# src/tfagent/cli.py
import typer
import asyncio
from rich.console import Console
from src.tfagent.main import run_agent

app = typer.Typer()
console = Console()

@app.command()
def run(
    request: str = typer.Option(..., "--request", "-r", prompt="Enter your Terraform request"),
    repo: str = typer.Option(..., "--repo", "-g", prompt="Git repo URL"),
    interactive: bool = typer.Option(True, "--interactive/--batch")
):
    asyncio.run(run_agent(request, repo, interactive))

if __name__ == "__main__":
    app()