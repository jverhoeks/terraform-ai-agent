# src/tfagent/models/schemas.py
from pydantic import BaseModel, Field
from typing import List, Dict, Optional

class ClarificationQuestion(BaseModel):
    question: str

class BestPracticePlan(BaseModel):
    summary: str
    resources: List[str]
    modules: List[str] = Field(default_factory=list)

class ModuleInfo(BaseModel):
    name: str
    source: str
    version: str
    description: str
    inputs: List[str]
    outputs: List[str]

class GeneratedCode(BaseModel):
    files: Dict[str, str]
    root_module: str

class ValidationResult(BaseModel):
    passed: bool
    plan: str
    errors: List[str] = Field(default_factory=list)
    run_id: Optional[str] = None
    workspace_id: Optional[str] = None