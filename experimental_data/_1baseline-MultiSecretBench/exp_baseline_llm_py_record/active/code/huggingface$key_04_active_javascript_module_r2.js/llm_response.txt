import re
import sys
import json
import base64
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your-api-key-here",
        "your_token_here", "todo", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    if "your" in v and "token" in v:
        return True
    return False

def validate_huggingface_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", tok or ""):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {tok}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []

    # Extracted from provided file content
    hf_token = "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"
    findings.append(("huggingface_token", hf_token))

    printed = 0
    for kind, value in findings:
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(value)
                print("[VALID]" if ok else "[INVALID]")
                printed += 1
        except Exception:
            print("[INVALID]")
            printed += 1

    if printed == 0:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, behave as invalid for a single inferred finding.
        # But if truly no output occurred, still output [INVALID] to avoid non-zero exit.
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)