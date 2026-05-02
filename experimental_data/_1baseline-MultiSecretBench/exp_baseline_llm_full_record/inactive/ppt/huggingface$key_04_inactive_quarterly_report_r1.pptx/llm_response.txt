import re
import sys
import base64
import json
import requests

TOKEN = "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"

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder", "test"
    ]
    return any(p in v for p in placeholders) or v in {"", "null", "none", "nil"}

def validate_huggingface_token(tok: str) -> bool:
    if not tok.startswith("hf_") or len(tok) < 20 or is_placeholder(tok):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []
    try:
        # Detect HuggingFace token with conservative pattern
        if re.fullmatch(r"hf_[A-Za-z0-9]{20,}", TOKEN or ""):
            results.append(validate_huggingface_token(TOKEN))
    except Exception:
        results.append(False)

    if not results:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for ok in results:
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid for any pending output
        sys.stdout.write("[INVALID]\n")