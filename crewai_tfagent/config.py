from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
import yaml
from dotenv import load_dotenv
import os
from crewai import LLM

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    tfc_org: str = "your-org"  # Default org name
    tfc_token_env: str = "TFC_TOKEN"
    tfc_hostname: str = "app.terraform.io"
    terraform_mcp_url: str = "http://localhost:8080/mcp"
    terraform_mcp_start: str = "docker"  # docker | uvx
    aws_mcp_url: str = "http://localhost:8081/mcp"
    aws_mcp_start: str = "uvx"  # uvx
    git_branch: str = "main"
    llm_model: str = "gpt-4o"
    llm_api_key_env: str = "OPENAI_API_KEY"
    llm_api_base: str = "https://litellm.sbp.ai"
    llm_temperature: float = 0.3

    model_config = SettingsConfigDict()

    def get_llm(self):
        """Create and return the configured LLM - will be available when crewai is installed"""
        try:

            print(self.llm_model, self.llm_api_key_env, self.llm_api_base, self.llm_temperature)        
            llm = LLM(
                model=self.llm_model,
                api_key=os.getenv(self.llm_api_key_env),
                base_url=self.llm_api_base,
                api_base=self.llm_api_base,
                provider="openai",

                #temperature=self.llm_temperature,
            )
            print(llm)
            return llm
        
        except Exception as e:
            # Return a placeholder for when crewai is not available
            print(e)
            return None


def load_config() -> Settings:
    config_path = Path("config/settings.yaml")
    if config_path.exists():
        with open(config_path) as f:
            data = yaml.safe_load(f)
        # Flatten the nested structure to match Settings fields
        flattened = {}
        if "tfc" in data:
            flattened["tfc_org"] = data["tfc"].get("org")
            flattened["tfc_token_env"] = data["tfc"].get("token_env")
            flattened["tfc_hostname"] = data["tfc"].get("hostname")
        if "terraform_mcp" in data:
            flattened["terraform_mcp_url"] = data["terraform_mcp"].get("url")
            flattened["terraform_mcp_start"] = data["terraform_mcp"].get("start")
        if "aws_mcp" in data:
            flattened["aws_mcp_url"] = data["aws_mcp"].get("url")
            flattened["aws_mcp_start"] = data["aws_mcp"].get("start")
        if "git" in data:
            flattened["git_branch"] = data["git"].get("default_branch")
        if "llm" in data:
            flattened["llm_model"] = data["llm"].get("model")
            flattened["llm_api_key_env"] = data["llm"].get("api_key_env")
            flattened["llm_api_base"] = data["llm"].get("api_base")
            flattened["llm_temperature"] = data["llm"].get("temperature")
        return Settings(**flattened)
    return Settings()
