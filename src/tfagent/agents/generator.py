# src/tfagent/agents/generator.py
from pydantic_ai import Agent
from src.tfagent.models.schemas import GeneratedCode
from typing import Dict, Any
from src.tfagent.config import load_config

settings = load_config()

generator = Agent(
    name="CodeGenerator",
    model=settings.get_model(),
    system_prompt=(
        "You are a Terraform HCL expert. "
        "Write clean, modular, DRY code. "
        "Use suggested modules with exact source/version. "
        "Use variables for all inputs. "
        "Add tags, lifecycle rules, and providers. "
        "IMPORTANT: Only generate NEW code to ADD to existing infrastructure. "
        "Do NOT modify or rewrite existing code. "
        "Do NOT include markdown formatting in Terraform code. "
        "Output clean HCL code only. "
        "Output: {files: {'main.tf': '...', 'variables.tf': '...'}, root_module: 'main'}"
    )
)

@generator.output_validator
def validate_generated_code(ctx, output: str) -> GeneratedCode:
    """Parse and validate the generated code output"""
    import json
    try:
        # Try to parse as JSON first
        data = json.loads(output)
        if "files" in data and "root_module" in data:
            return GeneratedCode(**data)
    except json.JSONDecodeError:
        pass
    
    # If not JSON, try to extract from text
    # Look for JSON block in the output
    import re
    json_match = re.search(r'```json\s*(.*?)\s*```', output, re.DOTALL)
    if json_match:
        try:
            data = json.loads(json_match.group(1))
            if "files" in data and "root_module" in data:
                return GeneratedCode(**data)
        except json.JSONDecodeError:
            pass
    
    # Fallback: create a basic structure
    # Clean up markdown and extract HCL code
    import re
    # Remove markdown code blocks
    clean_output = re.sub(r'```[^\n]*\n?', '', output)
    clean_output = re.sub(r'```\n?', '', clean_output)
    # Remove markdown headers and formatting
    clean_output = re.sub(r'^#+\s*.*$', '', clean_output, flags=re.MULTILINE)
    clean_output = clean_output.strip()

    return GeneratedCode(
        files={"main.tf": "# Generated code\n" + clean_output, "variables.tf": "# Variables\n"},
        root_module="main"
    )
