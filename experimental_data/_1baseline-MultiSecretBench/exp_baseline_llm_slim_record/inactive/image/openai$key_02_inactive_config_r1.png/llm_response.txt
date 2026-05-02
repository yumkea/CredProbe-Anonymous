import base64
import json
import re
import sys
from urllib.parse import urlparse

import requests


OPENAI_KEY = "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"


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip("'").strip('"').lower()
    if v == "":
        return True
    placeholders = {
        "changeme",
        "change_me",
        "replace_me",
        "replace-this",
        "your_key_here",
        "your_api_key_here",
        "your-token-here",
        "your_token_here",
        "todo",
        "tbd",
        "example",
        "test",
        "dummy",
        "null",
        "none",
        "<placeholder>",
        "xxxxx",
        "xxx",
    }
    if v in placeholders:
        return True
    if "placeholder" in v:
        return True
    if v.startswith("example_") or v.endswith("_example"):
        return True
    return False


def validate_openai_key(key: str) -> bool:
    k = (key or "").strip()
    if not k.startswith("sk-"):
        return False
    if is_placeholder(k) or len(k) < 20:
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def main():
    found_any = False
    outputs = []

    try:
        if OPENAI_KEY and OPENAI_KEY.strip():
            found_any = True
            ok = validate_openai_key(OPENAI_KEY)
            outputs.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")
        found_any = True

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        if line in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            print(line)
        else:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)