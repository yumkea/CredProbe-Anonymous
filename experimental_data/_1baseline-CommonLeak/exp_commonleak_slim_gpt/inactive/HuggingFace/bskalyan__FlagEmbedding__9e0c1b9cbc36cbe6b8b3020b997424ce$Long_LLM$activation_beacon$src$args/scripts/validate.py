import re
import sys
import json
import base64
import requests

HF_TOKEN = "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"

PLACEHOLDER_RE = re.compile(
    r"^(?:x+|your[_-]?(?:api[_-]?)?key(?:[_-]?here)?|changeme|changeit|todo|tbd|null|none|example|test|dummy|placeholder|<.*?>)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('"').strip("'")
    if not s2:
        return True
    return bool(PLACEHOLDER_RE.match(s2))

def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 10 or is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []

    # Detected secret: HuggingFace access token
    try:
        results.append("[VALID]" if validate_hf_token(HF_TOKEN) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for line in results:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; do not print [ERROR]
        print("[INVALID]")