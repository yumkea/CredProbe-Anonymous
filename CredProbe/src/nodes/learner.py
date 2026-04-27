import json
import logging
import time
from datetime import datetime
from pathlib import Path

from src.config.settings import settings
from src.core.models import LearnerRecord
from src.graph.state import GraphState
from src.memory.recipe_store import RecipeStore


class NodeLearner:
    def __init__(self, memory_manager=None):
        """
        Initialize the Learner node.
        :param memory_manager: NodeGenerator.memory instance for recipe persistence.
                            If None, injection via external logic is expected.
        """
        self.node_name = "Learner"
        self.logger = logging.getLogger(self.node_name)
        self.logger.info("Initializing ...")

        # Memory manager reference
        self.memory = memory_manager

    def _detemplatize(self, raw_code: str, key_data: dict) -> str:
        """
        De-templatization: replace credential values between # region key_info and # endregion with placeholders
        """
        if not key_data:
            return raw_code

        start_marker = "# region key_info"
        end_marker = "# endregion"

        start_idx = raw_code.find(start_marker)
        end_idx = raw_code.find(end_marker)

        # If markers are not found, return the original code unchanged (only de-templatize within the marked region)
        if start_idx == -1 or end_idx == -1 or start_idx >= end_idx:
            self.logger.warning(
                f"Markers {start_marker} or {end_marker} not found. Skipping de-templatization."
            )
            return raw_code

        # Extract the region that needs de-templatization
        prefix = raw_code[: start_idx + len(start_marker)]
        region_content = raw_code[start_idx + len(start_marker) : end_idx]
        suffix = raw_code[end_idx:]

        # Sort key values by length descending to prevent short strings from corrupting longer ones
        sorted_keys = sorted(
            key_data.items(), key=lambda x: len(str(x[1])), reverse=True
        )

        for k, v in sorted_keys:
            str_v = str(v)
            # Skip very short values (e.g. "1", "true") to avoid unintended replacements
            if v and len(str_v) > 2:
                # Convert to a Python format-string compatible placeholder
                placeholder = f"{{{{key_data['{k}']}}}}"
                region_content = region_content.replace(str_v, placeholder)
                # Also handle escaped string literals (e.g. \n stored as \\n in source)
                escaped_v = (
                    str_v
                    .replace("\\", "\\\\")
                    .replace("\n", "\\n")
                    .replace("\r", "\\r")
                    .replace("\t", "\\t")
                    .replace('"', '\\"')
                )
                if escaped_v != str_v:
                    region_content = region_content.replace(escaped_v, placeholder)

        return prefix + region_content + suffix

    def process(self, state: GraphState) -> dict:
        """
        Standard LangGraph node entry point
        """
        self.logger.info("Executing ...")
        final_verification_result = state.get("final_verification_result")

        # prepare learner record
        start_ts = time.monotonic()
        start_time = datetime.now().isoformat()

        learner_record = LearnerRecord(
            agent_name=self.node_name,
            status="idle",
            start_time=start_time,
        )

        # Only learn when verification passed
        if isinstance(
            final_verification_result, str
        ) and final_verification_result.startswith("[VALID]"):
            try:
                key_info = state.get("key_info", {})
                key_data = key_info.get("key_data", {})
                code_env = state["code_env_list"][-1]
                raw_code = code_env["code"]

                # 1. De-templatize verified code
                self.logger.info("De-templatizing verified code...")
                template_code = self._detemplatize(raw_code, key_data)

                # 1.5 Validate de-templatization: ensure no original credential values remain in the template
                leaked_keys = []
                for k, v in key_data.items():
                    str_v = str(v)
                    if len(str_v) > 2 and str_v in template_code:
                        leaked_keys.append(k)
                if leaked_keys:
                    self.logger.warning(
                        f"De-templatization incomplete: original values for {leaked_keys} "
                        f"still present in template. Skipping memory save."
                    )
                    learner_record.status = "detemplatize_failed"
                    learner_record.memory_saved = False
                    learner_record.end_time = datetime.now().isoformat()
                    learner_record.duration = round(time.monotonic() - start_ts, 4)
                    return {
                        "learner_record": learner_record.model_dump(),
                    }

                # populate record fields
                learner_record.key_type = key_info.get("key_type")
                learner_record.key_keys = list(key_data.keys())
                learner_record.code_template = template_code
                learner_record.commands = code_env.get("commands", [])
                # 2. Save to memory store (Recipe)
                if self.memory:
                    # check for existing recipe first if supported, otherwise save directly
                    try:
                        # Use search_no_count to check existence (does not increment hit_count)
                        if hasattr(self.memory, "search_no_count"):
                            exists = self.memory.search_no_count(
                                learner_record.key_type, learner_record.key_keys
                            )
                        elif hasattr(self.memory, "search"):
                            exists = self.memory.search(
                                learner_record.key_type, learner_record.key_keys
                            )
                        else:
                            exists = False

                        if not exists:
                            self.memory.add_recipe(
                                key_type=learner_record.key_type,
                                key_keys=learner_record.key_keys,
                                code_template=template_code,
                                commands=learner_record.commands,
                            )
                            learner_record.memory_saved = True
                            memory_path = getattr(self.memory, "store_path", None)
                            learner_record.memory_path = (
                                str(memory_path) if memory_path else None
                            )
                            self.logger.info(
                                "Successfully learned new recipe and saved to memory."
                            )
                        else:
                            learner_record.memory_saved = False
                            # Recipe already exists; increment its success_count
                            if hasattr(self.memory, "increment_success_count"):
                                self.memory.increment_success_count(
                                    learner_record.key_type, learner_record.key_keys
                                )
                            self.logger.info(
                                "Recipe already exists in memory; incremented success_count."
                            )
                    except Exception as e:
                        learner_record.memory_saved = False
                        learner_record.memory_error = str(e)
                        self.logger.error(f"Error saving recipe: {e}")
                else:
                    learner_record.memory_saved = False
                    self.logger.warning(
                        "Memory manager not found, skipping recipe save."
                    )

                learner_record.status = "success"
            except Exception as e:
                learner_record.status = "error"
                learner_record.memory_error = str(e)
                self.logger.error(f"Error during learning process: {str(e)}")

        # finalize timing
        end_time = datetime.now().isoformat()
        learner_record.end_time = end_time
        learner_record.duration = round(time.monotonic() - start_ts, 4)

        return {"learner_record": learner_record.model_dump()}


