import json
import logging
import re
import time
from datetime import datetime
from pathlib import Path

from langchain_community.callbacks import get_openai_callback
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate

from src.config.settings import settings
from src.core.llm_factory import LLMFactory
from src.core.models import FixerRecord, LLMConfig, LLMGenRecord

# ── Error diagnosis classification rules ──
_ENV_PATTERNS = [
    r"SSLError",
    r"SSL:",
    r"TLS",
    r"socket\.gaierror",
    r"DNS",
    r"Name or service not known",
    r"timed out",
    r"ConnectionRefused",
    r"COMMAND FAILED",
    r"ModuleNotFoundError",
    r"ImportError",
    r"No module named",
    r"ConnectionError",
    r"ConnectionResetError",
    r"OSError.*Errno",
    r"timeout",
    r"EHOSTUNREACH",
    r"ENETUNREACH",
]
_SCRIPT_PATTERNS = [
    r"SyntaxError",
    r"IndentationError",
    r"TypeError",
    r"AttributeError",
    r"ValueError",
    r"NameError",
    r"KeyError",
    r"IndexError",
    r"ZeroDivisionError",
    r"UnboundLocalError",
]


def _classify_error(error_msg: str) -> tuple[str, str]:
    """Rule-based pre-classification of error_msg.

    Returns:
        (diagnosis_type, diagnosis_detail)
        diagnosis_type: "env" | "script" | "mixed" | "unknown"
    """
    if not error_msg:
        return "unknown", "empty error message"

    env_hits = [p for p in _ENV_PATTERNS if re.search(p, error_msg, re.IGNORECASE)]
    script_hits = [
        p for p in _SCRIPT_PATTERNS if re.search(p, error_msg, re.IGNORECASE)
    ]

    if env_hits and script_hits:
        dtype = "mixed"
        detail = f"env=[{', '.join(env_hits)}]; script=[{', '.join(script_hits)}]"
    elif env_hits:
        dtype = "env"
        detail = f"matched: {', '.join(env_hits)}"
    elif script_hits:
        dtype = "script"
        detail = f"matched: {', '.join(script_hits)}"
    else:
        dtype = "unknown"
        detail = "no known pattern matched"

    return dtype, detail


class NodeFixer:
    def __init__(self):
        self.node_name = "Fixer"
        self.logger = logging.getLogger(self.node_name)
        self.logger.info(f"Initializing {self.node_name}...")

        # 1. Initialize LLM
        self.llm, self.llm_info = LLMFactory.create_llm("fixer_agent")

        # 2. Config and chain setup
        self.chain = self._build_chain()

    def _build_chain(self):
        """Build the LangChain repair chain (core structure)"""
        # Load prompt template from settings
        try:
            prompt_tpl = settings.PROMPTS["fixer_prompt"]["template"]
        except KeyError:
            raise KeyError(f"{self.node_name} prompt template not found in settings.")
        prompt = PromptTemplate.from_template(prompt_tpl)
        chain = prompt | self.llm | JsonOutputParser()
        return chain

    def execute(self, state: dict) -> FixerRecord:
        """
        Main execution entry point.
        """
        self.logger.info("Executing Code Fixer...")
        result = FixerRecord(agent_name=self.node_name)
        result.llm_config = LLMConfig(**self.llm_info)
        result.start_time = datetime.now().isoformat()

        # Get the error output from the last runner execution
        runner_records = state.get("runner_records", [])
        # Only consider runner records for the current credential (avoid bleed-over from previous credentials)
        offset = state.get("runner_records_offset", 0)
        current_runner_records = runner_records[offset:]
        runner_record = current_runner_records[-1] if current_runner_records else {}
        error_msg = runner_record.get("output", "")

        # Collect all commands executed so far within the current credential scope
        all_executed_commands = []
        for rec in current_runner_records:
            cmds = rec.get("executed_commands", [])
            all_executed_commands.extend(cmds)

        # --- Step 0: Rule-based error pre-classification ---
        diag_type, diag_detail = _classify_error(error_msg)
        result.diagnosis_type = diag_type
        result.diagnosis_detail = diag_detail
        self.logger.info(f"Error diagnosis: type={diag_type}, detail={diag_detail}")

        # --- Step: Attempt LLM repair ---
        self.logger.info("Calling LLM for repair...")
        start_ts = time.monotonic()
        try:
            with get_openai_callback() as cb:
                llm_result = self.chain.invoke(
                    {
                        "code_env": state["code_env_list"][-1],
                        "error_msg": error_msg,
                        "executed_env": {
                            "executed_commands": all_executed_commands,
                        },
                    }
                )

                # Validate LLM response format
                if not isinstance(llm_result, dict):
                    raise ValueError(f"LLM returned non-dict: {type(llm_result)}")
                if "code" not in llm_result:
                    raise ValueError("LLM response missing 'code' field")
                if "commands" not in llm_result:
                    llm_result[
                        "commands"
                    ] = []  # Missing field allowed; default to empty list
                if not isinstance(llm_result.get("commands"), list):
                    llm_result["commands"] = []  # Non-list value; reset to empty list

                # Merge LLM-returned diagnosis (if present)
                llm_diagnosis = llm_result.pop("diagnosis", None)
                if isinstance(llm_diagnosis, dict):
                    llm_dtype = llm_diagnosis.get("type", "")
                    llm_ddetail = llm_diagnosis.get("detail", "")
                    # LLM diagnosis can supplement or override rule-based classification
                    if llm_dtype and result.diagnosis_type in ("unknown", None):
                        result.diagnosis_type = llm_dtype
                    if llm_ddetail:
                        result.diagnosis_detail = (
                            result.diagnosis_detail or ""
                        ) + f" | llm: {llm_ddetail}"

                result.llm_result = llm_result
                result.status = "success"
                result.duration = round(time.monotonic() - start_ts, 4)
                # store LLM usage into the standardized `llm_record` field
                result.llm_record = LLMGenRecord(
                    created_at=datetime.now().isoformat(),
                    model_name=self.llm_info.get("model_name"),
                    duration_time=result.duration,
                    total_tokens=cb.total_tokens,
                    prompt_tokens=cb.prompt_tokens,
                    completion_tokens=cb.completion_tokens,
                )
        except Exception as e:
            self.logger.error(f"LLM fix failed: {e}")
            result.status = "error"
            result.error_msg = f"LLM error: {str(e)}"
            result.llm_result = {}  # Set empty dict on exception

        # finalize timing
        result.end_time = datetime.now().isoformat()
        return result

    def process(self, state: dict) -> dict:
        """Process wrapper to accept pipeline state and return structured result.

        Expected input: state or state['input_data'] containing keys like 'code', 'error_msg', 'env_config'.
        Returns a dict with `fixed_code`, `updated_env_config`, and `fixer_record` (serialized).
        """
        self.logger.info("NodeFixer.process called")

        res_record = self.execute(state)

        # Return only the incremental fix result to avoid double-appending via GraphState's operator.add
        code_env = res_record.llm_result
        delta_envs = []
        if isinstance(code_env, dict) and code_env.get("code"):
            # Force use of base_image from config, not the LLM-generated one
            code_env["base_image"] = settings.BASE_IMAGE
            delta_envs = [code_env]

        result_wrap = {
            "retry_count": state.get("retry_count", 0) + 1,
            "code_env_list": delta_envs,  # GraphState will merge via operator.add (append)
            "fixer_records": [res_record.model_dump()],  # also appended via operator.add
        }
        self.logger.info("NodeFixer.process completed")

        return result_wrap


