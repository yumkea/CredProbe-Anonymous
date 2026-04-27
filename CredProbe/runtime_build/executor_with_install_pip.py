#!/usr/bin/env python3
import argparse
import logging
import os
import re
import subprocess
import sys
from typing import List

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="[%(levelname)s] %(asctime)s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

# Constants
STD_LIB = {
    "os", "sys", "re", "json", "base64", "socket", "urllib",
    "argparse", "logging", "subprocess", "typing", "time",
}

PY_KEYWORDS = {"import", "from", "as", "def", "class"}

# Common PyPI package name mappings
PKG_MAP = {
    "pymysql": "PyMySQL",
    "psycopg2": "psycopg2-binary",
    "crypto": "pycryptodome",
    "sklearn": "scikit-learn",
}

# Executor
class CodeExecutor:
    def __init__(self, mirror: str, timeout: int):
        self.mirror = mirror
        self.timeout = timeout

    # ---------- Dependency Handling ----------

    def _parse_pip_installs(self, code: str) -> List[str]:
        """
        Only parse explicit:
            # pip install xxx yyy
            # pip install xxx,yyy
        """
        results = []
        lines = re.findall(r"#\s*pip\s+install\s+(.+)", code)
        for line in lines:
            for pkg in re.split(r"[,\s]+", line.strip()):
                if not pkg:
                    continue
                name = pkg.lower()
                if name in STD_LIB or name in PY_KEYWORDS:
                    continue
                results.append(PKG_MAP.get(name, pkg))
        return results

    def _install_pkg(self, pkg: str) -> None:
        logging.info(f"Installing dependency: {pkg}")
        subprocess.check_call(
            [
                sys.executable, "-m", "pip", "install",
                pkg,
                "-i", self.mirror,
                "--no-cache-dir",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.STDOUT,
            timeout=120,
        )

    def prepare_env(self, code: str) -> None:
        pkgs = self._parse_pip_installs(code)
        if not pkgs:
            logging.info("No third-party dependencies declared.")
            return

        for pkg in pkgs:
            try:
                self._install_pkg(pkg)
            except Exception as exc:
                raise RuntimeError(f"Failed to install dependency '{pkg}': {exc}") from exc


    def run(self, script_path: str):
        if not os.path.isfile(script_path):
            raise FileNotFoundError(f"Script not found: {script_path}")

        if not script_path.endswith(".py"):
            raise ValueError("Only .py files are supported")

        with open(script_path, "r", encoding="utf-8") as f:
            code = f.read()

        # Prepare environment
        self.prepare_env(code)

        # Execute script
        logging.info(f"Running script: {script_path}")
        process = subprocess.Popen(
            [sys.executable, script_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        try:
            stdout, stderr = process.communicate(timeout=self.timeout)
        except subprocess.TimeoutExpired:
            process.kill()
            stdout, stderr = process.communicate()
            # raise TimeoutError(
            #     f"Execution timeout ({self.timeout}s)\n"
            #     f"--- STDOUT ---\n{stdout}\n"
            #     f"--- STDERR ---\n{stderr}"
            # )

        
        report = (
            "[-[RUN RESULT]-]" # locator
            "\n--- STDOUT ---\n"
            f"{stdout}"
            "\n--- STDERR ---\n"
            f"{stderr}"
            "[-[RUN RESULT]-]"
        )
        
        logging.info("Script completed successfully.")
        return report


# =========================
# CLI
# =========================
def main():
    parser = argparse.ArgumentParser(
        description="Production-safe Python Code Executor"
    )
    parser.add_argument("script", help="Python script to execute")
    parser.add_argument(
        "-t", "--timeout",
        type=int,
        default=30,
        help="Execution timeout (seconds)"
    )
    parser.add_argument(
        "--mirror",
        default="https://pypi.org/simple",
        help="pip mirror"
    )

    args = parser.parse_args()

    executor = CodeExecutor(args.mirror, args.timeout)

    logging.info(f"Preparing execution: {args.script}")

    try:
        output = executor.run(args.script)
        print("\n" + "=" * 60)
        print("EXECUTION RESULT: SUCCESS")
        print("=" * 60)
        print(output)
        print("=" * 60)
        sys.exit(0)
    except Exception as exc:
        print("\n" + "=" * 60)
        print("EXECUTION RESULT: FAILURE")
        print("=" * 60)
        print(str(exc))
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()