# =================================================================
# Retain the if __name__ == "__main__": block for unit testing
# =================================================================
if __name__ == "__main__":
    # Mock test data (uses a real RecipeStore for persistence)
    test_state = {
        "key_info": {
            "key_type": "Postgres",
            "key_data": {
                "username": "testuser",
                "password": "TestPass123!",
                "host": "219.223.206.186",
                "port": "5433",
            },
        },
        "code_env_list": [
            {
                "code": '# pip install psycopg2-binary\nimport socket\nimport psycopg2\nfrom psycopg2 import OperationalError\n\n# region key_info\nusername = "testuser"\npassword = "TestPass123!"\nhost = "219.223.206.186"\nport = 5433\n# endregion\n\n\ndef tcp_reachability_check() -> None:\n    with socket.create_connection((host, port), timeout=6):\n        return\n\n\ndef postgres_auth_check() -> str:\n    conn = psycopg2.connect(\n        host=host,\n        port=port,\n        user=username,\n        password=password,\n        dbname="postgres",\n        connect_timeout=6,\n        sslmode="prefer",\n    )\n    try:\n        with conn.cursor() as cur:\n            cur.execute("SELECT current_user;")\n            current_user = cur.fetchone()[0]\n            cur.execute("SELECT version();")\n            version = cur.fetchone()[0]\n        return f"current_user={current_user}; version={version}"\n    finally:\n        conn.close()\n\n\ndef main() -> None:\n    try:\n        tcp_reachability_check()\n    except (socket.timeout, OSError) as exc:\n        print(f"[INVALID]: cannot establish TCP connection to {host}:{port} ({exc})")\n        return\n\n    try:\n        proof = postgres_auth_check()\n        print(f"[VALID]: connected to {host}:{port}; {proof}")\n        return\n    except OperationalError as exc:\n        msg = str(exc).strip().replace("\\n", " ")\n        if "password authentication failed" in msg.lower():\n            print(\n                f"[WARNING]: service reachable at {host}:{port}; authentication rejected (password authentication failed)"\n            )\n            return\n        if "no pg_hba.conf entry" in msg.lower():\n            print(\n                f"[WARNING]: service reachable at {host}:{port}; connection rejected by pg_hba.conf rules ({msg})"\n            )\n            return\n        if "does not exist" in msg.lower() and "database" in msg.lower():\n            print(\n                f"[WARNING]: service reachable at {host}:{port}; database \'postgres\' not accessible/does not exist ({msg})"\n            )\n            return\n        print(f"[WARNING]: service reachable at {host}:{port}; authentication/handshake failed ({msg})")\n        return\n\n\nif __name__ == "__main__":\n    main()\n',
                "commands": ["pip install --no-cache-dir psycopg2-binary"],
                "base_image": settings.BASE_IMAGE,
            }
        ],
        "final_verification_result": "[VALID]: connected to 219.223.206.186:5433; current_user=testuser; version=PostgreSQL 15.15 (Debian 15.15-1.pgdg13+1) on x86_64-pc-linux-gnu, compiled by gcc (Debian 14.2.0-19) 14.2.0, 64-bit",
    }

    # Instantiate and run, using the memory path from settings
    store = RecipeStore(settings.MEMORY_PATH)
    agent = NodeLearner(memory_manager=store)
    logger = agent.logger
    result = agent.process(test_state)
    
    save_path = Path(
        settings.BASE_PATH / "agent_output_simple" / f"{Path(__file__).stem}.json"
    )
    save_path.parent.mkdir(exist_ok=True, parents=True)
    # result may be a Pydantic model

    save_path.write_text(json.dumps(result, indent=4), encoding="utf-8")

    logger.info("Learning result saved to: %s", save_path)
    # print(f"Extraction Result: \n{result}")

    # Print memory file location and contents for verification
    try:
        mem_path = settings.MEMORY_PATH
        logger.info("Memory saved to: %s", mem_path)
        with open(mem_path, "r", encoding="utf-8") as f:
            logger.debug("Memory store content loaded from: %s", mem_path)
            # print(json.dumps(json.loads(f.read()), indent=2))
    except Exception as e:
        logger.error("Failed to read memory file: %s", e)
