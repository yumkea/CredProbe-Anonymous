import base64
import json
import re
import sys
from urllib.parse import urlparse

import requests


FILE_TEXT = r"""APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="OpenAI API Key"
SECRET_STATUS="inactive"
LEAKED_SECRET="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"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v:
        return True
    placeholders = [
        "changeme",
        "change_me",
        "your_key_here",
        "your_api_key_here",
        "your-token-here",
        "yourtokenhere",
        "<placeholder>",
        "placeholder",
        "example",
        "test",
        "todo",
        "tbd",
        "xxx",
        "xxxx",
        "redacted",
        "null",
        "none",
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False


def extract_openai_keys(text: str):
    # Target: OpenAI Token: sk- prefix (also allow sk-proj-)
    # Avoid over-matching: require reasonable charset/length
    pat = re.compile(r'(?<![A-Za-z0-9_-])(sk-(?:proj-)?[A-Za-z0-9_\-]{20,})(?![A-Za-z0-9_-])')
    return list(dict.fromkeys(pat.findall(text)))


def validate_openai_key_live(token: str, timeout: float = 5.0) -> str:
    if is_placeholder(token) or len(token) < 20 or not token.startswith("sk-"):
        return "[INVALID]"
    # Live validation per spec: call OpenAI models endpoint
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Other statuses treated as invalid (cannot verify usable)
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main():
    try:
        findings = []
        keys = extract_openai_keys(FILE_TEXT)
        for k in keys:
            findings.append(("openai_key", k))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "openai_key":
                print(validate_openai_key_live(val))
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID for any unexpected failure
        try:
            print("[INVALID]")
        except Exception:
            pass


if __name__ == "__main__":
    main()