import base64
import json
import re
import sys

import requests


def safe_print(label):
    sys.stdout.write(label + "\n")


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "xxx",
        "xxxx",
        "changeme",
        "change_me",
        "your_key_here",
        "your_api_key_here",
        "yourtoken",
        "your_token_here",
        "todo",
        "<placeholder>",
        "placeholder",
        "example",
        "test",
        "sample",
        "none",
        "null",
        "undefined",
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False


def validate_hf_token(token: str, timeout: float = 5.0) -> str:
    try:
        if not token or is_placeholder(token) or not token.startswith("hf_") or len(token) < 20:
            return "[INVALID]"
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def validate_brainshop_key(url: str) -> str:
    try:
        # Extract bid & key from URL and perform a live call (best-effort).
        m = re.search(r"[?&]bid=(\d+).*?[?&]key=([A-Za-z0-9]+)", url)
        if not m:
            return "[INVALID]"
        bid = m.group(1)
        key = m.group(2)
        if is_placeholder(key) or len(key) < 6:
            return "[INVALID]"
        test_url = f"http://api.brainshop.ai/get?bid={bid}&key={key}&uid=0&msg=ping"
        r = requests.get(test_url, timeout=5.0)
        if r.status_code != 200:
            return "[INVALID]"
        try:
            j = r.json()
        except Exception:
            return "[INVALID]"
        if isinstance(j, dict) and isinstance(j.get("cnt"), str) and j.get("cnt").strip():
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def validate_openai_key(token: str, timeout: float = 5.0) -> str:
    try:
        if not token or is_placeholder(token) or not token.startswith("sk-") or len(token) < 20:
            return "[INVALID]"
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def validate_removebg_key(token: str) -> str:
    try:
        # Format-only (no key present in file; this would be validated if found).
        if not token or is_placeholder(token) or len(token) < 10:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"


def main():
    results = []

    # Extracted from file content:
    hf_token = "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"
    results.append(validate_hf_token(hf_token))

    brainshop_url = "http://api.brainshop.ai/get?bid=175685&key=Pg8Wu8mrDQjfr0uv&uid=["
    results.append(validate_brainshop_key(brainshop_url))

    if not results:
        safe_print("[NOT_FOUND]")
        return

    for r in results:
        safe_print(r)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for an unhandled error path.
        safe_print("[INVALID]")