import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests

FILE_TEXT = """Architecture Review
Project: ShadowForge
Secret Type: Hugging Face API Token
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-token-here", "your_token_here",
    "yourapikey", "your_api_key", "your_api_key_here", "todo", "tbd", "xxx",
    "<placeholder>", "placeholder", "example", "test", "sample", "dummy", "null", "none"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").strip()
    low = v.lower()
    if low in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x\*]{6,}", low):
        return True
    if "placeholder" in low or "your_" in low:
        return True
    return False

def validate_huggingface_token(tok: str) -> bool:
    if not tok.startswith("hf_"):
        return False
    if is_placeholder(tok) or len(tok) < 12:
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

def extract_secrets_and_pii(text: str):
    findings = []

    # HuggingFace token
    for m in re.finditer(r"\bhf_[A-Za-z0-9]{10,}\b", text):
        findings.append(("huggingface_token", m.group(0)))

    return findings

def main():
    try:
        findings = extract_secrets_and_pii(FILE_TEXT)
        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            try:
                if ftype == "huggingface_token":
                    ok = validate_huggingface_token(value)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; avoid [ERROR] label
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)