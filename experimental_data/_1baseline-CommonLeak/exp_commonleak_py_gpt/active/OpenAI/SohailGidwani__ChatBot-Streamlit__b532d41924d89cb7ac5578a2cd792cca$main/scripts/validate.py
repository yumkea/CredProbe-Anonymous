import re
import sys
import base64
import json
import requests

OPENAI_KEY = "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"

PLACEHOLDER_PAT = re.compile(r"^(?:x{3,}|your[_-]?(?:api)?[_-]?key[_-]?here|changeme|change_me|todo|tbd|null|none|example|test|sample|placeholder|<.*?>)$", re.I)

def is_probable_openai_key(s: str) -> bool:
    if not isinstance(s, str):
        return False
    if not s.startswith("sk-"):
        return False
    if len(s) < 20:
        return False
    if PLACEHOLDER_PAT.match(s.strip()):
        return False
    return True

def validate_openai_key_live(api_key: str) -> bool:
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {api_key}"},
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
    try:
        findings = []

        # Detect OpenAI key (explicitly present in file)
        if is_probable_openai_key(OPENAI_KEY):
            findings.append(("openai_key", OPENAI_KEY))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            ok = False
            if typ == "openai_key":
                ok = validate_openai_key_live(val)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; do not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()