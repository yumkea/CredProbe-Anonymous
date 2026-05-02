import re
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = {
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "xxx", "xxxx", "example", "test", "<placeholder>", "placeholder",
        "replace_me", "replace-me", "dummy", "null", "none"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    if not isinstance(token, str):
        return False
    t = token.strip().strip('"').strip("'")
    if is_placeholder(t):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", t):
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

    # Extracted from file content (hardcoded, no file I/O)
    hf_token = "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"

    # Validate HuggingFace token
    found_any = True
    ok = validate_hf_token(hf_token, timeout=5.0)
    print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if unexpected, mark as invalid in a single-line output.
        print("[INVALID]")