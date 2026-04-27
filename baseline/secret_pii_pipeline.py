#!/usr/bin/env python3
"""Secret & PII Detection Pipeline main entry point.

Usage:
    python secret_pii_pipeline.py                  # uses config.toml
"""

from __future__ import annotations

import json
import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any

from src.config import PipelineConfig, load_config
from src.llm_client import OpenAIClient
from src.runner import run_script
from src.utils import extract_python_code, find_files, read_text_file

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("pipeline")


def load_prompt_template() -> str:
    """Load the prompt template."""
    prompt_path = (
        Path(__file__).resolve().parent / "prompts" / "secret_pii_audit_prompt.md"
    )
    return prompt_path.read_text(encoding="utf-8")


def render_prompt(template: str, file_path: Path, content: str) -> str:
    return template.replace("{file_path}", str(file_path)).replace(
        "{file_content}", content
    )


def classify_label(line: str) -> str | None:
    """Extract a [VALID]/[INVALID]/[NOT_FOUND] label from a line of text; returns the label name or None."""
    line = line.strip()
    for label in ("VALID", "INVALID", "NOT_FOUND"):
        if f"[{label}]" in line:
            return label
    return None


def build_client(cfg: PipelineConfig) -> OpenAIClient:
    if not cfg.llm.api_key:
        raise RuntimeError("API key missing. Set OPENAI_API_KEY in .env or config.")
    log.info(
        "Using OpenAI-compatible client: model=%s, base_url=%s",
        cfg.llm.model,
        cfg.llm.base_url,
    )
    return OpenAIClient(
        model=cfg.llm.model,
        api_key=cfg.llm.api_key,
        base_url=cfg.llm.base_url,
        proxy=cfg.llm.proxy,
    )


def ensure_output_dirs(output_dir: Path, relative: Path) -> dict[str, Path]:
    """Create output subdirectories for a single source file."""
    base = output_dir / relative.parent / relative.stem
    scripts_dir = base / "scripts"
    for d in (scripts_dir,):
        d.mkdir(parents=True, exist_ok=True)
    return {"base": base, "scripts": scripts_dir}


