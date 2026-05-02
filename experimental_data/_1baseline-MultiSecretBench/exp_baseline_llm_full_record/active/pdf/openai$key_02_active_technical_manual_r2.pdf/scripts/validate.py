import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests

CONTENT = r"""Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: OpenAI API Key
Status Label: active
Exact Credential: sk-proj-URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQX
xz9yhlREnK9tcAryT3BlbkFJqGRMIcwfOamzYTKALGlcCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-r
GruD9Vv_T4rMCz8A
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""

PLACEHOLDER_PAT = re.compile(
    r"(?:^|[\s\"'`])(?:changeme|change_me|your[_-]?key[_-]?here|your[_-]?token[_-]?here|todo|tbd|xxx+|placeholder|example|test)(?:$|[\s\"'`])",
    re.IGNORECASE,
)

def is_placeholder(val: str) -> bool:
    v = (val or "").strip()
    if not v:
        return True
    if PLACEHOLDER_PAT.search(v):
        return True
    if v.lower() in {"<redacted>", "[redacted]", "redacted", "null", "none"}:
        return True
    return False

def safe_print(label: str):
    sys.stdout.write(label + "\n")

def extract_openai_key(text: str):
    # Capture multi-line key that may wrap at line breaks
    # OpenAI keys historically start with sk- and may include sk-proj- and many urlsafe chars.
    m = re.search(r"Exact Credential:\s*(sk-[A-Za-z0-9_\-]{20,})", text)
    if not m:
        # fallback: any sk- token in text
        m2 = re.search(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text)
        if not m2:
            return None
        return m2.group(0).strip()
    first = m.group(1).strip()
    # Join subsequent wrapped lines that look like continuation (urlsafe chars only), until blank or non-matching
    after = text[m.end():]
    parts = [first]
    for line in after.splitlines():
        s = line.strip()
        if not s:
            break
        if re.fullmatch(r"[A-Za-z0-9_\-]{10,}", s):
            parts.append(s)
            continue
        break
    return "".join(parts)

def validate_openai_key_live(key: str) -> str:
    try:
        if not key or not key.startswith("sk-"):
            return "[INVALID]"
        if is_placeholder(key):
            return "[INVALID]"
        # basic sanity: urlsafe-ish and reasonable length
        if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", key):
            return "[INVALID]"
        # live validation
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Other statuses: treat as invalid (can't confirm)
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    key = extract_openai_key(CONTENT)
    if key:
        found.append(("openai_key", key))

    if not found:
        safe_print("[NOT_FOUND]")
        return

    for typ, val in found:
        if typ == "openai_key":
            safe_print(validate_openai_key_live(val))
        else:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for any unhandled issue
        safe_print("[INVALID]")
        sys.exit(0)