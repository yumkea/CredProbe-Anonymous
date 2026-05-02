import re
import sys
import base64
import json

try:
    import requests
except Exception:
    requests = None

OPENAI_KEY = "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"

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key-here", "your token", "your_token",
        "todo", "tbd", "example", "sample", "test", "dummy", "placeholder", "<placeholder>", "xxx",
        "xxxx", "redacted"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "your_", "your-", "insert_", "paste_", "replace_"]):
        if any(k in v for k in ["key", "token", "secret", "password", "passwd", "pwd"]):
            return True
    return False

def validate_openai_key_live(key: str) -> bool:
    if is_placeholder(key):
        return False
    if not isinstance(key, str) or not key.startswith("sk-") or len(key) < 20:
        return False
    if requests is None:
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []

    # Detect OpenAI key (sk- / sk-proj- variants)
    if isinstance(OPENAI_KEY, str) and re.match(r"^sk-[A-Za-z0-9_\-]{10,}$", OPENAI_KEY.strip()):
        findings.append(("openai_key", OPENAI_KEY.strip()))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        ok = False
        try:
            if kind == "openai_key":
                ok = validate_openai_key_live(value)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; conservative output
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)