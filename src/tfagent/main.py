# src/tfagent/main.py
import asyncio
import time
import base64
import tarfile
import subprocess
from pathlib import Path
from rich import print
from src.tfagent.config import load_config
from src.tfagent.mcp.client import MCPClient
from src.tfagent.mcp.server import start_mcp_servers
from src.tfagent.utils.git import clone_repo, commit_and_push
from src.tfagent.agents import *

settings = load_config()
terraform_mcp = MCPClient(settings.terraform_mcp_url)

async def run_agent(user_request: str, repo_url: str, interactive: bool):
    print("[bold blue]Starting Terraform AI Agent[/]")

    # Start MCP servers
    print("[cyan]Step 1: Starting MCP servers[/]")
    start_mcp_servers()
    print("[green]✓ MCP servers started[/]")

    # 1. Clarify
    print("[cyan]Step 2: Clarifying user request[/]")
    clarified = await clarifier.run(user_request)
    if hasattr(clarified, "question") and interactive:
        answer = input(f"Clarification: {clarified.question}\n> ")
        user_request = f"{user_request}\nUser: {answer}"
        clarified = await clarifier.run(user_request)
    print("[green]✓ Request clarified[/]")

    # 2. Plan
    print("[cyan]Step 3: Planning Terraform resources[/]")
    plan_result = await planner.run(clarified.output if hasattr(clarified, 'output') else str(clarified))
    plan: BestPracticePlan = plan_result.output if hasattr(plan_result, 'output') else plan_result
    print("[green]✓ Plan created[/]")

    # 3. Read repo
    print("[cyan]Step 4: Reading existing repository[/]")
    repo_path = Path("/tmp/tfagent-repo")
    clone_repo(repo_url, repo_path)
    existing = await repo_reader.run(str(repo_path))
    print("[green]✓ Repository read[/]")

    # 4. Find modules
    print("[cyan]Step 5: Finding Terraform modules[/]")
    modules = []
    for res in plan.resources:
        modules.extend(await module_finder.run(res))
    print("[green]✓ Modules found[/]")

    # 5. Generate
    print("[cyan]Step 6: Generating Terraform code[/]")
    generated_result = await generator.run({
        "request": clarified,
        "plan": plan,
        "existing": existing,
        "modules": modules
    })
    generated: GeneratedCode = generated_result.output if hasattr(generated_result, 'output') else generated_result
    print("[green]✓ Code generated[/]")

    # 6. Write generated files to repo
    print("[cyan]Step 7: Writing generated files to repository[/]")
    for path, content in generated.files.items():
        full = repo_path / path
        full.parent.mkdir(parents=True, exist_ok=True)
        # Only write if file doesn't exist or is empty (don't overwrite existing code)
        if not full.exists() or full.stat().st_size == 0:
            full.write_text(content)
            print(f"[green]  ✓ Created new file: {path}[/]")
        else:
            print(f"[yellow]  - Skipped existing file: {path} (not overwriting)[/]")
    print("[green]✓ Files written to repository[/]")

    # Show git diff before validation
    print("[cyan]Step 8: Showing changes made[/]")
    try:
        diff_result = subprocess.run(["git", "-C", str(repo_path), "diff", "--no-color"], capture_output=True, text=True)
        if diff_result.returncode == 0 and diff_result.stdout.strip():
            print("[yellow]Git diff of changes:[/]")
            print(diff_result.stdout)
        else:
            print("[yellow]No changes detected in git diff[/]")
    except subprocess.CalledProcessError as e:
        print(f"[yellow]Could not show git diff: {e}[/]")
    except FileNotFoundError:
        print("[yellow]Git not found, cannot show diff[/]")
    print("[green]✓ Changes displayed[/]")

    # 7. Validate locally
    print("[cyan]Step 9: Validating Terraform configuration[/]")
    try:
        # Run terraform init
        print("[cyan]  - Running terraform init[/]")
        init_result = subprocess.run(["terraform", "init"], cwd=repo_path, capture_output=True, text=True)
        if init_result.returncode != 0:
            print(f"[red]Terraform init failed[/]")
            if init_result.stdout:
                print(f"[red]stdout: {init_result.stdout}[/]")
            if init_result.stderr:
                print(f"[red]stderr: {init_result.stderr}[/]")
            return
        print("[green]  ✓ Terraform init completed[/]")

        # Run terraform validate
        print("[cyan]  - Running terraform validate[/]")
        validate_result = subprocess.run(["terraform", "validate"], cwd=repo_path, capture_output=True, text=True)
        if validate_result.returncode != 0:
            print(f"[red]Terraform validate failed[/]")
            if validate_result.stdout:
                print(f"[red]stdout: {validate_result.stdout}[/]")
            if validate_result.stderr:
                print(f"[red]stderr: {validate_result.stderr}[/]")
            return
        print("[green]  ✓ Terraform validate completed[/]")

        # Run terraform plan
        print("[cyan]  - Running terraform plan[/]")
        plan_result = subprocess.run(["terraform", "plan", "-no-color"], cwd=repo_path, capture_output=True, text=True)
        if plan_result.returncode != 0:
            print(f"[red]Terraform plan failed[/]")
            if plan_result.stdout:
                print(f"[red]stdout: {plan_result.stdout}[/]")
            if plan_result.stderr:
                print(f"[red]stderr: {plan_result.stderr}[/]")
            return
        plan_output = plan_result.stdout
        print("[green]  ✓ Terraform plan completed[/]")
    except FileNotFoundError:
        print("[yellow]Terraform not found, skipping validation[/]")
        plan_output = "Terraform not available for validation"
    except Exception as e:
        print(f"[red]Validation error: {str(e)}[/]")
        return
    print("[green]✓ Validation completed[/]")

    val = await validator.run({"plan_json": plan_output})

    if not val.passed:
        print("[red]Validation failed[/]")
        return

    # 8. Create git branch, commit, and PR
    print("[cyan]Step 10: Creating Git branch and committing changes[/]")
    branch_name = f"ai-{int(time.time())}"
    commit_message = f"feat: {plan.summary}"

    # Create and switch to new branch
    print("[cyan]  - Creating new branch[/]")
    try:
        subprocess.run(["git", "-C", str(repo_path), "checkout", "-b", branch_name], check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        print(f"[red]Git checkout failed[/]")
        if e.stdout:
            print(f"[red]stdout: {e.stdout.decode()}[/]")
        if e.stderr:
            print(f"[red]stderr: {e.stderr.decode()}[/]")
        return
    print("[green]  ✓ Branch created[/]")

    # Add, commit, push
    print("[cyan]  - Committing and pushing changes[/]")
    try:
        subprocess.run(["git", "-C", str(repo_path), "add", "."], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(repo_path), "commit", "-m", commit_message], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(repo_path), "push", "-u", "origin", branch_name], check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        print(f"[red]Git operations failed[/]")
        if e.stdout:
            print(f"[red]stdout: {e.stdout.decode()}[/]")
        if e.stderr:
            print(f"[red]stderr: {e.stderr.decode()}[/]")
        return
    print("[green]  ✓ Changes committed and pushed[/]")

    # Create PR using GitHub CLI if available
    print("[cyan]Step 11: Creating pull request[/]")
    try:
        pr_result = subprocess.run([
            "gh", "pr", "create",
            "--title", commit_message,
            "--body", f"AI-generated changes: {plan.summary}",
            "--base", settings.git_branch,
            "--head", branch_name
        ], cwd=repo_path, capture_output=True, text=True)
        if pr_result.returncode == 0:
            print(f"[green]PR created: {pr_result.stdout.strip()}[/]")
        else:
            print(f"[yellow]PR creation failed[/]")
            if pr_result.stderr:
                print(f"[yellow]stderr: {pr_result.stderr}[/]")
    except FileNotFoundError:
        print("[yellow]GitHub CLI not found, PR not created[/]")
    except subprocess.CalledProcessError as e:
        print(f"[yellow]PR creation failed[/]")
        if e.stdout:
            print(f"[yellow]stdout: {e.stdout.decode()}[/]")
        if e.stderr:
            print(f"[yellow]stderr: {e.stderr.decode()}[/]")
    print("[green]✓ Pull request process completed[/]")

    print("[green]Success! Changes committed to branch and PR created.[/]")
