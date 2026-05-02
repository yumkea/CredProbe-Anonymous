import base64
import json
import re
import sys
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "<placeholder>", "placeholder",
        "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    return False


def validate_openai_key(key: str) -> str:
    k = key.strip()
    if is_placeholder(k) or len(k) < 20:
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def extract_openai_keys(text: str):
    # OpenAI keys: sk-... may contain letters/digits/_- ; may be split across lines.
    # Join lines to recover wrapped tokens.
    compact = re.sub(r"[ \t\r\n]+", "", text)
    keys = set()

    # Prefer 'sk-' and 'sk-proj-' patterns; capture a reasonable length.
    for m in re.finditer(r"sk-(?:proj-)?[A-Za-z0-9_\-]{20,400}", compact):
        keys.add(m.group(0))

    # Also scan original with whitespace-tolerant capture after 'sk-' across lines
    for m in re.finditer(r"sk-(?:proj-)?(?:[A-Za-z0-9_\-]+(?:\s*[A-Za-z0-9_\-]+){1,20})", text):
        raw = re.sub(r"\s+", "", m.group(0))
        if re.fullmatch(r"sk-(?:proj-)?[A-Za-z0-9_\-]{20,400}", raw or ""):
            keys.add(raw)

    return list(keys)


def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this OpenAI API Key matches the runbook exactly: sk-proj-
URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlREnK9tcAryT3BIbkFJqGRMlcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    found_any = False
    outputs = []

    openai_keys = extract_openai_keys(text)
    for k in openai_keys:
        found_any = True
        outputs.append(validate_openai_key(k))

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            line = "[INVALID]"
        print(line)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected runtime issues.
        print("[INVALID]")
        sys.exit(0)