import requests
import re
import sys
import base64
import json
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "fixme", "placeholder", "<placeholder>", "example",
        "sample", "test", "xxx", "xxxx", "null", "none", "n/a"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace_me", "replace-me"]):
        return True
    return False

def validate_openai_key_live(key: str, timeout: float = 5.0) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # For other statuses (e.g., 429/5xx), treat as invalid to avoid claiming valid without verification
        return False
    except Exception:
        return False

def extract_secrets(text: str):
    found = []
    # OpenAI API key patterns (sk-..., including sk-proj-)
    for m in re.finditer(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text):
        found.append(("openai_api_key", m.group(0)))
    return found

def main():
    try:
        file_text = (
            "user@devbox:~/project$ python tools/print_debug_settings.py\n"
            "[debug] boot sequence ok\n"
            "[debug] secret_type=OpenAI API Key\n"
            "[debug] status=active\n"
            "[debug] leaked_secret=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\n"
            "[debug] next_step=rotate_after_capture\n"
            "user@devbox:~/project$\n"
        )

        items = extract_secrets(file_text)

        if not items:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in items:
            ok = False
            try:
                if typ == "openai_api_key":
                    ok = validate_openai_key_live(val, timeout=5.0)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not raise; print INVALID for any unexpected failure
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()