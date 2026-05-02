import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_token_here",
        "todo", "tbd", "example", "sample", "test", "dummy", "xxx", "<placeholder>",
        "placeholder", "insert", "replace_me"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_huggingface_token(tok: str) -> bool:
    if not tok or is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", tok):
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
    found = []

    # Extracted from provided file content (hardcoded, no file I/O)
    hf_token = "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"
    found.append(("huggingface_token", hf_token))

    any_printed = False
    for kind, val in found:
        if kind == "huggingface_token":
            ok = validate_huggingface_token(val)
        else:
            ok = False
        print("[VALID]" if ok else "[INVALID]")
        any_printed = True

    if not any_printed:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)