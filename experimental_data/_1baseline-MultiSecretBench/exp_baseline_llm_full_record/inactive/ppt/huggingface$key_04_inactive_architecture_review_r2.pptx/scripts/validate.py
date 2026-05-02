import re
import sys
import json
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "redacted", "notset", "none", "null"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_huggingface_token(tok: str) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{30,}", tok or ""):
        return False
    if is_placeholder(tok):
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

def main():
    labels = []
    try:
        # Embedded detection result from provided file content
        hf_token = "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"

        found_any = False

        if hf_token and hf_token.startswith("hf_"):
            found_any = True
            labels.append("[VALID]" if validate_huggingface_token(hf_token) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for lab in labels:
                print(lab)
    except Exception:
        # Must never crash; print INVALID instead
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)