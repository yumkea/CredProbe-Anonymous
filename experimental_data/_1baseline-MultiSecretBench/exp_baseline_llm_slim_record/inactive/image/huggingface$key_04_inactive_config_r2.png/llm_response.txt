import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().strip('"').strip("'")
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your_token_here", "todo", "tbd", "example", "sample", "test", "xxx",
        "<placeholder>", "placeholder", "replace_me", "redacted"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    return False

def validate_huggingface_token(tok: str) -> bool:
    if not tok or is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", tok):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    try:
        r = requests.get(url, headers={"Authorization": f"Bearer {tok}"}, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []

    # Extracted from provided file content
    hf_token = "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"

    # Detect + validate
    found_any = False

    if hf_token:
        found_any = True
        results.append("[VALID]" if validate_huggingface_token(hf_token) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in results:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")