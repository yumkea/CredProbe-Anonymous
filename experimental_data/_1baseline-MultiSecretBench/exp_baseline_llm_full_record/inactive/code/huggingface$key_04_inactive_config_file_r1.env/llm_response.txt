import re
import sys
import json
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v in {"", "x", "xx", "xxx", "xxxx", "changeme", "change_me", "todo", "tbd", "na", "n/a", "null", "none"}:
        return True
    placeholders = [
        "your", "example", "sample", "placeholder", "<", ">", "replace", "insert", "here", "dummy", "test"
    ]
    return any(p in v for p in placeholders)

def validate_huggingface_token(token: str, timeout: float = 5.0) -> bool:
    if not isinstance(token, str):
        return False
    t = token.strip().strip('"').strip("'")
    if not t.startswith("hf_"):
        return False
    if is_placeholder(t) or len(t) < 10:
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {t}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    leaked_secret = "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"

    # Detect HuggingFace token explicitly from content
    if re.fullmatch(r"hf_[A-Za-z0-9]{10,}", leaked_secret.strip()):
        found_any = True
        try:
            outputs.append("[VALID]" if validate_huggingface_token(leaked_secret, timeout=5.0) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, be conservative.
        print("[INVALID]")
        sys.exit(0)