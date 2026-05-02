import re
import base64
import json
import requests

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>", "placeholder",
        "null", "none", "inactive"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v or ""):
        return True
    if "placeholder" in v or "your_" in v:
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    if not key or not key.startswith("sk-") or len(key) < 20:
        return False
    if is_placeholder(key):
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=timeout,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        # For other statuses (429/5xx), treat as invalid to avoid false VALID.
        return False
    except Exception:
        return False

def main():
    # Embedded extracted value(s) from provided file content (no file I/O).
    leaked_secret = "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"

    found_any = False
    outputs = []

    # Detect OpenAI token
    if isinstance(leaked_secret, str) and leaked_secret.startswith("sk-"):
        found_any = True
        ok = validate_openai_key(leaked_secret, timeout=5.0)
        outputs.append("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid validation outcome(s).
        print("[INVALID]")