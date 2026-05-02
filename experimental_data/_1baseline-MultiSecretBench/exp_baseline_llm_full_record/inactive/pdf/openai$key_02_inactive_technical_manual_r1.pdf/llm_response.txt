import base64
import json
import re
import sys
from typing import List, Tuple

import requests


def normalize_openai_key(text: str) -> str:
    lines = [ln.strip() for ln in text.splitlines()]
    collecting = False
    buf = []
    for ln in lines:
        if re.search(r'^\s*Exact Credential\s*:\s*', ln, re.IGNORECASE):
            collecting = True
            part = re.sub(r'^\s*Exact Credential\s*:\s*', '', ln, flags=re.IGNORECASE).strip()
            if part:
                buf.append(part)
            continue
        if collecting:
            if re.match(r'^\s*(Handling Notes|Operational Notes|Status Label|Secret Type)\s*', ln, re.IGNORECASE):
                break
            if ln:
                buf.append(ln)
    candidate = "".join(buf).strip()
    candidate = re.sub(r'\s+', '', candidate)
    return candidate


def looks_like_openai_key(k: str) -> bool:
    if not k or not k.startswith("sk-"):
        return False
    if len(k) < 20:
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{10,}", k):
        return False
    return True


def validate_openai_key_live(k: str, timeout: float = 5.0) -> str:
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main() -> None:
    file_text = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: OpenAI API Key
Status Label: inactive
Exact Credential: sk-proj-URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQX
xz9yhlREnK9tcAryT3BlbkFJqGRMIcwfOamzYTKALGlcCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-r
GruD9Vv_T4rMCz8B
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""

    outputs: List[str] = []

    key = normalize_openai_key(file_text)
    if looks_like_openai_key(key):
        outputs.append(validate_openai_key_live(key))

    if not outputs:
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
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)