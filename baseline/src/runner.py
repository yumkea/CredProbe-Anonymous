"""Script execution module: runs validation scripts inside Docker containers and collects results."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any


def run_script(
    script_path: Path,
    timeout: int,
    docker_image: str = "ubuntu22-python3:latest",
    http_proxy: str = "",
    https_proxy: str = "",
    no_proxy: str = "",
) -> dict[str, Any]:
    """Run the specified Python script inside a Docker container and return the execution result."""
    script_abs = script_path.resolve()
    script_dir = str(script_abs.parent)
    script_name = script_abs.name

    cmd = [
        "docker",
        "run",
        "--rm",
        "--network",
        "host",
        "--tmpfs",
        "/tmp:size=16m",
        "--memory",
        "256m",
        "--cpus",
        "0.5",
    ]

    # Inject proxy environment variables
    if http_proxy:
        cmd += ["-e", f"http_proxy={http_proxy}", "-e", f"HTTP_PROXY={http_proxy}"]
    if https_proxy:
        cmd += ["-e", f"https_proxy={https_proxy}", "-e", f"HTTPS_PROXY={https_proxy}"]
    if no_proxy:
        cmd += ["-e", f"no_proxy={no_proxy}", "-e", f"NO_PROXY={no_proxy}"]

    cmd += [
        "-v",
        f"{script_dir}:/work:ro",
        "-w",
        "/work",
        docker_image,
        "python3",
        script_name,
    ]

    try:
        completed = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout + 10,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {
            "exit_code": -1,
            "stdout": None,
            "stderr": f"Docker script timed out after {timeout}s",
        }

    stdout = completed.stdout.strip()
    parsed: Any = stdout
    if stdout:
        try:
            parsed = json.loads(stdout)
        except json.JSONDecodeError:
            parsed = stdout

    return {
        "exit_code": completed.returncode,
        "stdout": parsed,
        "stderr": completed.stderr.strip(),
    }
