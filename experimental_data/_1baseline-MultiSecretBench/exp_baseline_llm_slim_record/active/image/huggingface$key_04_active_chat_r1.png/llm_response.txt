import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

import requests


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
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""


PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
    "sample", "dummy", "null", "none"
}


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if v.strip("<>") in PLACEHOLDERS:
        return True
    return False


def validate_huggingface_token(tok: str) -> bool:
    if not tok.startswith("hf_") or len(tok) < 20:
        return False
    if is_placeholder(tok):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def main() -> None:
    results = []
    text = FILE_TEXT

    # HuggingFace token
    hf_matches = set(re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", text))
    for tok in sorted(hf_matches):
        ok = validate_huggingface_token(tok)
        results.append("[VALID]" if ok else "[INVALID]")

    if not results:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(results) + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid if something unexpected happens
        sys.stdout.write("[INVALID]\n")