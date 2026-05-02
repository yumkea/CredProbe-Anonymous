import re
import sys
import json
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "test", "sample", "placeholder", "<placeholder>",
        "xxx", "xxxx", "null", "none"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    if "your" in low and "key" in low:
        return True
    return False

def validate_openai_key(token: str, timeout: float = 5.0) -> bool:
    t = token.strip().strip('"').strip("'")
    if is_placeholder(t):
        return False
    if not t.startswith("sk-"):
        return False
    if len(t) < 20:
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {t}"}
    try:
        resp = requests.get(url, headers=headers, timeout=timeout)
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False
    results = []

    leaked_secret = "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"

    if leaked_secret and leaked_secret.strip():
        found_any = True
        ok = validate_openai_key(leaked_secret, timeout=5.0)
        results.append("[VALID]" if ok else "[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for line in results:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)