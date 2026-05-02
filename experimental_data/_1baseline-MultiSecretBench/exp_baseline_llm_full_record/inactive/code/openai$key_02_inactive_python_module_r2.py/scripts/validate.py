import re
import sys
import requests

FILE_TEXT = r"""import logging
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

OPENAI_KEY = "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"


def has_openai_key_in_text(text: str) -> bool:
    return bool(re.search(r"\bsk-(?:proj-)?[A-Za-z0-9_\-]{20,}\b", text))


def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "placeholder", "<placeholder>", "todo", "example", "sample", "test", "xxx", "redacted"
    ]
    if t in placeholders:
        return True
    if any(p in t for p in ["your_key", "your token", "insert", "replace_me"]):
        return True
    return False


def validate_openai_key_live(key: str) -> str:
    try:
        if not key or is_placeholder(key):
            return "[INVALID]"
        if not re.fullmatch(r"sk-(?:proj-)?[A-Za-z0-9_\-]{20,}", key):
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main() -> None:
    try:
        found_any = False
        outputs = []

        if has_openai_key_in_text(FILE_TEXT):
            found_any = True
            outputs.append(validate_openai_key_live(OPENAI_KEY))

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for line in outputs:
            sys.stdout.write(line + "\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    main()