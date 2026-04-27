"""Configuration loader: reads config.toml and .env"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import tomllib


@dataclass
class LLMConfig:
    model: str = "gpt-4.1-mini"
    mock: bool = False
    api_key: str = ""
    base_url: str = "https://api.openai.com/v1"
    proxy: str = ""  # "": no proxy, "system": use env, or explicit URL


@dataclass
class ProxyConfig:
    http_proxy: str = ""
    https_proxy: str = ""
    no_proxy: str = "localhost,127.0.0.1"


@dataclass
class PipelineConfig:
    input_dir: Path = Path(".")
    output_dir: Path = Path("_output")
    max_chars: int = 12000
    script_timeout: int = 20
    docker_image: str = "ubuntu22-python3:latest"
    max_workers: int = 3
    extensions: list[str] = field(default_factory=lambda: [".txt"])
    llm: LLMConfig = field(default_factory=LLMConfig)
    proxy: ProxyConfig = field(default_factory=ProxyConfig)


def _load_dotenv(env_path: Path) -> None:
    """Minimal .env loader with no external dependencies."""
    if not env_path.is_file():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip("'\"")
        if key:
            os.environ[key] = value


def load_config(config_path: str = "config.toml") -> PipelineConfig:
    """Load configuration from config.toml and .env."""
    repo_root = Path(config_path).resolve().parent

    # Load .env
    _load_dotenv(repo_root / ".env")

    # Load toml
    with open(config_path, "rb") as f:
        raw = tomllib.load(f)

    pipe = raw.get("pipeline", {})
    llm_raw = raw.get("llm", {})

    llm = LLMConfig(
        model=llm_raw.get("model", "gpt-4.1-mini"),
        mock=llm_raw.get("mock", False),
        api_key=os.environ.get("OPENAI_API_KEY", ""),
        base_url=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        proxy=llm_raw.get("proxy", ""),
    )

    extensions = pipe.get("extensions", [".txt"])
    proxy_raw = raw.get("proxy", {})
    proxy = ProxyConfig(
        http_proxy=proxy_raw.get("http_proxy", ""),
        https_proxy=proxy_raw.get("https_proxy", ""),
        no_proxy=proxy_raw.get("no_proxy", "localhost,127.0.0.1"),
    )
    cfg = PipelineConfig(
        input_dir=repo_root / pipe.get("input_dir", "."),
        output_dir=repo_root / pipe.get("output_dir", "_output"),
        max_chars=pipe.get("max_chars", 12000),
        script_timeout=pipe.get("script_timeout", 20),
        docker_image=pipe.get("docker_image", "ubuntu22-python3:latest"),
        max_workers=pipe.get("max_workers", 3),
        extensions=[e if e.startswith(".") else f".{e}" for e in extensions],
        llm=llm,
        proxy=proxy,
    )
    return cfg
