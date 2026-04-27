import operator
from typing import Annotated, Any, TypedDict

from pydantic import BaseModel, Field

# --- Data models ---

class KeyInfo(BaseModel):
    key_type: str = Field(description="Credential type, e.g. AWS, MySQL, Redis")
    key_data: dict[str, str] = Field(description="Credential key-value pairs")
    source_file: str = Field(description="Source file path")

class EnvConfig(BaseModel):
    commands: list[str] = Field(default_factory=list, description="Environment setup commands, e.g. pip install xxx, apt-get install -y xxx")
    base_image: str = Field(default="python:3.10-slim")

# --- State definition ---
class GraphState(TypedDict):
    # Input fields
    config_flags: dict[str, bool]       # Ablation Switches
    audit_file_path: str                # Input file path (used as the starting point for retrieval)
    media_type: str                     # Media type: image, video, audio, pdf, word, ppt, text
    
    # Extractor fields
    key_info_list: list[dict]           # All extracted credentials
    key_info: dict                      # Currently processed credential (set by credential_dispatcher)
    current_credential_index: int       # Index of current credential in key_info_list
    extractor_record: dict              # Extractor node result record (ExtractorResult dict)
    
    # Generator fields
    recipe_source: str                  # Recipe source: 'memory' or 'llm'
    # LLM usage records: mapping agent name -> LLMGenRecord dict
    generator_record: dict[str, Any]
    
    
    # Runner fields
    runner_records: Annotated[list[dict], operator.add] # Cumulative execution results (ExecResult dict)
    runner_outputs: Annotated[list[str], operator.add]  # Cumulative execution outputs
    runner_records_offset: int          # Offset of current credential in runner_records
    retry_count: int                    # Current retry count
    
    # Fixer fields
    fixer_records: Annotated[list[dict], operator.add] # Fixer node result records (FixerRecord dict)
    fixer_records_offset: int           # Offset of current credential in fixer_records
    
    # code run
    code_env_list: Annotated[list[dict], operator.add]
    code_env_list_offset: int           # Offset of current credential in code_env_list
    
    # Learner fields
    learner_record: dict                    # Learner node result record
    
    # Multi-credential verification results (one record appended per credential)
    all_verification_results: Annotated[list[dict], operator.add]
    
    # Final result
    final_verification_result: str | None  # Final verification result string