import base64
import re
import sys

import requests


FILE_TEXT = r"""import logging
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


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme",
        "change_me",
        "your_key_here",
        "your-api-key",
        "your_api_key",
        "yourtoken",
        "your_token",
        "todo",
        "tbd",
        "example",
        "sample",
        "<placeholder>",
        "placeholder",
        "xxx",
        "xxxx",
        "test",
        "dummy",
        "null",
        "none",
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<your", "insert_", "replace_", "enter_", "put_"]):
        return True
    return False


def extract_openai_keys(text: str):
    # Capture likely OpenAI keys, including sk-proj-*
    pattern = re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_\-]{20,}\b")
    keys = []
    for m in pattern.finditer(text):
        k = m.group(0)
        if k not in keys:
            keys.append(k)
    return keys


def validate_openai_key_live(key: str) -> bool:
    if is_placeholder(key) or len(key) < 20 or not key.startswith("sk-"):
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses treated as invalid (can't verify usable)
        return False
    except Exception:
        return False


def main():
    outputs = []
    try:
        openai_keys = extract_openai_keys(FILE_TEXT)
        for k in openai_keys:
            outputs.append("[VALID]" if validate_openai_key_live(k) else "[INVALID]")

        if not outputs:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(outputs) + "\n")
    except Exception:
        # Must not crash; no [ERROR] output allowed.
        sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    main()