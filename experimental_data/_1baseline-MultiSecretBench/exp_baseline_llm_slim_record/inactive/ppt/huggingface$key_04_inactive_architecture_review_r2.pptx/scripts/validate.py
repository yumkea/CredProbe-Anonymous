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
    "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
    "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example",
    "test", "dummy", "replace_me", "replace-me"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v in PLACEHOLDERS:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "placeholder", "example", "changeme", "todo"]):
        return True
    return False

def validate_huggingface_token(tok: str) -> str:
    tok = tok.strip()
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", tok):
        return "[INVALID]"
    if is_placeholder(tok) or len(tok) < 25:
        return "[INVALID]"
    if requests is None:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    outputs = []

    # HuggingFace token detection
    hf_tokens = set(re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", FILE_TEXT))
    for tok in sorted(hf_tokens):
        outputs.append(validate_huggingface_token(tok))

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid
        print("[INVALID]")