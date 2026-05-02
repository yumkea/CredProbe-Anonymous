import re
import sys
import json
import base64
import requests

TIMEOUT = 5

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key-here", "yourapikeyhere",
    "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "dummy", "sample",
    "xxx", "xxxx", "redacted", "none", "null"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x\*#\-_\.]{3,}", v or "") is not None:
        return True
    if "your_" in v or "replace" in v:
        return True
    return False

def validate_huggingface_token(tok: str) -> str:
    if not isinstance(tok, str):
        return "[INVALID]"
    tok = tok.strip()
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", tok):
        return "[INVALID]"
    if is_placeholder(tok):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=TIMEOUT,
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

    leakedSecret = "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"
    outputs.append(validate_huggingface_token(leakedSecret))

    if not outputs:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            line = "[INVALID]"
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)