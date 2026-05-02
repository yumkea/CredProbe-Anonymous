import re
import sys
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "redacted", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "placeholder" in v or "your_" in v:
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> str:
    try:
        k = key.strip().strip('"').strip("'")
        if is_placeholder(k):
            return "[INVALID]"
        if not k.startswith("sk-") or len(k) < 20:
            return "[INVALID]"
        # Basic charset sanity (OpenAI keys are typically URL-safe-ish; allow a broad safe set)
        if not re.fullmatch(r"sk-[A-Za-z0-9_\-\.]+", k):
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {k}"}
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Other statuses: treat as invalid (can't confirm usable)
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    # Embedded extracted value from provided file content (no file I/O)
    leaked_secret = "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"

    findings = []

    # Detect OpenAI token
    if re.search(r"\bsk-[A-Za-z0-9_\-\.]{16,}\b", leaked_secret):
        findings.append(("openai_key", leaked_secret))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        if kind == "openai_key":
            sys.stdout.write(validate_openai_key(value) + "\n")
        else:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; if something unexpected happens, treat as invalid for one finding if any, else not_found.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass