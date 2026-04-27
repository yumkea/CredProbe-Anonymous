import base64
import io
import json
import logging
import os
import re
import shlex
import sys
import tarfile
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

import docker

from src.config.settings import settings
from src.core.models import RunnerRecord


class NodeRunner:
    def __init__(self, image=None, code_timeout=None):
        #
        self.node_name = "Runner"
        self.logger = logging.getLogger(self.node_name)
        #
        self.logger.info(f"initialize {self.node_name}...")
        self.image = image or settings.BASE_IMAGE

        # ── Load container proxy and SSL settings from config file ──
        self.proxy_env = {}
        # pip mirror: injected into the container via PIP_INDEX_URL environment variable, takes effect at runtime
        pip_mirror = settings.CONTAINER_PIP_MIRROR
        if pip_mirror:
            self.proxy_env["PIP_INDEX_URL"] = pip_mirror
            self.proxy_env["PIP_TRUSTED_HOST"] = pip_mirror.split("//")[-1].split("/")[
                0
            ]
            self.logger.info(f"Container pip mirror: {pip_mirror}")

        if settings.CONTAINER_PROXY_ENABLED:
            proxy_host = settings.CONTAINER_PROXY_HOST
            proxy_port = settings.CONTAINER_PROXY_PORT
            proxy_url = f"http://{proxy_host}:{proxy_port}"
            no_proxy = settings.CONTAINER_NO_PROXY

            self.proxy_env.update(
                {
                    "http_proxy": proxy_url,
                    "https_proxy": proxy_url,
                    "ftp_proxy": proxy_url,
                    "all_proxy": f"socks5h://{proxy_host}:{proxy_port}",
                    "HTTP_PROXY": proxy_url,
                    "HTTPS_PROXY": proxy_url,
                    "ALL_PROXY": f"socks5h://{proxy_host}:{proxy_port}",
                    "no_proxy": no_proxy,
                    "NO_PROXY": no_proxy,
                    "HF_ENDPOINT": settings.CONTAINER_HF_ENDPOINT,
                }
            )
            self.logger.info(f"Container proxy enabled: {proxy_url}")

        # SSL config: disable verification when a proxy performs MITM causing SSLError
        if not settings.CONTAINER_SSL_VERIFY:
            self.proxy_env["PYTHONHTTPSVERIFY"] = "0"
            self.proxy_env["CURL_CA_BUNDLE"] = ""
            self.proxy_env["REQUESTS_CA_BUNDLE"] = ""
            self.proxy_env["NODE_TLS_REJECT_UNAUTHORIZED"] = "0"
            self.logger.info("Container SSL verification disabled")

        # Lazy init: do not create the container in the constructor
        self.container = None
        self.client = None
        self.code_timeout = code_timeout or settings.CONTAINER_CODE_TIMEOUT

        self.env_vars = self.proxy_env.copy()

        self.executed_commands: list[dict] = []  # Executed commands and their results
        self.result_list: list[RunnerRecord] = []

    def _create_sandbox(self) -> tuple[Any, Any]:
        """
        Create a Docker client and perform permission checks.
        """
        container = None
        client = None
        # --- Permission check and privilege escalation logic ---
        try:
            client = docker.from_env()
            client.ping()
        except docker.errors.DockerException as e:
            error_str = str(e).lower()
            if (
                "permission denied" in error_str
                or "connect to the docker daemon" in error_str
            ):
                if os.getuid() != 0:
                    self.logger.warning(
                        f"Insufficient Docker permissions detected: {e}"
                    )
                    self.logger.info("Attempting to elevate privileges using sudo...")
                    try:
                        # Use pathlib to get the absolute path of the current execution script
                        args = ["sudo", sys.executable] + sys.argv
                        os.execvp("sudo", args)
                    except Exception as exec_e:
                        self.logger.error(f"Privilege escalation failed: {exec_e}")
                        sys.exit(1)
                else:
                    self.logger.error(
                        "Already running as root but cannot connect to Docker. Please check Docker service."
                    )
                    sys.exit(1)
            else:
                self.logger.error(f"Docker connection error: {e}")
                sys.exit(1)
        # Create container
        self.logger.info(f"Initializing sandbox: {self.image}")
        try:
            run_kwargs = {
                "image": self.image,
                "entrypoint": "/bin/sh",
                "command": "-c 'tail -f /dev/null'",
                "detach": True,
                "remove": True,
                "network_mode": "bridge",
            }
            if settings.CONTAINER_PROXY_ENABLED:
                run_kwargs["extra_hosts"] = {"host.docker.internal": "host-gateway"}
                run_kwargs["environment"] = self.proxy_env

            container = client.containers.run(**run_kwargs)

            retry = 0
            while container.status != "running":
                container.reload()
                if container.status == "exited":
                    raise RuntimeError("Container exits unexpectedly after starting")
                time.sleep(0.2)
                retry += 1
                if retry > 25:  # About 5 seconds timeout
                    raise TimeoutError("Docker container startup timeout")

            # Inject executor.py at runtime so any base image works
            self._inject_executor(container)
        except Exception as e:
            self.logger.error(f"Error during startup phase: {e}")
            self._cleanup()
            raise e
        return container, client

    def _inject_executor(self, container) -> None:
        """Inject local runtime_build/executor.py into container /home/workspace/ so any base image can be used."""
        executor_src = settings.BASE_PATH / "runtime_build" / "executor.py"
        if not executor_src.exists():
            self.logger.warning(
                f"executor.py not found at {executor_src}, skipping injection"
            )
            return

        # Ensure the target directory exists
        container.exec_run("mkdir -p /home/workspace")

        # Build a tar archive and upload it to the container via put_archive
        file_data = executor_src.read_bytes()
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w") as tar:
            info = tarfile.TarInfo(name="executor.py")
            info.size = len(file_data)
            info.mode = 0o755
            tar.addfile(info, io.BytesIO(file_data))
        buf.seek(0)
        container.put_archive("/home/workspace", buf)
        self.logger.info("Injected executor.py into container /home/workspace/")

    def add_env_vars(self, env_vars: dict[str, str]):
        """
        Add environment variable configuration.
        """
        self.env_vars.update(env_vars)

    # region context manager magic methods
    def _cleanup(self):
        """
        Ensure the container is destroyed under all circumstances.
        """
        if self.container:
            try:
                self.logger.info(
                    f"Destroy the sandbox container ({self.container.short_id})..."
                )
                self.container.remove(force=True)
            except docker.errors.NotFound:
                pass
            except Exception:
                pass
            finally:
                self.container = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Automatically clean up when exiting the context manager.
        """
        self._cleanup()

    def __del__(self):
        """
        Last-resort cleanup when the object is garbage collected.
        Skip cleanup if modules have already been set to None during interpreter shutdown.
        """
        try:
            if self.container and docker is not None:
                self._cleanup()
        except Exception:
            pass

    def _make_runner_record(
        self,
        script_content: str = "",
        success: bool = False,
        output: str | None = None,
        error_msg: str | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        script_execution_time: float | None = None,
        executed_commands: list | None = None,
        commands_execution_time: float | None = None,
        append: bool = True,
    ) -> RunnerRecord:
        """Create a RunnerRecord consistently and optionally append to `result_list`."""
        rec = RunnerRecord(
            agent_name=self.node_name,
            script_content=script_content,
            code_run_success=success,
            executed_commands=executed_commands or list(self.executed_commands),
            output=output,
            error_msg=error_msg,
            container_id=self.container.short_id if self.container else None,
        )

        # timestamps
        try:
            rec.start_time = start_time or datetime.now().isoformat()
        except Exception:
            pass
        try:
            rec.end_time = end_time or ""
        except Exception:
            pass
        try:
            rec.script_execution_time = script_execution_time or 0.0
        except Exception:
            pass
        # command execution timing
        try:
            rec.commands_execution_time = commands_execution_time or 0.0
        except Exception:
            pass

        # Set status based on code_run_success and error_msg
        rec.status = "success" if success and error_msg is None else "failed"

        if append:
            self.result_list.append(rec)

        return rec

    # endregion

    def _filter_output(self, raw_output: str) -> dict:
        marker = r"\[-\[RUN RESULT\]-\]"
        # 1. Extract the core content block
        pattern = f"{marker}(.*?){marker}"
        match = re.search(pattern, raw_output, re.DOTALL)

        if not match:
            return {
                "code_run_success": False,
                "output": "Error: Output markers not found",
            }

        match_str = match.group(1).strip()

        # 2. Separate stdout and stderr
        parts = re.split(r"--- STDERR ---", match_str)
        stdout = parts[0].replace("--- STDOUT ---", "").strip()
        stderr = parts[1].strip() if len(parts) > 1 else ""

        # 3. Refined decision logic:
        #    Core principle: if stdout already contains a valid status line [VALID]/[INVALID]/[WARNING],
        #    the script business logic completed normally — treat as success even if stderr contains warnings/logs.
        #    Only fall back to stderr error keywords when stdout has no valid status line.
        is_framework_success = "EXECUTION RESULT: SUCCESS" in raw_output

        # Check whether stdout contains a valid structured status output
        has_valid_status = bool(
            re.search(r"^\[(VALID|INVALID|WARNING)\]:", stdout, re.MULTILINE)
        )

        if has_valid_status:
            # stdout contains a valid status line → business logic completed normally → success
            is_success = True
        elif is_framework_success:
            # Framework reports success but stdout has no valid status line → check stderr for fatal errors
            # Only check for truly fatal Python error keywords to avoid false negatives
            fatal_patterns = ["SyntaxError", "Traceback (most recent call last)"]
            is_success = not any(kw in stderr for kw in fatal_patterns)
        else:
            is_success = False

        return {
            "code_run_success": is_success,
            "output": stdout if is_success else (stderr or stdout),
        }

    def execute_command(self, command: str) -> dict:
        """
        Execute a single command inside the container and return the result.

        Args:
            command: Command string to execute

        Returns:
            dict: Execution result containing command, success, output, error, duration
        """
        if not command or not command.strip():
            return {
                "command": command,
                "success": False,
                "output": "",
                "error": "Empty command",
                "duration": 0.0,
            }

        self.logger.info(f"Executing command: {command}")
        start_time = time.monotonic()

        try:
            # Use sh -c to ensure environment variables and PATH are correctly set
            exec_res = self.container.exec_run(cmd=f"sh -c '{command}'")
            duration = round(time.monotonic() - start_time, 4)

            output = exec_res.output.decode("utf-8", errors="ignore")
            success = exec_res.exit_code == 0

            result = {
                "command": command,
                "success": success,
                "output": output,
                "error": None if success else f"Exit code: {exec_res.exit_code}",
                "duration": duration,
            }

            if success:
                self.logger.info(f"Command succeeded: {command[:50]}...")
            else:
                self.logger.error(
                    f"Command failed: {command[:50]}..., error: {output[:200].replace(chr(10), ' ').strip()}"
                )

            return result

        except Exception as e:
            duration = round(time.monotonic() - start_time, 4)
            self.logger.error(f"Exception during command execution: {str(e)}")
            return {
                "command": command,
                "success": False,
                "output": "",
                "error": f"Exception: {str(e)}",
                "duration": duration,
            }

    def execute_commands(self, commands: list[str]) -> tuple[bool, list[dict], float]:
        """
        Execute a list of commands sequentially inside the container, recording results.
        Automatically skips commands that already succeeded in this test round (deduplication).

        Args:
            commands: List of commands to execute

        Returns:
            tuple: (all commands succeeded, list of command results, total execution time)
        """
        if not commands:
            return True, [], 0.0

        # Collect already-succeeded commands (for deduplication)
        already_succeeded = {
            rec["command"]
            for rec in self.executed_commands
            if rec.get("success", False)
        }

        results = []
        total_time = 0.0
        all_success = True

        for cmd in commands:
            # Skip commands that already succeeded
            if cmd in already_succeeded:
                self.logger.info(f"Skipping already succeeded command: {cmd}")
                continue

            result = self.execute_command(cmd)
            results.append(result)
            total_time += result.get("duration", 0.0)

            # Record to the instance's executed_commands list
            self.executed_commands.append(result)

            if not result.get("success", False):
                all_success = False
                self.logger.error(f"Command failed, stopping execution: {cmd}")
                break  # Stop executing subsequent commands on failure
            else:
                # Add to succeeded set after success (avoid re-running later)
                already_succeeded.add(cmd)

        return all_success, results, round(total_time, 4)

    def execute(self, code_str: str) -> RunnerRecord:
        # Set environment variables, execute code, return result
        self.logger.info("Executing script in sandbox...")
        if not code_str or not code_str.strip():
            raise ValueError("Code content cannot be empty")
        start_monotonic = time.monotonic()
        cur_result = RunnerRecord(
            agent_name=self.node_name,
            script_content=code_str,
            code_run_success=False,
            executed_commands=list(self.executed_commands),
            container_id=self.container.short_id if self.container else None,
        )
        # record ISO timestamp
        try:
            cur_result.start_time = datetime.now().isoformat()
        except Exception:
            pass
        try:
            # str -> bytes -> base64 bytes -> str
            code_base64_str = base64.b64encode(code_str.encode("utf-8")).decode("utf-8")
            interpreter = r"python3 /home/workspace/executor.py"
            # 4. Generate a unique temp file name
            tmp_file = f"/tmp/task_{uuid.uuid4().hex}.py"

            env_dict = self.env_vars.copy()  # caller's encoding
            env_dict.setdefault("PYTHONUNBUFFERED", "1")
            cur_result.env_vars = env_dict.copy()

            env_cmds = [
                f"export {k}={shlex.quote(str(v))}" for k, v in env_dict.items()
            ]
            env_prefix = " && ".join(env_cmds) + " && " if env_cmds else ""

            full_cmd = (
                f"sh -c '{env_prefix} "
                f"echo {code_base64_str} | base64 -d > {tmp_file} && "
                f"timeout {self.code_timeout} {interpreter} {tmp_file}; "
                f"EXIT_CODE=$?; exit $EXIT_CODE'"
                # f"EXIT_CODE=$?; rm -f {tmp_file}; exit $EXIT_CODE'"
            )

            self.logger.info(
                f"Executing Python code in sandbox: {code_str[:50].replace(chr(10), ' ').strip()}..."
            )
            exec_res = self.container.exec_run(cmd=full_cmd)
            wrap_raw_output = exec_res.output.decode("utf-8", errors="ignore").strip()
            raw_output = self._filter_output(wrap_raw_output)

            exit_code = exec_res.exit_code
            success = exit_code == 0

            # Record results
            cur_result.output = raw_output["output"]
            cur_result.code_run_success = raw_output["code_run_success"]
            cur_result.script_execution_time = round(
                time.monotonic() - start_monotonic, 4
            )

            # 7. Error message handling
            error_msg = None
            if exit_code == 124:
                # Timeout: immediately mark INVALID; do not enter Fixer retry
                cur_result.output = f"[INVALID]: Task timed out after {self.code_timeout}s (execution exceeded time limit)"
                cur_result.code_run_success = True
                error_msg = None
                success = True
            elif not success:
                # For Python, errors usually appear in raw_output (stderr); record exit code
                error_msg = f"Runtime Error (Exit Code: {exit_code})"
            elif not cur_result.code_run_success:
                # exit_code==0 but _filter_output detected script failure (e.g. Traceback in stderr)
                error_msg = "Code execution failed (errors detected in output)"
            cur_result.error_msg = error_msg

        except Exception as e:
            self.logger.error(f"Task execution exception: {str(e)}")
            cur_result.code_run_success = False
            cur_result.script_execution_time = round(
                time.monotonic() - start_monotonic, 4
            )
            cur_result.error_msg = f"Internal Executor Error: {str(e)}"
        # finalize end_time
        try:
            cur_result.end_time = datetime.now().isoformat()
        except Exception:
            pass
        # cur_result.status
        cur_result.status = "success" if cur_result.error_msg is None else "failed"

        self.logger.info(
            f"Task execution completed: success={cur_result.code_run_success}, elapsed_time={cur_result.script_execution_time}s"
        )
        self.result_list.append(cur_result)
        return cur_result

    def process(self, state: dict) -> dict:
        """
        Process the graph state: execute env commands, set env vars, execute code.
        Returns a dict containing execution outcome and a serialized runner record.

        Note: A fresh sandbox container is created at the start of each new test case
        (retry_count == 0) to ensure isolation between test cases. The fixer loop within
        a single test case reuses the same container.
        """
        self.logger.info("Runner process start...")

        # If this is a new test case (retry_count == 0), destroy the old container and create a new one.
        # Ensures isolation between test cases while reusing the container inside the fixer loop.
        retry_count = state.get("retry_count", 0)
        if retry_count == 0:
            # New test case: clear command history and create a fresh container
            self.executed_commands = []
            self._cleanup()
            self.container, self.client = self._create_sandbox()
            self.logger.info(
                f"New test case: created fresh sandbox container: {self.container.short_id}"
            )
        else:
            self.logger.info(
                f"Fixer retry {retry_count}: reusing existing container: {self.container.short_id if self.container else 'None'}"
            )
            # Ensure container exists (guard against unexpected missing state)
            if not self.container:
                self.container, self.client = self._create_sandbox()
                self.logger.info(
                    f"Container was missing, created new one: {self.container.short_id}"
                )

        start_ts = time.monotonic()
        start_time = datetime.now().isoformat()

        # gen_code = state.get("gen_code", "")
        # env_config = state.get("env_config") or {}

        code_env_list = state.get("code_env_list") or []
        if not code_env_list:
            self.logger.error(
                "code_env_list is empty — Generator likely failed. Skipping execution."
            )
            fail_rec = self._make_runner_record(
                script_content="",
                success=False,
                output=None,
                error_msg="No code generated (code_env_list is empty)",
                start_time=start_time,
                script_execution_time=0.0,
            )
            return {
                "final_verification_result": fail_rec.output,
                "runner_outputs": [fail_rec.output],
                "runner_records": [fail_rec.model_dump()],
            }

        code_env = code_env_list[-1]
        to_run_code = code_env["code"]

        # Support optional env_vars passed in from state
        state_envs = state.get("env_vars") or {}
        if isinstance(state_envs, dict) and state_envs:
            self.add_env_vars(state_envs)

        # Parse commands
        commands = []
        try:
            if isinstance(code_env, dict):
                commands = code_env.get("commands", []) or []
        except Exception:
            self.logger.warning(
                "Invalid env_config format; skipping command execution."
            )

        # Execute environment setup commands
        commands_execution_time = 0.0
        if commands:
            ok, cmd_results, commands_execution_time = self.execute_commands(commands)
            if not ok:
                # Get details of the failed command
                failed_cmd = next(
                    (r for r in cmd_results if not r.get("success")), None
                )
                failed_cmd_name = (
                    failed_cmd.get("command", "unknown") if failed_cmd else "unknown"
                )
                failed_cmd_output = failed_cmd.get("output", "") if failed_cmd else ""
                failed_cmd_error = failed_cmd.get("error", "") if failed_cmd else ""
                err_msg = f"Command execution failed: {failed_cmd_name}"
                # Build full error message for fixer reference
                err_output = f"[COMMAND FAILED] {failed_cmd_name}\n"
                if failed_cmd_error:
                    err_output += f"Error: {failed_cmd_error}\n"
                if failed_cmd_output:
                    err_output += f"Output:\n{failed_cmd_output}"
                err_output = err_output.strip()

                self.logger.error(
                    f"Command failed: {failed_cmd_name}, error: {(failed_cmd_output[:200] if failed_cmd_output else failed_cmd_error).replace(chr(10), ' ').strip()}"
                )

                fail_rec = self._make_runner_record(
                    script_content=to_run_code or "",
                    success=False,
                    output=err_output,
                    error_msg=err_msg,
                    start_time=start_time,
                    script_execution_time=round(time.monotonic() - start_ts, 4),
                    commands_execution_time=commands_execution_time,
                )
                return {
                    "final_verification_result": err_output,
                    "runner_outputs": [fail_rec.output],
                    "runner_records": [fail_rec.model_dump()],
                }

        # Ensure we have code to run
        if not to_run_code or not str(to_run_code).strip():
            err_msg = "No code to execute"
            self.logger.error(err_msg)
            fail_rec = self._make_runner_record(
                script_content=to_run_code or "",
                success=False,
                output=None,
                error_msg=err_msg,
                start_time=start_time,
                script_execution_time=round(time.monotonic() - start_ts, 4),
            )
            return {
                "final_verification_result": fail_rec.output,
                "runner_outputs": [fail_rec.output],
                "runner_records": [fail_rec.model_dump()],
            }

        # Execute code (measure script execution time inside execute())
        run_rec = self.execute(str(to_run_code))

        # attach command timing breakdown to the run record
        try:
            run_rec.commands_execution_time = commands_execution_time
        except Exception:
            pass

        # finish timing for process: set total duration on AgentResult
        end_time = datetime.now().isoformat()
        run_rec.end_time = end_time
        try:
            run_rec.duration = round(time.monotonic() - start_ts, 4)
        except Exception:
            pass

        result_wrap = {
            "final_verification_result": run_rec.output,
            "runner_outputs": [run_rec.output],
            "runner_records": [run_rec.model_dump()],
        }
        return result_wrap


# --- Usage example ---
if __name__ == "__main__":
    agent = NodeRunner()
    try:
        # agent.add_env_vars(my_envs)
        state = {
            "code_env_list": [
                {
                    "code": '# pip install psycopg2-binary\nimport socket\nimport psycopg2\nfrom psycopg2 import OperationalError\n\n# region key_info\nusername = "testuser"\npassword = "TestPass123!"\nhost = "219.223.206.186"\nport = 5433\n# endregion\n\n\ndef tcp_reachability_check() -> None:\n    with socket.create_connection((host, port), timeout=6):\n        return\n\n\ndef postgres_auth_check() -> str:\n    conn = psycopg2.connect(\n        host=host,\n        port=port,\n        user=username,\n        password=password,\n        dbname="postgres",\n        connect_timeout=6,\n        sslmode="prefer",\n    )\n    try:\n        with conn.cursor() as cur:\n            cur.execute("SELECT current_user;")\n            current_user = cur.fetchone()[0]\n            cur.execute("SELECT version();")\n            version = cur.fetchone()[0]\n        return f"current_user={current_user}; version={version}"\n    finally:\n        conn.close()\n\n\ndef main() -> None:\n    try:\n        tcp_reachability_check()\n    except (socket.timeout, OSError) as exc:\n        print(f"[INVALID]: cannot establish TCP connection to {host}:{port} ({exc})")\n        return\n\n    try:\n        proof = postgres_auth_check()\n        print(f"[VALID]: connected to {host}:{port}; {proof}")\n        return\n    except OperationalError as exc:\n        msg = str(exc).strip().replace("\\n", " ")\n        if "password authentication failed" in msg.lower():\n            print(\n                f"[WARNING]: service reachable at {host}:{port}; authentication rejected (password authentication failed)"\n            )\n            return\n        if "no pg_hba.conf entry" in msg.lower():\n            print(\n                f"[WARNING]: service reachable at {host}:{port}; connection rejected by pg_hba.conf rules ({msg})"\n            )\n            return\n        if "does not exist" in msg.lower() and "database" in msg.lower():\n            print(\n                f"[WARNING]: service reachable at {host}:{port}; database \'postgres\' not accessible/does not exist ({msg})"\n            )\n            return\n        print(f"[WARNING]: service reachable at {host}:{port}; authentication/handshake failed ({msg})")\n        return\n\n\nif __name__ == "__main__":\n    main()\n',
                    "commands": ["pip install --no-cache-dir psycopg2-binary"],
                    "base_image": settings.BASE_IMAGE,
                }
            ],
        }
        result = agent.process(state)

        # print(result)

        print("Agent execution complete")

        save_path = Path(
            settings.BASE_PATH / "agent_output_simple" / f"{Path(__file__).stem}.json"
        )
        save_path.parent.mkdir(exist_ok=True, parents=True)
        save_path.write_text(json.dumps(result, indent=4), encoding="utf-8")
        print(f"Output JSON saved to: {save_path}")

    except Exception as e:
        print(f"Agent execution error: {str(e)}")

    finally:
        del agent
