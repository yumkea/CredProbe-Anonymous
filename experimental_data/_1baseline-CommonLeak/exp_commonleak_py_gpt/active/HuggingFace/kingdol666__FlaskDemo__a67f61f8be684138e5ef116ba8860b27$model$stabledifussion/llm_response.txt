import base64
import json
import re
import sys
import time

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder",
        "replace_me", "replace-me", "insert_key", "insert-key", "dummy"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 60:
            return True
    return False


def validate_huggingface_token(token: str) -> bool:
    if not token.startswith("hf_"):
        return False
    if is_placeholder(token) or len(token) < 20:
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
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
    findings = []

    # Extracted from file content
    hf_token = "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"
    findings.append(("huggingface_token", hf_token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected top-level errors.
        print("[INVALID]")