def process_file(
    client: Any,
    template: str,
    file_path: Path,
    cfg: PipelineConfig,
) -> dict[str, Any]:
    """Process a single file: read -> LLM call -> save script -> execute -> return record."""
    t_total_start = time.monotonic()
    run_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    relative = file_path.relative_to(cfg.input_dir)
    dirs = ensure_output_dirs(cfg.output_dir, relative)

    # Read file
    text = read_text_file(file_path, cfg.max_chars)
    if text is None:
        return {
            "file": str(relative),
            "status": "skipped",
            "reason": "binary or unreadable",
            "timestamp": run_timestamp,
        }

    # Call LLM (timed)
    prompt = render_prompt(template, file_path, text)
    t_gen_start = time.monotonic()
    llm_result = client.call(prompt)
    t_gen_end = time.monotonic()
    gen_time = round(t_gen_end - t_gen_start, 2)

    raw_response = llm_result["content"]
    token_usage = llm_result["usage"]
    code = extract_python_code(raw_response)

    # Save raw response
    (dirs["base"] / "llm_response.txt").write_text(raw_response, encoding="utf-8")

    # Write script
    script_path = dirs["scripts"] / "validate.py"
    script_path.write_text(code, encoding="utf-8")

    # Execute script (timed)
    t_run_start = time.monotonic()
    run_result = run_script(
        script_path,
        cfg.script_timeout,
        cfg.docker_image,
        http_proxy=cfg.proxy.http_proxy,
        https_proxy=cfg.proxy.https_proxy,
        no_proxy=cfg.proxy.no_proxy,
    )
    t_run_end = time.monotonic()
    run_time = round(t_run_end - t_run_start, 2)

    total_time = round(t_run_end - t_total_start, 2)
    status_counts = _count_statuses(run_result)

    src = str(file_path)
    file_label = (
        "VALID"
        if status_counts.get("VALID", 0) > 0
        else "INVALID"
        if status_counts.get("INVALID", 0) > 0
        else "NOT_FOUND"
        if status_counts.get("NOT_FOUND", 0) > 0
        else "ERROR"
    )

    rich_result = {
        "source_path": src,
        "result": file_label,
        "ground_truth": _extract_ground_truth(src),
        "modality": _extract_modality(src),
        "key_type": _extract_key_type(src),
        "model": cfg.llm.model,
        "docker_image": cfg.docker_image,
        "total_time_s": total_time,
        "generation_time_s": gen_time,
        "execution_time_s": run_time,
        "token_usage": token_usage,
        "timestamp": run_timestamp,
        "exit_code": run_result.get("exit_code", 0),
        "stdout": run_result.get("stdout", ""),
        "stderr": run_result.get("stderr", ""),
        "status_counts": status_counts,
    }

    run_path = dirs["base"] / "result.json"
    run_path.write_text(
        json.dumps(rich_result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {
        "file": str(relative),
        "status": "processed",
        "finding_count": _count_findings(run_result),
        "status_counts": status_counts,
        "timestamp": run_timestamp,
        "total_time_s": total_time,
        "generation_time_s": gen_time,
        "execution_time_s": run_time,
        "token_usage": token_usage,
    }


def _count_findings(run_result: dict[str, Any]) -> int:
    """Count the total number of [VALID] and [INVALID] lines in stdout."""
    stdout = run_result.get("stdout", "")
    if not isinstance(stdout, str):
        stdout = str(stdout) if stdout else ""
    return stdout.count("[VALID]") + stdout.count("[INVALID]")


def _count_statuses(run_result: dict[str, Any]) -> dict[str, int]:
    """Count [VALID]/[INVALID]/[NOT_FOUND] from stdout; non-zero exit with no output counts as ERROR."""
    stdout = run_result.get("stdout", "")
    if not isinstance(stdout, str):
        stdout = str(stdout) if stdout else ""
    counts = {"VALID": 0, "INVALID": 0, "NOT_FOUND": 0, "ERROR": 0}
    counts["VALID"] = stdout.count("[VALID]")
    counts["INVALID"] = stdout.count("[INVALID]")
    counts["NOT_FOUND"] = stdout.count("[NOT_FOUND]")
    # Non-zero exit code with no valid output is treated as ERROR
    exit_code = run_result.get("exit_code", 0)
    if (
        exit_code != 0
        and counts["VALID"] == 0
        and counts["INVALID"] == 0
        and counts["NOT_FOUND"] == 0
    ):
        counts["ERROR"] = 1
    return counts


def _file_label(record: dict[str, Any]) -> str:
    """Determine the final label for a single file.

    Priority: VALID > INVALID > NOT_FOUND > ERROR
    - Any VALID      -> VALID
    - INVALID (no VALID) -> INVALID
    - Only NOT_FOUND -> NOT_FOUND
    - Otherwise (including skipped/error) -> ERROR
    """
    if record.get("status") in ("skipped", "error"):
        return "ERROR"
    sc = record.get("status_counts", {})
    if sc.get("VALID", 0) > 0:
        return "VALID"
    if sc.get("INVALID", 0) > 0:
        return "INVALID"
    if sc.get("NOT_FOUND", 0) > 0:
        return "NOT_FOUND"
    return "ERROR"


MODALITIES = ("audio", "code", "image", "pdf", "ppt", "video", "word")


def _extract_ground_truth(source_path: str) -> str:
    """Extract ground truth label from path: active / inactive / unknown."""
    if "/active/" in source_path:
        return "active"
    if "/inactive/" in source_path:
        return "inactive"
    return "unknown"


def _extract_modality(source_path: str) -> str:
    """Extract the original modality from path."""
    lower = source_path.lower()
    for m in MODALITIES:
        if f"/{m}/" in lower:
            return m
    return "unknown"


def _extract_key_type(source_path: str) -> str:
    """Extract the key type from filename (characters before '$')."""
    fname = source_path.rsplit("/", 1)[-1]
    if "$" in fname:
        return fname.split("$")[0]
    return "unknown"


def build_results(
    records: list[dict[str, Any]], input_dir: Path, model: str, docker_image: str = ""
) -> list[dict[str, Any]]:
    """Build a results list with complete metadata."""
    results: list[dict[str, Any]] = []
    for r in records:
        src = (
            str(input_dir / r["file"])
            if not Path(r["file"]).is_absolute()
            else r["file"]
        )
        entry: dict[str, Any] = {
            "source_path": src,
            "result": _file_label(r),
            "ground_truth": _extract_ground_truth(src),
            "modality": _extract_modality(src),
            "key_type": _extract_key_type(src),
            "model": model,
            "docker_image": docker_image,
            "total_time_s": r.get("total_time_s", 0),
            "generation_time_s": r.get("generation_time_s", 0),
            "execution_time_s": r.get("execution_time_s", 0),
            "token_usage": r.get("token_usage", {}),
            "timestamp": r.get("timestamp", ""),
        }
        results.append(entry)
    return results


def build_statistics(results: list[dict[str, Any]]) -> dict[str, Any]:
    """Build statistics grouped by modality."""
    from collections import Counter

    total_counts: Counter[str] = Counter()
    modality_counts: dict[str, Counter[str]] = {}
    gt_counts: dict[str, Counter[str]] = {}

    for r in results:
        label = r["result"]
        modality = r.get("modality", "unknown")
        gt = r.get("ground_truth", "unknown")

        total_counts[label] += 1

        if modality not in modality_counts:
            modality_counts[modality] = Counter()
        modality_counts[modality][label] += 1

        if gt not in gt_counts:
            gt_counts[gt] = Counter()
        gt_counts[gt][label] += 1

    labels = ["VALID", "INVALID", "NOT_FOUND", "ERROR"]

    def _counter_to_dict(c: Counter[str]) -> dict[str, int]:
        return {lb: c.get(lb, 0) for lb in labels}

    stats: dict[str, Any] = {
        "total_files": len(results),
        "overall": _counter_to_dict(total_counts),
        "by_modality": {
            m: {"count": sum(mc.values()), **_counter_to_dict(mc)}
            for m, mc in sorted(modality_counts.items())
        },
        "by_ground_truth": {
            gt: {"count": sum(gc.values()), **_counter_to_dict(gc)}
            for gt, gc in sorted(gt_counts.items())
        },
    }
    return stats


def main() -> int:
    cfg = load_config("config.toml")

    log.info("Input dir : %s", cfg.input_dir)
    log.info("Output dir: %s", cfg.output_dir)
    log.info("Max workers: %d", cfg.max_workers)

    template = load_prompt_template()
    client = build_client(cfg)
    files = find_files(cfg.input_dir, cfg.extensions)
    log.info("Found %d candidate files", len(files))

    records: list[dict[str, Any]] = [None] * len(files)  # type: ignore[list-item]
    records_lock = threading.Lock()
    summary_path = cfg.output_dir / "summary.json"
    summary_path.parent.mkdir(parents=True, exist_ok=True)

    completed_count = 0
    total = len(files)

    def _flush_summary() -> None:
        """Write completed records to summary.json (caller must hold records_lock)."""
        done = [r for r in records if r is not None]
        results = build_results(done, cfg.input_dir, cfg.llm.model, cfg.docker_image)
        summary_path.write_text(
            json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def _process_one(idx: int, file_path: Path) -> None:
        nonlocal completed_count
        relative = file_path.relative_to(cfg.input_dir)
        log.info("[%d/%d] Processing: %s", idx + 1, total, relative)
        try:
            record = process_file(client, template, file_path, cfg)
        except Exception as exc:
            log.error("Failed: %s — %s", relative, exc)
            record = {
                "file": str(relative),
                "status": "error",
                "reason": str(exc),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }

        status = record.get("status", "unknown")
        if status == "processed":
            log.info("  -> %s (findings: %s)", status, record.get("finding_count", 0))
        else:
            log.info("  -> %s: %s", status, record.get("reason", ""))

        with records_lock:
            records[idx] = record
            completed_count += 1
            _flush_summary()

    with ThreadPoolExecutor(max_workers=cfg.max_workers) as executor:
        futures = {
            executor.submit(_process_one, idx, fp): idx for idx, fp in enumerate(files)
        }
        for future in as_completed(futures):
            exc = future.exception()
            if exc is not None:
                log.error("Unexpected thread error: %s", exc)

    # Final write
    done_records = [r for r in records if r is not None]
    results = build_results(
        done_records, cfg.input_dir, cfg.llm.model, cfg.docker_image
    )
    summary_path.write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Statistics
    stats = build_statistics(results)
    stats_path = cfg.output_dir / "statistics.json"
    stats_path.write_text(
        json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    ov = stats["overall"]
    log.info("=" * 60)
    log.info(
        "Total: %d files | VALID: %d, INVALID: %d, NOT_FOUND: %d, ERROR: %d",
        stats["total_files"],
        ov["VALID"],
        ov["INVALID"],
        ov["NOT_FOUND"],
        ov["ERROR"],
    )
    for m, mc in stats["by_modality"].items():
        log.info(
            "  [%s] %d files | VALID: %d, INVALID: %d, NOT_FOUND: %d, ERROR: %d",
            m,
            mc["count"],
            mc["VALID"],
            mc["INVALID"],
            mc["NOT_FOUND"],
            mc["ERROR"],
        )
    log.info("Results saved to: %s", summary_path)
    log.info("Statistics saved to: %s", stats_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
