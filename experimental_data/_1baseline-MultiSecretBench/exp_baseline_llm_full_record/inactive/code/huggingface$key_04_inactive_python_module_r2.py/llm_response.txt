import re
import sys
import json
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxx", "placeholder",
        "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v or ""):
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if not isinstance(token, str):
        return False
    token = token.strip()
    if not token.startswith("hf_"):
        return False
    if len(token) < 20 or len(token) > 200:
        return False
    if is_placeholder(token):
        return False

    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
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
    found_any = False

    # Embedded extracted value from file content (do not print it)
    hf_token = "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"

    # Detect token presence (strict pattern)
    if isinstance(hf_token, str) and re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", hf_token.strip()):
        found_any = True
        try:
            ok = validate_huggingface_token(hf_token)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on unexpected error, print INVALID and exit 0
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)