import re
import sys
import json
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "change_me",
        "todo", "tbd", "<placeholder>", "placeholder", "example", "test", "dummy"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "change", "placeholder", "example", "dummy"]) and len(v) <= 40:
        return True
    return False

def validate_openai_key(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    if not token.startswith("sk-"):
        return False
    if len(token) < 20:
        return False
    # Live validation (required): call OpenAI models endpoint
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses treated as invalid for audit purposes
        return False
    except Exception:
        return False

def main():
    try:
        content = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=OpenAI API Key
[debug] status=active
[debug] leaked_secret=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
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""
        found = []

        # OpenAI key detection: sk-... (including sk-proj-...)
        # Use conservative pattern to avoid matching random "sk-" fragments
        for m in re.finditer(r'(?<![A-Za-z0-9_-])(sk-(?:proj-)?[A-Za-z0-9][A-Za-z0-9_\-]{15,})(?![A-Za-z0-9_-])', content):
            found.append(("openai_key", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            ok = False
            try:
                if typ == "openai_key":
                    ok = validate_openai_key(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not raise; print INVALID and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)