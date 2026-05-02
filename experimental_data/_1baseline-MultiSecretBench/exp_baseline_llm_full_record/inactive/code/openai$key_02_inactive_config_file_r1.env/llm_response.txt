import base64
import json
import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
        "<placeholder>", "placeholder", "example", "test", "xxx", "xxxxx", "redacted",
        "replace_me", "sample", "dummy", "none", "null"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> str:
    k = key.strip().strip('"').strip("'")
    if not k.startswith("sk-") or len(k) < 20:
        return "[INVALID]"
    if is_placeholder(k):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    leaked_secret = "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"

    findings = []
    if leaked_secret and leaked_secret.strip():
        findings.append(("openai_api_key", leaked_secret))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        if kind == "openai_api_key":
            sys.stdout.write(validate_openai_key(value) + "\n")
        else:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")