import re
import sys
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "placeholder", "<placeholder>", "todo", "xxx", "example", "test", "dummy", "sample",
    ]
    if s in placeholders:
        return True
    if "your_" in s and ("key" in s or "token" in s or "secret" in s or "password" in s):
        return True
    return False

def detect_secrets(text: str):
    found = []

    # OpenAI API key (sk-...)
    for m in re.finditer(r"(?<![A-Za-z0-9_-])(sk-[A-Za-z0-9_-]{20,})(?![A-Za-z0-9_-])", text):
        found.append(("openai", m.group(1)))

    return found

def validate_openai_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-") or len(key) < 24:
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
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
    try:
        file_text = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenAI API Key'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = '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'


def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }


def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)


if __name__ == "__main__":
    main()
"""
        found = detect_secrets(file_text)

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            ok = False
            try:
                if typ == "openai":
                    ok = validate_openai_key(val)
                else:
                    ok = False
            except Exception:
                ok = False

            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()