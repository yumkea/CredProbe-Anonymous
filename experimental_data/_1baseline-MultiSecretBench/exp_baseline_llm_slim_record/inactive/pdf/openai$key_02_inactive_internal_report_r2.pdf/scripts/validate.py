import re
import base64
import json
import requests

def extract_openai_keys(text):
    # OpenAI keys can include hyphen/underscore and may wrap across lines in leaked text.
    # Capture long sk-... sequences possibly with newlines/spaces, then normalize.
    candidates = []
    for m in re.finditer(r"sk-[A-Za-z0-9_\-]{10,}(?:[\s\r\n]+[A-Za-z0-9_\-]{10,})*", text):
        raw = m.group(0)
        norm = re.sub(r"[\s\r\n]+", "", raw)
        # avoid overly short false positives
        if len(norm) >= 30:
            candidates.append(norm)
    # de-duplicate preserving order
    seen = set()
    out = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out

def validate_openai_key_live(key):
    # Placeholder check
    low = key.lower()
    if any(p in low for p in ["your_", "changeme", "replace", "example", "test", "todo", "<", "xxx"]):
        return False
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
        # Other statuses: treat as invalid to avoid claiming validity without confirmation
        return False
    except Exception:
        return False

def main():
    text = """Internal Incident Review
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
    found_any = False

    keys = extract_openai_keys(text)
    if keys:
        found_any = True
        for k in keys:
            ok = validate_openai_key_live(k)
            print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID as per requirements
        print("[INVALID]")