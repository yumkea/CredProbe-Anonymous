import base64
import json
import re
import sys
import requests

def validate_openai_key(api_key: str) -> bool:
    try:
        if not isinstance(api_key, str) or not api_key.startswith("sk-") or len(api_key) < 20:
            return False
        if re.search(r"\b(your[_-]?api[_-]?key|changeme|todo|example|test|xxx|placeholder)\b", api_key, re.I):
            return False
        headers = {"Authorization": f"Bearer {api_key}"}
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []

    # Extracted from file content
    openai_api_key = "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"

    # Validate detected secret(s)
    results.append("[VALID]" if validate_openai_key(openai_api_key) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for line in results:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID on unexpected errors
        print("[INVALID]")
        sys.exit(0)