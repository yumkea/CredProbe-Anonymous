#!/usr/bin/env python3
"""Download all models required for inference from Hugging Face Hub.

Usage:
    python download_models.py

Dependencies:
    pip install huggingface_hub

Models  downloaded:
    - Qwen2.5-VL-7B-Instruct     (vision OCR main model)
    - DeepSeek-OCR-2-model        (fast stage-1 OCR)
    - canary-qwen-2.5b            (English audio transcription)
    - models/PP-OCRv4-Server      (PaddleOCR server-grade models)
"""

from pathlib import Path

from huggingface_hub import snapshot_download

# Project root directory (same directory as this script)
ROOT = Path(__file__).parent


def download_qwen_vl():
    """Download Qwen2.5-VL-7B-Instruct vision-language model."""
    dst = ROOT / "Qwen2.5-VL-7B-Instruct"
    if dst.exists():
        print(f"[skip] {dst} already exists")
        return
    print("[download] Qwen2.5-VL-7B-Instruct ...")
    snapshot_download(
        repo_id="Qwen/Qwen2.5-VL-7B-Instruct",
        local_dir=str(dst),
        ignore_patterns=["*.md", "*.txt", "original/*"],
    )
    print(f"[done] saved to {dst}")


def download_deepseek_ocr2():
    """Download DeepSeek-OCR-2 model."""
    dst = ROOT / "DeepSeek-OCR-2-model"
    if dst.exists():
        print(f"[skip] {dst} already exists")
        return
    print("[download] DeepSeek-OCR-2 ...")
    snapshot_download(
        repo_id="deepseek-ai/DeepSeek-OCR-2",
        local_dir=str(dst),
        ignore_patterns=["*.md", "*.txt"],
    )
    print(f"[done] saved to {dst}")


def download_canary():
    """Download Canary-Qwen-2.5B (NeMo SALM) English ASR model."""
    dst = ROOT / "canary-qwen-2.5b"
    if dst.exists():
        print(f"[skip] {dst} already exists")
        return
    print("[download] Canary-Qwen-2.5B ...")
    snapshot_download(
        repo_id="nvidia/canary-qwen-2.5b",
        local_dir=str(dst),
        ignore_patterns=["*.md", "*.txt"],
    )
    print(f"[done] saved to {dst}")


def download_paddle_ocr():
    """Download PaddleOCR PP-OCRv4-Server models (detection / recognition / angle classifier)."""
    base = ROOT / "models" / "PP-OCRv4-Server"

    # Each sub-model: Hugging Face repo ID and local directory name
    paddle_models = [
        {
            "repo_id": "paddlepaddle/PP-OCRv4_det_server_infer",
            "local_name": "ch_PP-OCRv4_det_server_infer",
            "desc": "text detection model (108M)",
        },
        {
            "repo_id": "paddlepaddle/PP-OCRv4_rec_server_infer",
            "local_name": "ch_PP-OCRv4_rec_server_infer",
            "desc": "text recognition model (88M)",
        },
        {
            "repo_id": "paddlepaddle/ch_ppocr_mobile_v2.0_cls_infer",
            "local_name": "ch_ppocr_mobile_v2.0_cls_infer",
            "desc": "angle classifier model",
        },
    ]

    for m in paddle_models:
        dst = base / m["local_name"]
        if dst.exists():
            print(f"[skip] {dst.name} already exists")
            continue
        print(f"[download] PaddleOCR {m['desc']} ...")
        dst.mkdir(parents=True, exist_ok=True)
        snapshot_download(
            repo_id=m["repo_id"],
            local_dir=str(dst),
            ignore_patterns=["*.md", "*.txt"],
        )
        print(f"[done] saved to {dst}")


def main():
    print("=" * 60)
    print("Downloading all models")
    print("=" * 60)
    download_qwen_vl()
    download_deepseek_ocr2()
    download_canary()
    download_paddle_ocr()
    print("=" * 60)
    print("All models downloaded.")
    print("=" * 60)


if __name__ == "__main__":
    main()
