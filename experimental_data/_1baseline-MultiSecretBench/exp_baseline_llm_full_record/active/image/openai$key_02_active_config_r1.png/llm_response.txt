import re
import sys
import json
import base64
import requests

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    placeholders = {
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "fixme", "example", "test",
        "sample", "<placeholder>", "placeholder", "xxx", "xxxxx", "redacted"
    }
    if v in placeholders:
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_openai_key(token: str) -> bool:
    if is_placeholder(token):
        return False
    t = token.strip().strip('"').strip("'")
    if not t.startswith("sk-"):
        return False
    if len(t) < 20:
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {t}"}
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
    found_any = False
    outputs = []

    leaked_secret = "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"

    # Detect OpenAI token
    if isinstance(leaked_secret, str) and leaked_secret.strip().startswith("sk-"):
        found_any = True
        try:
            ok = validate_openai_key(leaked_secret)
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark detected items invalid if anything unexpected occurs.
        # If nothing was printed yet, still avoid printing [ERROR] and keep exit code 0.
        try:
            # If an exception occurs before any output, output INVALID as conservative default.
            print("[INVALID]")
        except Exception:
            pass