from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

# --- Pydantic model definitions (v2) ---


class LLMConfig(BaseModel):
    #
    model_config = ConfigDict(validate_assignment=True)
    model_name: str = Field(
        "Not records", description="Name of the language model used"
    )
    temperature: float | None = None  # Temperature parameter
    max_tokens: int | None = None  # Maximum generation length
    top_p: float | None = None  # Top-p sampling parameter


class LLMGenRecord(BaseModel):
    model_config = ConfigDict(validate_assignment=True)
    # 1. Generation model
    created_at: str = Field(
        default_factory=lambda: datetime.now().isoformat(),
        description="Creation timestamp",
    )
    # Name of the model used
    model_name: str | None = None
    # 5. Model elapsed time
    duration_time: float = Field(default=0.0, description="Elapsed time (seconds)")
    # 6. Token consumption (stored directly in the main class)
    total_tokens: int = Field(default=0, description="Total token consumption")
    # Optional: prompt/completion breakdown; default 0 when not needed
    prompt_tokens: int = Field(default=0, description="Prompt tokens")
    completion_tokens: int = Field(default=0, description="Completion tokens")


class AgentResult(BaseModel):
    """Generic base class for Agent results"""

    model_config = ConfigDict(extra="allow")

    agent_name: str
    start_time: str = Field(default_factory=lambda: datetime.now().isoformat())
    end_time: str = ""
    duration: float = 0.0
    status: str | None = "failed"
    error_msg: Optional[str] = None
    llm_config: LLMConfig | None = None
    llm_record: Optional[LLMGenRecord] = None


class ExtractorRecord(AgentResult):
    audit_content: str | None = None
    key_info: dict | list | None = None


class GeneratorResult(AgentResult):
    code_env: dict | None = None
    recipe_source: str = "llm"  # llm vs memory


class LearnerRecord(AgentResult):
    """Record model for the Learner node; stores learned recipe info and persistence results."""

    model_config = ConfigDict(validate_assignment=True)

    key_type: str | None = None
    key_keys: list[str] = Field(default_factory=list)
    code_template: str | None = None
    original_code: str | None = None
    template_variables: list[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    commands: list[str] = Field(
        default_factory=list, description="List of environment setup commands"
    )

    # memory persistence info
    memory_saved: bool = False
    memory_path: str | None = None
    memory_error: str | None = None


class CommandResult(BaseModel):
    """Execution result for a single command"""

    model_config = ConfigDict(validate_assignment=True)

    command: str = Field(description="The command executed")
    success: bool = Field(default=False, description="Whether the command succeeded")
    output: str = Field(default="", description="Command output")
    error: str | None = Field(default=None, description="Error message")
    duration: float = Field(default=0.0, description="Command execution time (seconds)")


class RunnerRecord(AgentResult):
    # Execution record for Runner, reusing AgentResult fields
    model_config = ConfigDict(validate_assignment=True)

    script_content: str
    env_vars: dict[str, str] | None = None  # Environment variables
    container_id: str | None = None  # Docker container ID
    executed_commands: list[dict] = Field(
        default_factory=list, description="List of executed commands and their results"
    )  # List of CommandResult
    code_run_success: (
        bool  # Whether the script ran successfully (independent of verification result)
    )

    output: str | None = None
    # Timing breakdowns
    commands_execution_time: float = Field(
        default=0.0, description="Total command execution time (seconds)"
    )
    script_execution_time: float = Field(
        default=0.0, description="Script execution time (seconds)"
    )


class FixerRecord(AgentResult):
    # store LLM config used during fixing
    # additional fixer fields (previously in AgentFixCodeResult)
    llm_result: dict | None = None
    diagnosis_type: str | None = None  # "env" | "script" | "mixed"
    diagnosis_detail: str | None = None  # Detailed diagnosis description
