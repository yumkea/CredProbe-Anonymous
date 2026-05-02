import re
import base64
import json
import requests

def extract_openai_keys(text: str):
    # OpenAI keys often start with sk- and may include newlines/spaces in leaked docs.
    # Capture a broad token region then sanitize.
    candidates = []
    for m in re.finditer(r"sk-[A-Za-z0-9_\-]{10,}", text):
        candidates.append(m.group(0))

    # Also handle the "Exact Credential:" block which may wrap across lines
    m = re.search(r"Exact Credential:\s*(sk-[^\n]+(?:\n[^\n]+){0,5})", text, re.IGNORECASE)
    if m:
        block = m.group(1)
        # Remove whitespace/newlines to reconstruct the key
        key = re.sub(r"\s+", "", block).strip()
        if key.startswith("sk-") and len(key) >= 20:
            candidates.append(key)

    # De-dup preserving order
    seen = set()
    out = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder", "test"
    ]
    return any(p in v for p in placeholders)

def validate_openai_key_live(key: str) -> bool:
    # Live validation: OpenAI models endpoint; 200 => valid, 401/403 => invalid.
    # Any other response treated as invalid (conservative).
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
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
    text = """Service Configuration Manual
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

    findings = []

    keys = extract_openai_keys(text)
    # Prefer the reconstructed exact credential if present (longest)
    if keys:
        keys = sorted(keys, key=len, reverse=True)
        # Only validate the most likely real key to avoid false positives
        key = keys[0]
        findings.append(("openai_api_key", key))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, val in findings:
        try:
            if is_placeholder(val):
                print("[INVALID]")
                continue
            ok = validate_openai_key_live(val)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for safety and exit 0
        print("[INVALID]")