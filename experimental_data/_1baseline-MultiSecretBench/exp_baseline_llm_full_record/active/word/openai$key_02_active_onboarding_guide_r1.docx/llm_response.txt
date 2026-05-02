import re
import sys
import base64
import json
import requests

def validate_openai_key(token: str) -> str:
    # Basic format sanity
    if not isinstance(token, str) or not token.startswith("sk-") or len(token) < 20:
        return "[INVALID]"
    low = token.lower()
    if any(p in low for p in ["your_", "changeme", "todo", "example", "test", "xxx", "<placeholder>", "placeholder"]):
        return "[INVALID]"

    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        # Other statuses: treat as invalid (cannot verify usability)
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    # Embedded extracted secret from provided file content
    openai_key = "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"

    found_any = False
    outputs = []

    if openai_key and openai_key.startswith("sk-"):
        found_any = True
        outputs.append(validate_openai_key(openai_key))

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID on any unexpected error
        print("[INVALID]")
        sys.exit(0)