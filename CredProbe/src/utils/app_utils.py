"""
Application utility functions.
Contains general-purpose helpers for state management, result formatting, etc.
"""

import json
import logging
from typing import Optional

from pydantic import BaseModel

from src.config.settings import settings
from src.graph.state import GraphState

logger = logging.getLogger("AppUtils")


def make_initial_state(
    mock_code: str, audit_file_path: str, config_flags: dict
) -> GraphState:
    """
    Create an initial GraphState with default values for all fields.

    Args:
        mock_code: Audit code snippet
        audit_file_path: Path to the file being audited
        config_flags: Configuration flags (enable_context, enable_memory, enable_diagnosis)

    Returns:
        Initialized GraphState dict
    """
    return {
        "audit_code": mock_code,
        "audit_file_path": audit_file_path,
        "config_flags": config_flags,
        # extractor
        "key_info_list": [],
        "key_info": {},
        "current_credential_index": 0,
        "repo_context": "",
        "extractor_record": {},
        # generator
        "recipe_source": "",
        "gen_code": "",
        "env_config": {},
        "generator_record": {},
        # runner
        "runner_records": [],
        "runner_outputs": [],
        "runner_records_offset": 0,
        "retry_count": 0,
        # fixer
        "fixed_code": "",
        "fixer_records": [],
        "fixer_records_offset": 0,
        # helpers
        "code_env_list": [],
        "code_env_list_offset": 0,
        # multi-credential results
        "all_verification_results": [],
        "final_verification_result": None,
    }


def save_state_snapshot(state: GraphState, node_name: str, step_index: int) -> None:
    """
    Save the current state snapshot for debugging.

    Args:
        state: Current state
        node_name: Name of the node
        step_index: Step index
    """
    snap_dir = settings.LOG_PATH / settings.run_id / "snapshots"
    snap_dir.mkdir(parents=True, exist_ok=True)
    snap_file = snap_dir / f"snapshot_{step_index}_{node_name}.json"
    try:
        snap_file.write_text(json.dumps(state, indent=2, default=str), encoding="utf-8")
    except Exception as e:
        logger.exception(f"Failed to write snapshot: {e}")


def merge_state_update(
    current_state: GraphState,
    state_update: dict | BaseModel,
    log_instance: Optional[logging.Logger] = None,
) -> None:
    """
    Merge the state update returned by a node into the global state, ensuring all keys are updated.

    Args:
        current_state: Current global state
        state_update: State update returned by a node
        log_instance: Optional logger instance for debug output
    """
    update_dict = {}
    if isinstance(state_update, dict):
        update_dict = state_update
    elif isinstance(state_update, BaseModel):
        update_dict = state_update.model_dump()

    # Update keys one by one to ensure nothing is missed
    log = log_instance or logger
    for key, value in update_dict.items():
        current_state[key] = value
        log.debug(f"Updated state['{key}'] = {type(value).__name__}")


def extract_llm_record(state_update: dict | BaseModel) -> Optional[dict]:
    """
    Extract the LLM usage record from a state update.

    Returns:
        LLM record dict or None
    """
    if isinstance(state_update, dict):
        return state_update.get("llm_record") or state_update.get("llm_gen_record")
    elif isinstance(state_update, BaseModel):
        data = state_update.model_dump()
        return data.get("llm_record") or data.get("llm_gen_record")
    return None
