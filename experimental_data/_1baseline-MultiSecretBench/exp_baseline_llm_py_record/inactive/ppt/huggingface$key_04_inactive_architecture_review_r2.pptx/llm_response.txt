import re
import sys
import requests

TOKEN = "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"

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "placeholder", "<placeholder>", "xxxx", "xxx", "todo", "example", "test", "dummy",
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace_me", "replace-with", "redacted"]):
        return True
    return False

def validate_huggingface_token(tok: str) -> str:
    if not tok.startswith("hf_") or len(tok) < 20 or is_placeholder(tok):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{10,}", tok):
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
    try:
        found = []
        if TOKEN and isinstance(TOKEN, str) and TOKEN.strip():
            found.append(("huggingface_token", TOKEN))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, v in found:
            print(validate_huggingface_token(v))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()