"""
Graph engine: contains the `AppEngine` class refactored from `src/app.py`.

This module implements the application core (workflow initialization, state
management and execution) so other modules can import the engine directly.
"""
import copy
import io
import json
import logging
import threading
import time
from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from src.config.init_logger import ArtifactManager
from src.config.settings import settings
from src.graph.state import GraphState
from src.graph.topology import create_workflow
from src.utils.app_utils import (
	save_state_snapshot,
)

logger = logging.getLogger("App")

class AppEngine:
	"""Ping_Key application main class; manages workflow execution and state persistence."""

	_memory_cleared = False
	_memory_lock = threading.Lock()

	def __init__(self, log_path: Optional[str] = None):
		self._maybe_clear_memory()
		self.workflow, self.runner = create_workflow()
		self.log_manager = ArtifactManager(log_path or settings.LOG_PATH / settings.run_id)
		self.logger = logging.getLogger("AppEngine")

	@classmethod
	def _maybe_clear_memory(cls):
		"""Clear the memory file on startup if clear_memory_on_start is set in config.toml (runs only once)."""
		with cls._memory_lock:
			if cls._memory_cleared:
				return
			cls._memory_cleared = True

			_logger = logging.getLogger("AppEngine")
			mem_path = settings.MEMORY_PATH

			if not settings.CLEAR_MEMORY_ON_START:
				_logger.info("clear_memory_on_start=false, keeping memory file: %s", mem_path)
				return

			if not mem_path.exists() or mem_path.stat().st_size == 0:
				_logger.info("Memory file does not exist or is empty, no cleanup needed: %s", mem_path)
				return

			trash_dir = mem_path.parent / ".trash"
			trash_dir.mkdir(parents=True, exist_ok=True)
			timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
			archived_name = f"{mem_path.stem}_{timestamp}{mem_path.suffix}"
			archived_path = trash_dir / archived_name
			mem_path.rename(archived_path)
			_logger.info("Memory file archived to: %s", archived_path)

			mem_path.write_text("[]", encoding="utf-8")

	def _build_clean_output(self, raw_state: dict, elapsed_time: float, log_lines: list[str]) -> dict:
		"""
		Build a structured output JSON from the raw GraphState.
		Only user-facing fields are retained; debug data is written to the log directory.
		"""
		# --- summary ---
		summary = {
			"audit_file": raw_state.get("audit_file_path", ""),
			"media_type": raw_state.get("media_type", ""),
			"total_credentials": len(raw_state.get("key_info_list", [])),
			"workflow_time_seconds": round(elapsed_time, 2),
			"timestamp": datetime.now().isoformat(),
		}

		# --- extraction ---
		er = raw_state.get("extractor_record", {})
		extraction = {
			"status": er.get("status", "unknown"),
			"duration_seconds": er.get("duration", 0),
			"llm_record": er.get("llm_record"),
		}

		# --- extracted_credentials (with id) ---
		key_info_list = raw_state.get("key_info_list", [])
		extracted_credentials = []
		for i, ki in enumerate(key_info_list):
			item = {"id": i}
			item.update(ki)
			extracted_credentials.append(item)

		# --- credentials and details (built from all_verification_results) ---
		all_vr = raw_state.get("all_verification_results", [])

		credentials = []
		details = []
		for vr in all_vr:
			cred_idx = vr.get("credential_index", 0)
			ki = vr.get("key_info", {})

			# credentials entry
			cred_entry = {
				"id": cred_idx,
				"key_type": ki.get("key_type", "Unknown"),
				"key_data": ki.get("key_data", {}),
				"verification_result": vr.get("verification_result", "N/A"),
				"timestamp": vr.get("timestamp", ""),
			}
			credentials.append(cred_entry)

			# details entry: full process record for each credential
			detail_entry = {
				"id": cred_idx,
				"key_info": ki,
				"verification_result": vr.get("verification_result", "N/A"),
				"recipe_source": vr.get("recipe_source", ""),
				"retry_count": vr.get("retry_count", 0),
				"generator_record": self._clean_generator_record(vr.get("generator_record", {})),
				"code_env_list": vr.get("code_env_list", []),
				"runner_outputs": vr.get("runner_outputs", []),
				"runner_records": [
					self._clean_runner_record(rr) for rr in vr.get("runner_records", [])
				],
				"fixer_records": [
					self._clean_fixer_record(fr) for fr in vr.get("fixer_records", [])
				],
				"learner_record": self._clean_learner_record(vr.get("learner_record", {})),
			}
			details.append(detail_entry)

		# --- Assemble final output ---
		output = {
			"summary": summary,
			"config": raw_state.get("config_flags", {}),
			"extracted_credentials": extracted_credentials,
			"credentials": credentials,
			"extraction": extraction,
			"details": details,
			"logs": log_lines,
		}

		return output

	def _clean_runner_record(self, rr: dict) -> dict:
		if not rr:
			return {}
		return {
			"start_time": rr.get("start_time"),
			"end_time": rr.get("end_time"),
			"duration": rr.get("duration", 0),
			"status": rr.get("status"),
			"code_run_success": rr.get("code_run_success", False),
			"output": rr.get("output"),
			"error_msg": rr.get("error_msg"),
			"container_id": rr.get("container_id"),
			"commands_execution_time": rr.get("commands_execution_time", 0),
			"script_execution_time": rr.get("script_execution_time", 0),
			"executed_commands": [
				{"command": cmd.get("command", ""), "success": cmd.get("success", False)}
				for cmd in (rr.get("executed_commands") or [])
			],
		}

	def _clean_fixer_record(self, fr: dict) -> dict:
		if not fr:
			return {}
		return {
			"start_time": fr.get("start_time"),
			"end_time": fr.get("end_time"),
			"duration": fr.get("duration", 0),
			"status": fr.get("status"),
			"error_msg": fr.get("error_msg"),
			"llm_record": fr.get("llm_record"),
			"diagnosis_type": fr.get("diagnosis_type"),
			"diagnosis_detail": fr.get("diagnosis_detail"),
		}

	def _clean_learner_record(self, lr: dict) -> dict | None:
		if not lr:
			return None
		return {
			"status": lr.get("status"),
			"duration": lr.get("duration", 0),
			"key_type": lr.get("key_type"),
			"memory_saved": lr.get("memory_saved", False),
		}

	def _clean_generator_record(self, gr: dict) -> dict | None:
		if not gr:
			return None
		return {
			"status": gr.get("status"),
			"duration": gr.get("duration", 0),
			"recipe_source": gr.get("recipe_source"),
			"llm_record": gr.get("llm_record"),
		}

	def run(self, initial_state: GraphState) -> dict:
		"""
		Execute the workflow and return a structured result dict.
		The raw GraphState and logs are saved to the log directory.
		"""
		start_time = time.time()
		self.logger.info("Workflow started, log path: %s", self.log_manager.output_path)

		# --- Log config_flags on startup to confirm ablation settings are active ---
		flags = initial_state.get("config_flags", {})
		enable_memory    = flags.get("enable_memory",    True)
		enable_diagnosis = flags.get("enable_diagnosis", True)
		self.logger.info(
			"[Config] enable_memory=%s | enable_diagnosis=%s",
			enable_memory, enable_diagnosis,
		)
		if not enable_memory:
			self.logger.info("[Config] Memory recall (Generator) and Learner are DISABLED")
		if not enable_diagnosis:
			self.logger.info("[Config] Fixer (self-correction) is DISABLED")

		# Capture logs to an in-memory buffer during workflow execution
		log_buffer = io.StringIO()
		stream_handler = logging.StreamHandler(log_buffer)
		stream_handler.setLevel(logging.DEBUG)
		stream_handler.setFormatter(
			logging.Formatter('%(asctime)s - [%(levelname)s] - [%(name)s] - %(message)s')
		)

		root_logger = logging.getLogger()
		original_root_level = root_logger.level
		original_disable_level = logging.root.manager.disable
		if original_disable_level != logging.NOTSET:
			logging.disable(logging.NOTSET)
		if original_root_level > logging.INFO:
			root_logger.setLevel(logging.INFO)
		root_logger.addHandler(stream_handler)

		current_state: GraphState = initial_state
		step_idx = 0
		generator_count = 0
		fixer_count = 0

		try:
			for event in self.workflow.stream(initial_state):
				step_idx += 1
				for node_name, state_update in event.items():
					self.logger.info("Node completed: %s (step %d)", node_name, step_idx)

					# Sync state updates: only Annotated[list, operator.add] fields use extend
					_ADD_FIELDS = {"runner_records", "runner_outputs", "fixer_records", "code_env_list", "all_verification_results"}
					def _merge(dst: dict, upd: dict):
						for k, v in upd.items():
							if k in _ADD_FIELDS and isinstance(v, list) and isinstance(dst.get(k), list):
								dst[k].extend(v)
							else:
								dst[k] = v

					if isinstance(state_update, dict):
						_merge(current_state, state_update)
					elif isinstance(state_update, BaseModel):
						_merge(current_state, state_update.model_dump())

					# Save state snapshot to the log directory (not included in output JSON)
					state_copy = copy.deepcopy(current_state)
					save_state_snapshot(state_copy, node_name, step_idx)

					# Save generated script
					if node_name == "generator":
						generator_count += 1
						cred_idx = current_state.get("current_credential_index", 0)
						try:
							cel = current_state.get("code_env_list") or []
							gen_code = cel[-1].get("code") if cel and isinstance(cel[-1], dict) else None
						except Exception:
							gen_code = None
						if gen_code:
							filename = f"generated_script_cred{cred_idx}_v{generator_count}.py"
							try:
								self.log_manager.save_artifact(filename, gen_code)
								self.logger.info("Saved generated script: %s", filename)
							except Exception as e:
								self.logger.error("Failed to save generated script: %s", e)

					# Save fixed script
					if node_name == "fixer":
						fixer_count += 1
						cred_idx = current_state.get("current_credential_index", 0)
						try:
							cel = current_state.get("code_env_list") or []
							fixed_code = cel[-1].get("code") if cel and isinstance(cel[-1], dict) else None
						except Exception:
							fixed_code = None
						if fixed_code:
							filename = f"fixed_script_cred{cred_idx}_v{fixer_count}.py"
							try:
								self.log_manager.save_artifact(filename, fixed_code)
								self.logger.info("Saved fixed script: %s", filename)
							except Exception as e:
								self.logger.error("Failed to save fixed script: %s", e)

			elapsed_time = time.time() - start_time
			self.logger.info("Workflow completed, total time: %.2fs", elapsed_time)

			# Log verification result for each credential
			all_vr = current_state.get("all_verification_results", [])
			if all_vr:
				self.logger.info("Credentials verified: %d", len(all_vr))
				for i, vr in enumerate(all_vr, 1):
					kt = vr.get("key_info", {}).get("key_type", "Unknown")
					result = vr.get("verification_result", "N/A")
					self.logger.info("  #%d [%s]: %s", i, kt, result)

			# Save raw state to log directory (debug only; not included in main output)
			try:
				raw_state_path = self.log_manager.base_path / "raw_state.json"
				raw_state_path.write_text(
					json.dumps(current_state, indent=2, default=str, ensure_ascii=False),
					encoding="utf-8"
				)
				self.logger.info("Raw state saved to: %s", raw_state_path)
			except Exception as e:
				self.logger.error("Failed to save raw state: %s", e)

			# Write captured logs to file
			try:
				root_logger.removeHandler(stream_handler)
			except Exception:
				pass
			finally:
				root_logger.setLevel(original_root_level)
			log_contents = log_buffer.getvalue() or ""
			log_buffer.close()
			log_lines = [line for line in log_contents.splitlines()] if log_contents else []
			if log_contents:
				try:
					log_file_path = self.log_manager.base_path / "workflow_logs.txt"
					log_file_path.write_text(log_contents, encoding="utf-8")
				except Exception:
					pass

			# Build structured output
			return self._build_clean_output(current_state, elapsed_time, log_lines)

		finally:
			try:
				if self.runner:
					self.runner._cleanup()
			except Exception as e:
				self.logger.warning("Failed to cleanup runner container: %s", e)
			try:
				root_logger.removeHandler(stream_handler)
			except Exception:
				pass
			finally:
				root_logger.setLevel(original_root_level)
				logging.disable(original_disable_level)