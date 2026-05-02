import re
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxxxxxxx", "xxxx", "<placeholder>",
        "placeholder", "redacted", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{4,}", v):
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    if is_placeholder(key):
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", key):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_openai_keys(text: str):
    # Allow multiline token; join contiguous non-whitespace that looks like token parts.
    candidates = set()
    # Find sk- then consume allowed chars and whitespace/newlines; later strip whitespace.
    for m in re.finditer(r"sk-[A-Za-z0-9_\-\s]{20,}", text):
        raw = m.group(0)
        key = re.sub(r"\s+", "", raw)
        if re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", key):
            candidates.add(key)
    return sorted(candidates)

def main():
    file_text = """Service Configuration Manual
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
    found_any = False

    openai_keys = extract_openai_keys(file_text)
    for k in openai_keys:
        found_any = True
        try:
            print("[VALID]" if validate_openai_key(k) else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding state. If nothing found, still output NOT_FOUND.
        print("[NOT_FOUND]")