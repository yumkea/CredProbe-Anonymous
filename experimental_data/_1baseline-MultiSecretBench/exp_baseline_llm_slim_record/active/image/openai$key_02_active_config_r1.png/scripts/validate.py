import re
import sys
import json
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "todo", "tbd", "xxx", "xxxx", "your_key_here", "your-api-key",
        "<placeholder>", "placeholder", "example", "test", "sample", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace_me", "replace-this", "enter_", "insert_"]):
        return True
    return False

def validate_openai_key_live(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    if not token.startswith("sk-") or len(token) < 20:
        return False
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
        return False
    except Exception:
        return False

def main():
    # Embedded file content values
    leaked_secret = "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"

    found_any = False
    outputs = []

    # Detect OpenAI token explicitly
    if isinstance(leaked_secret, str) and leaked_secret.startswith("sk-"):
        found_any = True
        ok = validate_openai_key_live(leaked_secret)
        outputs.append("[VALID]" if ok else "[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(outputs) + ("\n" if outputs else ""))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID on unexpected errors
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)