# =================================================================
# Retain the if __name__ == "__main__": block
# =================================================================
if __name__ == "__main__":
    # Configure basic logging
    logging.basicConfig(level=logging.INFO)

    code_str = 'import requests print(requests.get("https://www.google.com", timeout=5).status_code)'
    test_status = {
        "code_env_list": [
            {
                "code": 'import requests print(requests.get("https://www.google.com", timeout=5).status_code)',
                "commands": ["pip install --no-cache-dir requests"],
                "base_image": settings.BASE_IMAGE,
            }
        ],
        "final_verification_result": 'File "/tmp/task_5e49938487624618a19df61166303abb.py", line 1\n    import requests print(requests.get("https://www.google.com", timeout=5).status_code)\n                    ^^^^^\nSyntaxError: invalid syntax',
        "runner_outputs": [
            'File "/tmp/task_5e49938487624618a19df61166303abb.py", line 1\n    import requests print(requests.get("https://www.google.com", timeout=5).status_code)\n                    ^^^^^\nSyntaxError: invalid syntax'
        ],
        "runner_records": [
            {
                "agent_name": "Runner",
                "start_time": "2026-02-20T22:45:34.644390",
                "end_time": "2026-02-20T22:45:34.821528",
                "duration": 1.3584,
                "status": "success",
                "error_msg": None,
                "llm_config": None,
                "llm_record": None,
                "script_content": 'import requests print(requests.get("https://www.google.com", timeout=5).status_code)',
                "env_vars": {
                    "http_proxy": "http://host.docker.internal:7894",
                    "https_proxy": "http://host.docker.internal:7894",
                    "ftp_proxy": "http://host.docker.internal:7894",
                    "all_proxy": "socks5h://host.docker.internal:7894",
                    "HTTP_PROXY": "http://host.docker.internal:7894",
                    "HTTPS_PROXY": "http://host.docker.internal:7894",
                    "ALL_PROXY": "socks5h://host.docker.internal:7894",
                    "no_proxy": "localhost,127.0.0.1,host.docker.internal",
                    "NO_PROXY": "localhost,127.0.0.1,host.docker.internal",
                    "PYTHONUNBUFFERED": "1",
                },
                "executed_commands": [
                    {
                        "command": "pip install --no-cache-dir requests",
                        "success": True,
                        "output": "",
                        "error": None,
                        "duration": 1.1805,
                    }
                ],
                "code_run_success": False,
                "output": 'File "/tmp/task_15062859a23b4e20b4cc4764896dccf7.py", line 1\n    import requests print(requests.get("https://www.google.com", timeout=5).status_code)\n                    ^^^^^\nSyntaxError: invalid syntax',
                "commands_execution_time": 1.1805,
                "script_execution_time": 0.1766,
            }
        ],
    }

    agent = NodeFixer()

    # Use process wrapper entry point, compatible with pipeline state
    result = agent.process(test_status)

    # Save result as JSON
    save_path = Path(
        settings.BASE_PATH / "agent_output_simple" / f"{Path(__file__).stem}.json"
    )
    save_path.parent.mkdir(exist_ok=True, parents=True)
    save_path.write_text(json.dumps(result, indent=4), encoding="utf-8")
    print(f"Result saved to: {save_path}")
