import re
import sys
import json
import base64

try:
    import requests
except Exception:
    requests = None

OPENAI_KEY = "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"

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    bad = [
        "changeme", "change_me", "your_key", "your_api_key", "yourapikey", "your token",
        "todo", "tbd", "example", "test", "sample", "<placeholder>", "placeholder",
        "xxxx", "xxx", "dummy", "replace_me"
    ]
    return any(b in v for b in bad)

def validate_openai_key_live(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9._-]{20,}", key):
        return False
    if requests is None:
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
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

    # Detect OpenAI token
    if OPENAI_KEY.startswith("sk-"):
        found.append(("openai", OPENAI_KEY))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        ok = False
        try:
            if kind == "openai":
                ok = validate_openai_key_live(val)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid for detected item(s) or NOT_FOUND if none detectable
        try:
            if OPENAI_KEY and OPENAI_KEY.startswith("sk-"):
                print("[INVALID]")
            else:
                print("[NOT_FOUND]")
        except Exception:
            pass
        sys.exit(0)