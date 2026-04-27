#!/usr/bin/env python3
"""Batch processing script: calls configurable endpoints by file type,
processes all files in a directory and writes results as .txt files."""

from __future__ import annotations

import importlib
import os
from pathlib import Path
from urllib.parse import urlparse

import requests

try:
    tomllib = importlib.import_module("tomllib")  # py3.11+
except ModuleNotFoundError:  # pragma: no cover
    tomllib = importlib.import_module("tomli")


def load_config(config_path: Path) -> dict:
    with open(config_path, "rb") as f:
        return tomllib.load(f)


def should_bypass_env_proxy(api_url: str) -> bool:
    host = (urlparse(api_url).hostname or "").lower()
    return host in {"localhost", "127.0.0.1", "::1"}


def detect_file_type(file_path: Path) -> str:
    suffix = file_path.suffix.lower()

    image_ext = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".gif", ".tif", ".tiff"}
    audio_ext = {".mp3", ".wav", ".m4a", ".flac", ".aac", ".ogg", ".wma"}
    video_ext = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".flv", ".mpeg", ".mpg"}
    text_ext = {
        ".txt",
        ".md",
        ".csv",
        ".json",
        ".yaml",
        ".yml",
        ".xml",
        ".log",
        ".ini",
        ".cfg",
        ".conf",
        ".py",
        ".js",
        ".ts",
        ".java",
        ".c",
        ".cpp",
        ".h",
        ".hpp",
        ".go",
        ".rs",
        ".sh",
        ".sql",
        ".toml",
        ".html",
        ".htm",
    }

    if suffix in image_ext:
        return "image"
    if suffix in audio_ext:
        return "audio"
    if suffix in video_ext:
        return "video"
    if suffix == ".pdf":
        return "pdf"
    if suffix in {".ppt", ".pptx"}:
        return "ppt"
    if suffix in {".doc", ".docx"}:
        return "word"
    if suffix in text_ext:
        return "text"
    return "other"


def build_form_data(
    endpoint: str,
    language: str | None,
    frame_step: int,
    max_tokens: int,
) -> dict:
    data: dict[str, str] = {}

    if endpoint in {"/v1/extract/file", "/v1/video/ocr"}:
        data["frame_step"] = str(frame_step)
        data["max_tokens"] = str(max_tokens)

    if endpoint in {"/v1/ocr/refine", "/v1/ocr/paddle-refine"}:
        data["max_tokens"] = str(max_tokens)

    if endpoint in {"/v1/extract/file", "/v1/audio/transcriptions"} and language:
        data["language"] = language

    if endpoint == "/v1/audio/transcriptions":
        data["response_format"] = "json"

    if endpoint == "/v1/audio/canary":
        data["response_format"] = "json"

    return data


def extract_text_from_response(endpoint: str, payload: dict) -> str:
    if endpoint in {"/v1/ocr/refine", "/v1/ocr/paddle-refine"}:
        return payload.get("refined_text", "")
    if endpoint in {"/v1/ocr", "/v1/ocr/deepseek"}:
        return payload.get("full_text", "")
    if endpoint == "/v1/audio/transcriptions":
        return payload.get("text", "")
    if endpoint == "/v1/audio/canary":
        return payload.get("text", "")
    return payload.get("extracted_text", "")


def call_api(
    file_path: Path,
    api_url: str,
    api_key: str,
    endpoint: str,
    language: str | None,
    frame_step: int,
    max_tokens: int,
) -> str:
    headers = {"Authorization": f"Bearer {api_key}"}
    session = requests.Session()
    if should_bypass_env_proxy(api_url):
        session.trust_env = False

    data = build_form_data(
        endpoint=endpoint,
        language=language,
        frame_step=frame_step,
        max_tokens=max_tokens,
    )

    with open(file_path, "rb") as f:
        files = {"file": (file_path.name, f)}
        resp = session.post(
            f"{api_url}{endpoint}",
            files=files,
            data=data,
            headers=headers,
            timeout=None,
        )
    if not resp.ok:
        detail = resp.text.strip()
        if len(detail) > 300:
            detail = detail[:300] + "..."
        raise RuntimeError(f"HTTP {resp.status_code} - {detail}")
    payload = resp.json()
    return extract_text_from_response(endpoint, payload)


def get_endpoint_for_type(file_type: str, endpoints: dict) -> str:
    endpoint = endpoints.get(file_type, "/v1/extract/file")
    allowed = {
        "image": {
            "/v1/extract/file",
            "/v1/ocr",
            "/v1/ocr/deepseek",
            "/v1/ocr/refine",
            "/v1/ocr/paddle-refine",
        },
        "audio": {"/v1/extract/file", "/v1/audio/transcriptions", "/v1/audio/canary"},
        "video": {"/v1/extract/file", "/v1/video/ocr"},
        "pdf": {"/v1/extract/file"},
        "ppt": {"/v1/extract/file"},
        "word": {"/v1/extract/file"},
        "text": {"/v1/extract/file"},
        "other": {"/v1/extract/file"},
    }

    if endpoint not in allowed[file_type]:
        supported = ", ".join(sorted(allowed[file_type]))
        raise ValueError(
            f"Unsupported endpoint for {file_type}: {endpoint}. Supported: {supported}"
        )
    return endpoint


def process_all_files(config: dict):
    src = Path(config["paths"]["src"]).expanduser().resolve()
    dst = Path(config["paths"]["dst"]).expanduser().resolve()
    api_url = config["api"]["url"].rstrip("/")
    api_key = config["api"]["key"]

    processing = config.get("processing", {})
    language = processing.get("language")
    frame_step = int(processing.get("video_frame_step", 20))
    max_tokens = int(processing.get("image_max_tokens", 4096))
    endpoints = config.get("endpoints", {})

    if not src.exists():
        raise FileNotFoundError(f"Source directory not found: {src}")

    dst.mkdir(parents=True, exist_ok=True)

    for root, _dirs, files in os.walk(src):
        rel_dir = Path(root).relative_to(src)
        out_dir = dst / rel_dir
        out_dir.mkdir(parents=True, exist_ok=True)

        for fname in files:
            in_path = Path(root) / fname
            file_type = detect_file_type(in_path)
            endpoint = get_endpoint_for_type(file_type, endpoints)
            txt_name = f"{in_path.name}.txt"
            out_txt_path = out_dir / txt_name

            print(
                f"[processing] {in_path} [{file_type}] -> {endpoint} -> {out_txt_path}"
            )
            try:
                extracted_text = call_api(
                    file_path=in_path,
                    api_url=api_url,
                    api_key=api_key,
                    endpoint=endpoint,
                    language=language,
                    frame_step=frame_step,
                    max_tokens=max_tokens,
                )
                with open(out_txt_path, "w", encoding="utf-8") as f:
                    f.write(extracted_text)
            except Exception as exc:
                print(f"[error] {in_path}: {exc}")


def main():
    config_path = Path(__file__).parent / "batch_config.toml"
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    config = load_config(config_path)
    process_all_files(config)


if __name__ == "__main__":
    main()
