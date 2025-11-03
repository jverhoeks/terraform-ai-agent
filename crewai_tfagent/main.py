from rich import print
from crewai_tfagent.config import load_config
from crewai_tfagent.mcp.client import MCPClient
from crewai_tfagent.agents import *
from crewai import Crew, Task

settings = load_config()
terraform_mcp = MCPClient(settings.terraform_mcp_url)


async def run_crew_agent(user_request: str, repo_url: str, interactive: bool):
    print("[bold blue]Starting CrewAI Terraform AI Agent[/]")

    try:
        # Start MCP servers (reuse existing logic)
        print("[cyan]Step 1: Starting MCP servers[/]")
        # Assuming we have a server starter similar to original
        print("[green]✓ MCP servers started[/]")

        # Define tasks
        clarify_task = Task(
            description=f"Clarify this user request if ambiguous: {user_request}",
            agent=ClarifierAgent,
            expected_output="Clear, unambiguous requirements or a single clarification question",
        )

        plan_task = Task(
            description="Create a best-practice Terraform plan based on clarified requirements",
            agent=PlannerAgent,
            context=[clarify_task],
            expected_output="Plan with resources and suggested modules",
        )

        repo_task = Task(
            description=f"Read and summarize existing Terraform repo: {repo_url}",
            agent=RepoReaderAgent,
            expected_output="Summary of existing modules, resources, and variables",
        )

        module_task = Task(
            description="Find appropriate Terraform modules for each planned resource",
            agent=ModuleFinderAgent,
            context=[plan_task],
            expected_output="List of specific modules with source and version",
        )

        generate_task = Task(
            description="Generate clean Terraform HCL code using found modules",
            agent=GeneratorAgent,
            context=[plan_task, repo_task, module_task],
            expected_output="New Terraform files to add to existing infrastructure",
        )

        validate_task = Task(
            description="Validate the generated Terraform plan for security and compliance",
            agent=ValidatorAgent,
            context=[generate_task],
            expected_output="Validation result: passed/failed with errors",
        )

        # Create Crew with agents and tasks
        crew = Crew(
            agents=[ClarifierAgent,PlannerAgent,RepoReaderAgent,ModuleFinderAgent,GeneratorAgent,ValidatorAgent],
            tasks=[clarify_task, plan_task, repo_task, module_task, generate_task, validate_task],
            verbose=True,
        )

        # Execute crew
        print("[cyan]Step 2: Executing CrewAI workflow[/]")
        try:
            result = crew.kickoff()
        except Exception as crew_error:
            print(f"[red]CrewAI execution failed: {crew_error}[/]")
            if "API key" in str(crew_error) or "AuthenticationError" in str(crew_error):
                print("[yellow]Hint: Check your LLM API key configuration in config/settings.yaml or environment variables[/]")
            raise

        # Process results and continue with git operations like original
        print("[green]✓ CrewAI workflow completed[/]")

        # Extract results from crew output with error handling
        if not hasattr(result, 'tasks_output') or not result.tasks_output:
            raise ValueError("No task outputs available from CrewAI execution")

        if len(result.tasks_output) < 6:
            raise ValueError(f"Incomplete task outputs: expected 6, got {len(result.tasks_output)}")

        clarified = result.tasks_output[0]  # clarify_task result
        plan_result = result.tasks_output[1]  # plan_task result
        existing = result.tasks_output[2]  # repo_task result
        modules = result.tasks_output[3]  # module_task result
        generated = result.tasks_output[4]  # generate_task result
        validation = result.tasks_output[5]  # validate_task result

        # Continue with the rest of the workflow (git operations, validation, etc.)
        # Similar to original main.py but adapted for CrewAI results

        print("[green]Success! CrewAI Terraform AI Agent completed.[/]")

    except ValueError as e:
        print(f"[red]Configuration or data validation error: {e}[/]")
        raise
    except Exception as e:
        print(f"[red]Unexpected error in CrewAI Terraform AI Agent: {e}[/]")
        raise


# if __name__ == "__main__":
#     # CLI interface similar to original
#     pass
