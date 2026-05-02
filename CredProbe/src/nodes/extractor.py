import json
import logging
import time
from datetime import datetime
from pathlib import Path

from langchain_community.callbacks import get_openai_callback
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate

from src.config.settings import settings
from src.core.llm_factory import LLMFactory
from src.core.models import ExtractorRecord, LLMGenRecord
from src.graph.state import GraphState
from src.tools import MediaProcessor, get_file_type

MAX_FILE_SIZE = 50000


class NodeExtractor:
    def __init__(self):
        self.node_name = "Extractor"
        self.logger = logging.getLogger(
            self.node_name
        )  # logger is configured in src/config/init_logger.py, do not modify @*****
        self.prompt_map = settings.PROMPTS
        self.llm, self.llm_info = LLMFactory.create_llm("extractor_agent")
        self.media_processor = MediaProcessor()

    @staticmethod
    def _is_duplicate(a: dict, b: dict) -> bool:
        """Check whether two credential objects are different parsed forms of the same credential."""
        if a.get("key_type") != b.get("key_type"):
            return False

        a_data = a.get("key_data", {})
        b_data = b.get("key_data", {})
        if not a_data or not b_data:
            return False

        # Strategy 1: same key_type and identical host+port → treat as the same service instance
        if "host" in a_data and "host" in b_data:
            if a_data["host"] == b_data["host"]:
                a_port = a_data.get("port", "")
                b_port = b_data.get("port", "")
                if a_port == b_port:
                    return True

        # Strategy 2: value overlap ≥ 70% → treat as different parses of the same credential
        # Ignore values with length ≤ 1 (e.g. "0") to avoid noise from short generic values
        a_vals = {
            str(v).strip().lower() for v in a_data.values() if len(str(v).strip()) > 1
        }
        b_vals = {
            str(v).strip().lower() for v in b_data.values() if len(str(v).strip()) > 1
        }
        if a_vals and b_vals:
            intersection = a_vals & b_vals
            smaller = min(len(a_vals), len(b_vals))
            if smaller > 0 and len(intersection) / smaller >= 0.7:
                return True

        # Strategy 3: URL ↔ split-field cross-validation
        # If one side has a url/endpoint containing ://, and the other has multiple split fields,
        # and all non-URL split field values are substrings of that URL → treat as the same credential
        for src, dst in [(a_data, b_data), (b_data, a_data)]:
            url_val = src.get("url") or src.get("endpoint") or ""
            if "://" in url_val and len(dst) > 1:
                dst_core = [
                    str(v).strip()
                    for v in dst.values()
                    if len(str(v).strip()) > 1 and "://" not in str(v)
                ]
                if dst_core and all(v in url_val for v in dst_core):
                    return True

        return False

    @staticmethod
    def _normalize_pem_values(credentials: list[dict]) -> list[dict]:
        """Ensure PEM-format credential values end with a newline to avoid ssh-keygen/OpenSSL parse failures."""
        for cred in credentials:
            key_data = cred.get("key_data")
            if not isinstance(key_data, dict):
                continue
            for field, value in key_data.items():
                if (
                    isinstance(value, str)
                    and "-----BEGIN " in value
                    and "-----END " in value
                ):
                    if not value.endswith("\n"):
                        key_data[field] = value + "\n"
        return credentials

    @staticmethod
    def _deduplicate_credentials(credentials: list[dict]) -> list[dict]:
        """Deduplicate extraction results, retaining the version with the most fields."""
        if len(credentials) <= 1:
            return credentials

        result: list[dict] = []
        for cred in credentials:
            merged = False
            for i, existing in enumerate(result):
                if NodeExtractor._is_duplicate(existing, cred):
                    # Keep the version with more key_data fields
                    if len(cred.get("key_data", {})) > len(
                        existing.get("key_data", {})
                    ):
                        result[i] = cred
                    merged = True
                    break
            if not merged:
                result.append(cred)
        return result

    def _retrieve_content(self, audit_file_path: str) -> str:
        """
        Read the content of the file to be audited (supports multimodal: text, image, audio/video).
        """
        if not audit_file_path:
            return ""

        path = Path(audit_file_path)
        if not path.exists() or not path.is_file():
            return ""

        try:
            root_logger = logging.getLogger()
            original_root_level = root_logger.level
            original_disable_level = logging.root.manager.disable
            original_handlers = list(root_logger.handlers)

            # Use MediaProcessor to auto-detect and process file content (including direct text reading)
            content = self.media_processor.process(str(path))

            # Some media backends (e.g., OCR toolchains) may mutate global logging
            # state and suppress subsequent workflow INFO logs. Restore root logger.
            try:
                if logging.root.manager.disable != logging.NOTSET:
                    logging.disable(logging.NOTSET)

                if root_logger.level > logging.INFO:
                    root_logger.setLevel(logging.INFO)

                if not root_logger.handlers and original_handlers:
                    for handler in original_handlers:
                        root_logger.addHandler(handler)
            except Exception:
                # never block extraction result because of logging restoration
                pass

            if not content:
                self.logger.warning(f"No content extracted from {path.name}")
                return ""

            # Log file info
            self.logger.info(
                f"Extractor context: Processed {path.name} via MediaProcessor"
            )
            return f"\n[Source: {path.name}]\n{str(content)[:MAX_FILE_SIZE]}\n"
        except Exception as e:
            self.logger.error(f"Failed to process file {audit_file_path}: {e}")
            return ""

    def process(self, state: GraphState) -> dict:
        self.logger.info("Start analyzing context...")
        # timing
        start_ts = time.monotonic()
        start_time = datetime.now().isoformat()

        # --- Ablation Check ---
        # TODO: Is ablation context still needed here?
        self.logger.info("Parsing with audit files")
        audit_content = self._retrieve_content(state["audit_file_path"])

        # 2. Prepare prompt; raise immediately if missing
        prompt_str = self.prompt_map["extractor_prompt"]["template"]
        if not prompt_str:
            raise ValueError(f"Prompt of {self.node_name} not found in prompt map.")

        # Pre-initialize token counters to avoid undefined variable errors on exceptions
        total_tokens = prompt_tokens = completion_tokens = 0
        llm_duration = 0.0

        try:
            with get_openai_callback() as cb:
                # 3. LLM extraction
                prompt_input = {"audit_content": audit_content}

                # Use PromptTemplate to ensure correct escaping
                prompt_tmpl = ChatPromptTemplate.from_template(prompt_str)
                chain = prompt_tmpl | self.llm | JsonOutputParser()

                llm_start = time.monotonic()
                key_info = chain.invoke(prompt_input)
                llm_duration = round(time.monotonic() - llm_start, 4)

                total_tokens = cb.total_tokens
                prompt_tokens = cb.prompt_tokens
                completion_tokens = cb.completion_tokens

            # Normalize to list format
            if isinstance(key_info, dict):
                # Single credential dict — wrap in list (backward compat with older LLM outputs)
                if key_info.get("key_type") in [None, "None", "Unknown"]:
                    key_info_list = []
                else:
                    key_info_list = [key_info]
            elif isinstance(key_info, list):
                # Filter out invalid entries
                key_info_list = [
                    item
                    for item in key_info
                    if isinstance(item, dict)
                    and item.get("key_type") not in [None, "None", "Unknown"]
                ]
            else:
                key_info_list = []

            if not key_info_list:
                self.logger.error(
                    f"Extractor failed to extract valid information from content. Raw output: {key_info}"
                )
            else:
                self.logger.info(
                    f"success, Found {len(key_info_list)} credential(s): {key_info_list}"
                )

            status = "success"
        except TimeoutError as e:
            self.logger.error(f"Timeout during LLM invocation: {e}")
            key_info_list = []
            status = "failed"
        except Exception as e:
            self.logger.error(f"{str(e)}")
            key_info_list = []
            status = "failed"

        extractor_record = ExtractorRecord(
            agent_name=self.node_name,
            start_time=start_time,
            status=status,
            llm_config=self.llm_info,
            audit_content=audit_content,
            key_info=key_info_list,
        )

        try:
            extractor_record.llm_record = LLMGenRecord(
                model_name=self.llm_info.get("model_name"),
                duration_time=llm_duration,
                total_tokens=total_tokens,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
            )
        except Exception:
            self.logger.error("Failed to create LLMGenRecord")

        # finish timing
        end_time = datetime.now().isoformat()
        duration = round(time.monotonic() - start_ts, 4)
        extractor_record.end_time = end_time
        extractor_record.duration = duration

        # Handle both single dict and list of dicts from LLM
        key_info_final = extractor_record.key_info
        if not isinstance(key_info_final, list):
            key_info_final = [key_info_final] if key_info_final else []

        # Filter out invalid entries
        key_info_final = [
            item
            for item in key_info_final
            if isinstance(item, dict)
            and item.get("key_type") not in [None, "None", "Unknown"]
        ]

        # Normalize PEM credential values (LLM may strip trailing newline)
        key_info_final = self._normalize_pem_values(key_info_final)

        # Dedup: merge different parses of the same credential, keep the version with most fields
        before_dedup = len(key_info_final)
        key_info_final = self._deduplicate_credentials(key_info_final)
        if before_dedup > len(key_info_final):
            self.logger.info(
                f"Deduplicated credentials: {before_dedup} -> {len(key_info_final)}"
            )

        self.logger.info(
            f"Extracted {len(key_info_final)} credential(s) from {state['audit_file_path']}"
        )

        result_wrap = {
            "key_info_list": key_info_final,
            "key_info": {},
            "current_credential_index": 0,
            "extractor_record": extractor_record.model_dump(),
            "media_type": get_file_type(state["audit_file_path"]),
            "final_verification_result": "[NO KEY INFO FOUND]"
            if not key_info_final
            else None,
        }

        return result_wrap


if __name__ == "__main__":
    # Simple test
    extractor = NodeExtractor()
    test_state = {
        # "audit_file_path": "tmp/main.py",
        # "audit_file_path": "tmp/audio_001.mp3",
        # "audit_file_path": "tmp/chat_1.mp4",
        "audit_file_path": "tmp/chat_01.png",
    }
    result = extractor.process(test_state)
    save_path = Path(
        settings.BASE_PATH / "agent_output_simple" / f"{Path(__file__).stem}.json"
    )
    save_path.parent.mkdir(exist_ok=True, parents=True)
    # result may be a Pydantic model

    save_path.write_text(json.dumps(result, indent=4), encoding="utf-8")

    print(f"Result saved to {save_path}")
