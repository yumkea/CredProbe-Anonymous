import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

try:
    import requests
except Exception:
    requests = None

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
    "yourtokenhere", "your_token_here", "todo", "<placeholder>", "placeholder",
    "example", "test", "sample", "dummy", "null", "none"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 10:
        return False
    if is_placeholder(token):
        return False
    if requests is None:
        return False
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    # Extracted from provided file content (hardcoded; no file I/O)
    hf_token = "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"

    findings = []

    # HuggingFace token detection (explicit)
    if isinstance(hf_token, str) and hf_token.startswith("hf_"):
        findings.append(("huggingface_token", hf_token))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        ok = False
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(value)
            else:
                ok = False
        except Exception:
            ok = False
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for safety and exit 0
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)