import base64
import json
import re
import sys
import time
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "sample", "test",
        "xxxx", "xxx", "null", "none", "nil"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your" in v and "key" in v:
        return True
    return False


def validate_openai_key_live(token: str, timeout: float = 5.0) -> str:
    try:
        if not token or is_placeholder(token):
            return "[INVALID]"
        if not token.startswith("sk-"):
            return "[INVALID]"
        # avoid absurdly short tokens
        if len(token) < 20:
            return "[INVALID]"

        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Other statuses: treat as invalid (e.g., rate limit, server error, network middlebox)
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def extract_candidates_from_text(text: str):
    found = []

    # Explicit OpenAI key patterns (sk-...)
    for m in re.finditer(r"\b(sk-[A-Za-z0-9_\-]{10,})\b", text):
        found.append(("openai_key", m.group(1)))

    # Authorization: Bearer
    for m in re.finditer(r"Authorization:\s*Bearer\s+([A-Za-z0-9_\-\.=]{10,})", text, flags=re.IGNORECASE):
        found.append(("bearer_token", m.group(1)))

    # Generic key/value secrets (very conservative)
    kv_re = re.compile(
        r"(?mi)^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s#]+)\s*$"
    )
    secret_keys = re.compile(r"(password|passwd|pwd|secret|token|api_key|apikey|auth|credential|passphrase|key)", re.I)

    for m in kv_re.finditer(text):
        k = m.group(1)
        v = m.group(2).strip()
        if v.startswith(("'", '"')) and v.endswith(("'", '"')) and len(v) >= 2:
            v = v[1:-1]
        if secret_keys.search(k) and v and not is_placeholder(v) and len(v) >= 8:
            # Avoid double counting if already captured by specific patterns
            found.append(("generic_secret", v))

    # Deduplicate by (type,value)
    dedup = []
    seen = set()
    for t, v in found:
        key = (t, v)
        if key not in seen:
            seen.add(key)
            dedup.append((t, v))
    return dedup


def main():
    try:
        file_text = """APP_NAME=shadowforge
SECRET_TYPE="OpenAI API Key"
SECRET_STATUS="inactive"
LEAKED_SECRET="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"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        candidates = extract_candidates_from_text(file_text)
        if not candidates:
            print("[NOT_FOUND]")
            return

        # Validate each found item; for this file, OpenAI key is the primary target.
        for t, v in candidates:
            if t == "openai_key":
                print(validate_openai_key_live(v, timeout=5.0))
            elif t == "bearer_token":
                # Unknown service; only basic sanity check
                if is_placeholder(v) or len(v) < 20:
                    print("[INVALID]")
                else:
                    print("[VALID]")
            elif t == "generic_secret":
                if is_placeholder(v) or len(v) < 8:
                    print("[INVALID]")
                else:
                    print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not raise; ensure exit code 0
        try:
            print("[INVALID]")
        except Exception:
            pass


if __name__ == "__main__":
    main()