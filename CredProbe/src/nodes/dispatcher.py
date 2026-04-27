"""
Credential dispatch nodes:
- CredentialDispatcher: pops the next credential from key_info_list and sets it as the current target
- CredentialDone: records the verification result for the current credential and advances the index
"""

import logging
from datetime import datetime

from src.graph.state import GraphState


class CredentialDispatcher:
    """Fetch the credential at the current index from key_info_list and reset verification-related state."""

    def __init__(self):
        self.node_name = "CredentialDispatcher"
        self.logger = logging.getLogger(self.node_name)

    def process(self, state: GraphState) -> dict:
        index = state.get("current_credential_index", 0)
        key_info_list = state.get("key_info_list", [])

        if index >= len(key_info_list):
            self.logger.warning(
                f"Credential index {index} out of range (total {len(key_info_list)})"
            )
            return {
                "key_info": {},
                "final_verification_result": "[NO MORE CREDENTIALS]",
            }

        current_key = key_info_list[index]
        key_type = current_key.get("key_type", "Unknown")

        self.logger.info(
            "Processing credential [%d/%d]: %s", index + 1, len(key_info_list), key_type
        )

        return {
            "key_info": current_key,
            "retry_count": 0,
            "runner_records_offset": len(state.get("runner_records", [])),
            "fixer_records_offset": len(state.get("fixer_records", [])),
            "code_env_list_offset": len(state.get("code_env_list", [])),
            "final_verification_result": None,
        }


class CredentialDone:
    """Record the verification result for the current credential and advance the index."""

    def __init__(self):
        self.node_name = "CredentialDone"
        self.logger = logging.getLogger(self.node_name)

    def process(self, state: GraphState) -> dict:
        index = state.get("current_credential_index", 0)
        key_info_list = state.get("key_info_list", [])
        key_info = state.get("key_info", {})
        verification_result = state.get("final_verification_result") or "[NO RESULT]"
        key_type = key_info.get("key_type", "Unknown")

        self.logger.info(
            f"Credential [{index + 1}/{len(key_info_list)}] ({key_type}) done: {verification_result}"
        )

        # Get offsets and slice records for the current credential
        runner_offset = state.get("runner_records_offset", 0)
        fixer_offset = state.get("fixer_records_offset", 0)
        code_env_offset = state.get("code_env_list_offset", 0)

        cred_runner_records = state.get("runner_records", [])[runner_offset:]
        cred_runner_outputs = state.get("runner_outputs", [])[runner_offset:]
        cred_fixer_records = state.get("fixer_records", [])[fixer_offset:]
        cred_code_env_list = state.get("code_env_list", [])[code_env_offset:]

        # Build the complete verification record for the current credential (with detailed process data)
        credential_result = {
            "credential_index": index,
            "key_info": key_info,
            "verification_result": verification_result,
            "timestamp": datetime.now().isoformat(),
            # Detailed process data for each credential
            "generator_record": state.get("generator_record", {}),
            "recipe_source": state.get("recipe_source", ""),
            "retry_count": state.get("retry_count", 0),
            "code_env_list": cred_code_env_list,
            "runner_outputs": cred_runner_outputs,
            "runner_records": cred_runner_records,
            "fixer_records": cred_fixer_records,
            "learner_record": state.get("learner_record") or {},
        }

        # Build a summary final_verification_result across all credentials
        # Collect previous results + current result
        all_prev = state.get("all_verification_results", [])
        all_results = list(all_prev) + [credential_result]

        summary_parts = []
        for r in all_results:
            kt = r.get("key_info", {}).get("key_type", "Unknown")
            vr = r.get("verification_result", "N/A")
            summary_parts.append(f"[{kt}]: {vr}")
        final_summary = " | ".join(summary_parts)

        next_index = index + 1

        return {
            "current_credential_index": next_index,
            "all_verification_results": [credential_result],  # operator.add will append
            "final_verification_result": final_summary,
        }
