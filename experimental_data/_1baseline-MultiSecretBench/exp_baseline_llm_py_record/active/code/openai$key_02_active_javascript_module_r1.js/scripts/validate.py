import requests
import re
import sys

def validate_openai_key(key: str) -> str:
    try:
        if not key or not isinstance(key, str):
            return "[INVALID]"
        if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", key):
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        r = requests.get(url, headers={"Authorization": f"Bearer {key}"}, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    outputs = []
    leaked_secret = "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"
    outputs.append(validate_openai_key(leaked_secret))

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")