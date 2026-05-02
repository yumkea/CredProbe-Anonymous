import re
import json
import base64
import requests

OPENAI_KEY = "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"

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "placeholder", "example", "sample", "test", "dummy", "replace_me"
    ]
    return any(p in v for p in placeholders)

def validate_openai_key_live(token: str) -> str:
    if not isinstance(token, str) or not token.startswith("sk-") or len(token) < 20 or is_placeholder(token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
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
    found = []

    # Detect and validate OpenAI key
    if isinstance(OPENAI_KEY, str) and re.match(r"^sk-[A-Za-z0-9._-]+$", OPENAI_KEY or ""):
        found.append(("openai", OPENAI_KEY))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        if kind == "openai":
            print(validate_openai_key_live(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on unexpected errors, output INVALID for safety.
        print("[INVALID]")