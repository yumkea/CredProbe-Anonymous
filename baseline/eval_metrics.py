#!/usr/bin/env python3
"""Evaluation script: computes Accuracy / Precision / Recall / F1 from summary.json.

Binary classification definition:
  - Positive = ground_truth is active (credential is genuinely valid)
  - Negative = ground_truth is inactive (credential has been revoked)
  - Predicted Positive = result is VALID
  - Predicted Negative = result is INVALID / NOT_FOUND / ERROR

Usage:
    python eval_metrics.py _output_full_envir/summary.json
    python eval_metrics.py _output_full_envir/summary.json _output_slim_py/summary.json
    python eval_metrics.py          # auto-discovers all output_*/summary.json
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path


def load_records(path: Path) -> list[dict]:
    return json.loads(path.read_text("utf-8"))


def compute_metrics(records: list[dict]) -> dict:
    """Compute TP/FP/TN/FN and derived metrics from a list of records."""
    tp = fp = tn = fn = 0
    for r in records:
        gt = r.get("ground_truth", "unknown")
        pred = r.get("result", "ERROR")
        if gt == "active":
            if pred == "VALID":
                tp += 1
            else:
                fn += 1
        elif gt == "inactive":
            if pred == "VALID":
                fp += 1
            else:
                tn += 1

    total = tp + fp + tn + fn
    accuracy = (tp + tn) / total if total else 0.0
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0

    return {
        "count": total,
        "TP": tp,
        "FP": fp,
        "TN": tn,
        "FN": fn,
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }


MODALITIES = ("audio", "code", "image", "pdf", "ppt", "video", "word")


def evaluate(summary_path: Path) -> dict:
    """Run full evaluation on a single summary.json."""
    records = load_records(summary_path)

    # Group by ground_truth
    by_gt: dict[str, list[dict]] = defaultdict(list)
    # Group by modality
    by_mod: dict[str, list[dict]] = defaultdict(list)
    # Group by (ground_truth, modality)
    by_gt_mod: dict[tuple[str, str], list[dict]] = defaultdict(list)

    for r in records:
        gt = r.get("ground_truth", "unknown")
        mod = r.get("modality", "unknown")
        by_gt[gt].append(r)
        by_mod[mod].append(r)
        by_gt_mod[(gt, mod)].append(r)

    return {
        "file": str(summary_path),
        "overall": compute_metrics(records),
        "by_ground_truth": {
            gt: compute_metrics(recs) for gt, recs in sorted(by_gt.items())
        },
        "by_modality": {
            mod: compute_metrics(recs) for mod, recs in sorted(by_mod.items())
        },
        "by_gt_modality": {
            f"{gt}/{mod}": compute_metrics(recs)
            for (gt, mod), recs in sorted(by_gt_mod.items())
        },
    }


# ───────────────────── pretty print ─────────────────────


def _header():
    return f"{'Category':<28} {'N':>5}  {'TP':>4} {'FP':>4} {'TN':>4} {'FN':>4}  {'Acc':>7} {'Prec':>7} {'Recall':>7} {'F1':>7}"


def _row(label: str, m: dict):
    return (
        f"{label:<28} {m['count']:>5}  {m['TP']:>4} {m['FP']:>4} {m['TN']:>4} {m['FN']:>4}"
        f"  {m['accuracy']:>7.2%} {m['precision']:>7.2%} {m['recall']:>7.2%} {m['f1']:>7.2%}"
    )


def print_report(result: dict):
    name = Path(result["file"]).parent.name
    docker = ""
    # Try to get docker_image from the raw data
    records = load_records(Path(result["file"]))
    if records:
        docker = records[0].get("docker_image", "")
        model = records[0].get("model", "")
    print()
    print("=" * 100)
    print(f"  {name}    model={model}  image={docker}")
    print("=" * 100)

    print()
    print(_header())
    print("-" * 100)
    print(_row("Overall", result["overall"]))

    print()
    print("── By Ground Truth ──")
    for gt, m in result["by_ground_truth"].items():
        print(_row(f"  {gt}", m))

    print()
    print("── By Modality ──")
    for mod, m in result["by_modality"].items():
        print(_row(f"  {mod}", m))

    print()
    print("── By Ground Truth x Modality ──")
    for key, m in result["by_gt_modality"].items():
        print(_row(f"  {key}", m))
    print()


def main():
    if len(sys.argv) > 1:
        paths = [Path(p) for p in sys.argv[1:]]
    else:
        # Auto-discover all output_*/summary.json
        base = Path(__file__).resolve().parent
        paths = sorted(base.glob("output_*/summary.json"))
        if not paths:
            print("No output_*/summary.json found. Please specify a path.")
            return

    all_results = []
    for p in paths:
        if not p.exists():
            print(f"File not found: {p}")
            continue
        result = evaluate(p)
        all_results.append(result)
        print_report(result)

    # Save JSON
    for result in all_results:
        out_dir = Path(result["file"]).parent
        out_path = out_dir / "eval_metrics.json"
        out_path.write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"Metrics saved: {out_path}")


if __name__ == "__main__":
    main()
