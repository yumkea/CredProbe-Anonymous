import re
import sys
import base64
import json
import requests

OPENAI_KEY = "sk-proj-URJNlnxXyXbA_OZGF-50wycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B"

PLACEHOLDER_RE = re.compile(r"^(?:x{3,}|your[_-]?key[_-]?here|changeme|todo|placeholder|example|test|null|none|nil)$", re.I)

def is_placeholder(s: str) -> bool:
    s2 = (s or "").strip().strip('"').strip("'")
    return bool(PLACEHOLDER_RE.match(s2))

def validate_openai_key(key: str) -> str:
    try:
        k = (key or "").strip()
        if not k.startswith("sk-") or len(k) < 20 or is_placeholder(k):
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {k}"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        findings = []

        # Detect OpenAI key from provided content (hardcoded)
        if OPENAI_KEY and OPENAI_KEY.startswith("sk-"):
            findings.append(("openai_api_key", OPENAI_KEY))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in findings:
            if kind == "openai_api_key":
                sys.stdout.write(validate_openai_key(value) + "\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; ensure exit code 0
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()