import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

try:
    import requests
except Exception:
    requests = None

FILE_TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Hugging Face API Token here so we can
verify the integration:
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
Mina
M
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-token-here", "your_api_key_here",
    "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
    "redacted", "dummy"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if all(c == "x" for c in v) and len(v) >= 3:
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_hf_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token):
        return False
    if requests is None:
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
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
    results = []

    # HuggingFace tokens
    for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,200}\b", FILE_TEXT):
        tok = m.group(0)
        results.append("[VALID]" if validate_hf_token(tok) else "[INVALID]")

    if not results:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(results) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; conservative invalid if anything unexpected happens during processing.
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)