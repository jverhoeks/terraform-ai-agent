# CrewAI Terraform AI Agent

A CrewAI-based AI agent that writes, validates, and applies Terraform infrastructure using MCP (Model Context Protocol) servers.

## Features

- **Clarification**: Asks clarifying questions for ambiguous requirements
- **Planning**: Creates best-practice Terraform plans with proper resource selection
- **Repository Analysis**: Reads existing Terraform repositories to understand current state
- **Module Discovery**: Finds appropriate Terraform modules from private and public registries
- **Code Generation**: Generates clean, modular Terraform HCL code
- **Validation**: Ensures security and compliance through automated validation
- **Git Integration**: Creates branches, commits, and pull requests automatically

## Architecture

This implementation uses the CrewAI framework to orchestrate multiple specialized agents:

- **Clarifier Agent**: Requirements engineer for clarifying ambiguous requests
- **Planner Agent**: Senior Terraform architect for creating infrastructure plans
- **Repo Reader Agent**: Code archaeologist for analyzing existing repositories
- **Module Finder Agent**: Module librarian for discovering appropriate modules
- **Generator Agent**: HCL expert for writing clean Terraform code
- **Validator Agent**: Security gatekeeper for compliance validation

## Configuration

The agent connects to the same LiteLLM proxy and MCP servers as the original implementation:

- **LLM**: Configured via LiteLLM proxy (same as original)
- **Terraform MCP**: For Terraform Cloud operations
- **AWS MCP**: For AWS best practices and module discovery

## Installation

```bash
cd crewai-tfagent
pip install -e .
```

## Usage

```python
from src.crewai_tfagent.main import run_crew_agent

asyncio.run(run_crew_agent(
    user_request="Create an S3 bucket with versioning",
    repo_url="https://github.com/your-org/terraform-repo",
    interactive=True
))
```

## Comparison to Original

This CrewAI version provides the same functionality as the original PydanticAI implementation but with:

- **CrewAI Framework**: Better agent orchestration and task management
- **Modular Agents**: Each agent has a specific role and expertise
- **Task Dependencies**: Clear workflow with dependent tasks
- **Same MCP Integration**: Reuses existing MCP clients and servers
- **Same Configuration**: Compatible with existing settings and environment
