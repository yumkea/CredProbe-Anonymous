import re
import json
import base64
import requests

OPENAI_KEY = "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"

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|your[_-]?(?:api[_-]?key|token|secret|password|passwd|pwd|key)|changeme|changeit|todo|tbd|null|none|example|test|placeholder|<.*?>)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('"').strip("'")
    if not s2:
        return True
    if PLACEHOLDER_RE.match(s2):
        return True
    if "REPLACE_ME" in s2.upper():
        return True
    return False

def validate_openai_key_live(key: str) -> bool:
    if not isinstance(key, str):
        return False
    if is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    if len(key) < 20:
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
    found_any = False

    # Detected secret: OpenAI API Key
    key = OPENAI_KEY
    if isinstance(key, str) and key:
        found_any = True
        ok = False
        try:
            ok = validate_openai_key_live(key)
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID rather than raising.
        print("[INVALID]")