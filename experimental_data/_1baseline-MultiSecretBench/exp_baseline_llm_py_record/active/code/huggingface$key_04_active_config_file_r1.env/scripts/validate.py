import re
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtokenhere", "todo", "tbd", "example", "test", "sample", "xxx", "xxxx",
        "<placeholder>", "placeholder", "null", "none", "na", "n/a"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_huggingface_token(token: str, timeout: float = 5.0) -> str:
    try:
        t = (token or "").strip().strip('"').strip("'")
        if not t.startswith("hf_") or len(t) < 20 or is_placeholder(t):
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        headers = {"Authorization": f"Bearer {t}"}
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    leaked_secret = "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"
    if re.fullmatch(r"hf_[A-Za-z0-9]{20,}", leaked_secret.strip()):
        found.append(("huggingface_token", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        if kind == "huggingface_token":
            print(validate_huggingface_token(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")