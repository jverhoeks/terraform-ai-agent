# src/tfagent/mcp/server.py
import subprocess
from src.tfagent.config import load_config

def start_terraform_mcp_server(mode: str = "docker"):
    settings = load_config()
    if mode == "docker":
        subprocess.run([
            "docker", "compose", "up", "-d", "mcp"
        ], check=True)
    elif mode == "uvx":
        subprocess.Popen([
            "uvx", "hashicorp/terraform-mcp-server@latest",
            "--host", "0.0.0.0", "--port", "8080"
        ])
    else:
        raise ValueError("terraform_mcp_start must be 'docker' or 'uvx'")

def start_aws_mcp_server(mode: str = "uvx"):
    settings = load_config()
    if mode == "uvx":
        subprocess.Popen([
            "uvx", "awslabs.terraform-mcp-server@latest",
            "--host", "0.0.0.0", "--port", "8081"
        ])
    else:
        raise ValueError("aws_mcp_start must be 'uvx'")

def start_mcp_servers():
    settings = load_config()
    start_terraform_mcp_server(settings.terraform_mcp_start)
    start_aws_mcp_server(settings.aws_mcp_start)
