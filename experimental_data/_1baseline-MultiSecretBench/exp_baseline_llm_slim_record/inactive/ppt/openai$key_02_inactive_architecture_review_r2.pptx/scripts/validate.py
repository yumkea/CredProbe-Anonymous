import re
import sys
import base64
import json
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "your token here", "todo", "tbd", "example", "sample", "test", "xxx",
        "<placeholder>", "placeholder", "redacted", "replace_me", "replace-me",
        "enter_key", "enter-key", "insert_key", "insert-key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False


def validate_openai_key(token: str, timeout: float = 5.0) -> bool:
    if not token.startswith("sk-") or len(token) < 20:
        return False
    if is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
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
    found = []

    content = r"""Architecture Review
Project: ShadowForge
Secret Type: OpenAI API Key
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    # Detect OpenAI tokens (sk-...)
    openai_candidates = set(re.findall(r"\bsk-[A-Za-z0-9_\-]{20,}\b", content))
    for tok in openai_candidates:
        found.append(("openai", tok))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    # For each found item, validate and print label
    for typ, val in found:
        try:
            if typ == "openai":
                ok = validate_openai_key(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for runtime issues
        sys.stdout.write("[INVALID]\n")