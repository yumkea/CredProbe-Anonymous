import re
import sys
import json
import base64
import requests

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").strip()
    if not s:
        return True
    low = s.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key", "your token",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "sample", "test",
        "dummy", "redacted", "replace_me", "replace-me"
    ]
    if low in placeholders:
        return True
    if any(p in low for p in ["<your", "your_", "your-", "insert_", "insert-"]):
        return True
    return False

def validate_openai_key_live(token: str, timeout: float = 5.0) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    # Minimal format sanity: OpenAI keys typically start with sk- and are reasonably long
    if not token.startswith("sk-") or len(token) < 20:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Other statuses: treat as invalid to avoid ambiguous "valid" without confirmation
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    # Embedded content-derived secret (do not print it)
    openai_key = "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"

    findings = []
    if openai_key and openai_key.startswith("sk-"):
        findings.append(("openai_api_key", openai_key))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for _, val in findings:
        sys.stdout.write(validate_openai_key_live(val) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID per requirement
        sys.stdout.write("[INVALID]\n")