import re
import sys
import json
import base64
import requests

OPENAI_KEY = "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"

PLACEHOLDER_PAT = re.compile(
    r"^(?:x{3,}|your[_-]?(?:api)?key(?:[_-]?here)?|changeme|change[_-]?me|todo|tbd|null|none|example|test|placeholder|<.*?>)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    ss = s.strip().strip('"').strip("'").strip()
    if not ss:
        return True
    return bool(PLACEHOLDER_PAT.match(ss))

def validate_openai_key_live(key: str) -> bool:
    if not isinstance(key, str):
        return False
    k = key.strip()
    if is_placeholder(k):
        return False
    if not (k.startswith("sk-") and len(k) >= 20):
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {k}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # For other statuses (rate limit, server error), treat as invalid for audit determinism
        return False
    except Exception:
        return False

def main():
    try:
        findings = []
        # Detect OpenAI tokens with sk- prefix in provided content (hardcoded value extracted)
        if OPENAI_KEY and OPENAI_KEY.startswith("sk-"):
            findings.append(("openai_key", OPENAI_KEY))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            ok = False
            if kind == "openai_key":
                ok = validate_openai_key_live(val)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; on error mark detected items as invalid; if none, NOT_FOUND
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()