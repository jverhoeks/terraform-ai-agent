# Terraform AI Agent

Write, validate, and apply Terraform using AI + Terraform Cloud.

## Setup

```bash
uv sync
export TFC_TOKEN="xxx"
export TFC_ORG="your-org"

# Start MCP
uv run src/tfagent/mcp/server.py start --mode docker
# or
uv run src/tfagent/mcp/server.py start --mode uvx
---

## Run It

```bash
# 1. Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Clone & enter
git clone https://github.com/you/terraform-ai-agent.git
cd terraform-ai-agent

# 3. Install
uv sync

# 4. Start MCP
uv run -m tfagent.mcp.server start --mode docker

# 5. Run
uv run -m tfagent.cli run


# test example
uv run python -m tfagent.cli \     
  --request "Create a secure S3 bucket in prod with versioning and KMS" \
  --repo https://github.com/myorg/infra.git

