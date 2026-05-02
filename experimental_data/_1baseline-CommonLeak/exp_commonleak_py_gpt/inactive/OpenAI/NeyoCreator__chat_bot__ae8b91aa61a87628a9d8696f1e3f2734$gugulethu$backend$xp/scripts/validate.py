import re
import sys
import json
import base64
import requests

OPENAI_KEY = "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"

PLACEHOLDER_PAT = re.compile(r"^(?:x+|changeme|change_me|your[_-]?key[_-]?here|your[_-]?token[_-]?here|todo|tbd|example|test|placeholder|null|none|dummy)$", re.I)

def is_placeholder(v: str) -> bool:
    vv = (v or "").strip().strip('"').strip("'")
    if not vv:
        return True
    if PLACEHOLDER_PAT.match(vv):
        return True
    if vv.lower() in {"<placeholder>", "<your_api_key>", "<token>", "<key>"}:
        return True
    return False

def validate_openai_key_live(key: str) -> bool:
    if not isinstance(key, str):
        return False
    k = key.strip()
    if is_placeholder(k):
        return False
    if not k.startswith("sk-"):
        return False
    # Conservative format sanity check: length and charset
    if len(k) < 20 or len(k) > 300:
        return False
    if not re.match(r"^sk-[A-Za-z0-9_\-\.]+$", k):
        return False

    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {k}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
    except Exception:
        return False

    if r.status_code == 200:
        return True
    if r.status_code in (401, 403):
        return False
    # For other statuses (rate limit, etc.), treat as invalid per strict policy
    return False

def main():
    found = []
    if isinstance(OPENAI_KEY, str) and OPENAI_KEY.strip():
        found.append(("openai_key", OPENAI_KEY))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for _, val in found:
        try:
            ok = validate_openai_key_live(val)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline determines [ERROR] on non-zero exit
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)