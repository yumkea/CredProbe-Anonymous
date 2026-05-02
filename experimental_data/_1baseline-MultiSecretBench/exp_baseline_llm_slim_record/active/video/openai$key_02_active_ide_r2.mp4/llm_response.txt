import re
import sys
import json
import base64
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "change_me",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "sample", "test",
        "dummy", "redacted", "replace_me", "insert_key_here"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace_", "insert_", "change", "todo", "placeholder", "example", "sample"]):
        if len(v) <= 64:
            return True
    return False

def validate_openai_key_live(token: str) -> bool:
    # Live validation: OpenAI models endpoint
    # 200 => valid; 401/403 => invalid; other responses => invalid (conservative)
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def detect_secrets(text: str):
    findings = []

    # OpenAI API keys: sk-... (include sk-proj-)
    for m in re.finditer(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text):
        findings.append(("openai_key", m.group(0)))

    return findings

def main():
    file_text = r"""import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'OpenAI API Key'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'sk-proj-UJRJNLnxXYxBA_0ZGF-50wycSYNsD_oQRqiWgD0-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCcQdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A'

def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }

def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)

if __name__ == "__main__":
    main()
"""

    findings = detect_secrets(file_text)

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if is_placeholder(value):
                print("[INVALID]")
                continue

            if kind == "openai_key":
                ok = validate_openai_key_live(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; avoid printing [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)