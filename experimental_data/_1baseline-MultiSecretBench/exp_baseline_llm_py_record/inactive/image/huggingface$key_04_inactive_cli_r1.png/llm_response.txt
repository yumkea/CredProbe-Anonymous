import re
import sys
import base64
import json
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "replace_me"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def validate_hf_token(token: str) -> bool:
    if not token.startswith("hf_"):
        return False
    if is_placeholder(token):
        return False
    if len(token) < 20:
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
    found = []
    text = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=Hugging Face API Token
[debug] status=inactive
[debug] leaked_secret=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
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""
    m = re.search(r"\bleaked_secret=(hf_[A-Za-z0-9_-]{10,})\b", text)
    if m:
        found.append(("hf_token", m.group(1)))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "hf_token":
                ok = validate_hf_token(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)