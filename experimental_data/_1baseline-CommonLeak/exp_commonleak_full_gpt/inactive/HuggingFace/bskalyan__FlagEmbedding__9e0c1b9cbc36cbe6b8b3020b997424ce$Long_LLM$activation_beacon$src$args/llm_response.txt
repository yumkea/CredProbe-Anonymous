import re
import sys
import base64
import json
import requests

def safe_print(label: str):
    sys.stdout.write(label + "\n")

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if v in ("", "none", "null"):
        return True
    placeholders = [
        "changeme", "change_me", "your_", "xxx", "xxxx", "todo", "example", "test",
        "<placeholder>", "placeholder", "replace_me", "dummy", "sample"
    ]
    return any(p in v for p in placeholders)

def validate_hf_token_live(token: str, timeout: float = 5.0) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token.strip()):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token.strip()}"},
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
    # Embedded detected secret/PII from provided file content:
    hf_access_token = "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"

    findings = []
    # HuggingFace token detection/validation
    if re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", hf_access_token.strip()):
        findings.append(("hf_token", hf_access_token))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "hf_token":
            safe_print(validate_hf_token_live(value))
        else:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any unexpected error, mark detected items as invalid.
        safe_print("[INVALID]")