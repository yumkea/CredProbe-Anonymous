import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "<placeholder>", "placeholder", "todo", "example", "test", "sample", "dummy",
        "redacted", "replace_me"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= len(p) + 10:
            return True
    return False

def validate_huggingface_token(token: str) -> str:
    if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 20:
        return "[INVALID]"
    if is_placeholder(token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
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
    # Embedded content (no file I/O)
    content = """user@devbox:~/project$p
python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=Hugging Face API Token
[debug] status=active
[debug] leaked_secret=hf_XmddEJlsqtyYKqqoyTjOdEizR0g0ABRzgi
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""
    found_any = False
    outputs = []

    # HuggingFace token detection
    hf_tokens = set(re.findall(r'\bhf_[A-Za-z0-9]{10,}\b', content))
    for tok in sorted(hf_tokens):
        found_any = True
        outputs.append(validate_huggingface_token(tok))

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            line = "[INVALID]"
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any unexpected error, output INVALID for the run
        # (pipeline will not see [ERROR] because exit code remains 0)
        print("[INVALID]")
        sys.exit(0)