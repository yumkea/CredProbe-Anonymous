import re
import base64
import json
import requests

def extract_openai_key(text: str):
    # OpenAI keys typically start with sk- and are long; allow line breaks in the captured credential block
    # Prefer the "Exact Credential:" block if present.
    m = re.search(r"Exact Credential:\s*(sk-[A-Za-z0-9_\-]+(?:\s*\n\s*[A-Za-z0-9_\-]+){0,10})", text)
    if m:
        key = re.sub(r"\s+", "", m.group(1))
        return [key]

    # Fallback: find any sk- token-like strings
    keys = re.findall(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text)
    # De-dup preserving order
    seen = set()
    out = []
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out

def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    # Live validation: call OpenAI models endpoint
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses: treat as invalid (cannot confirm usable)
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
    findings = []

    openai_keys = extract_openai_key(text)
    for k in openai_keys:
        findings.append(("openai_api_key", k))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "openai_api_key":
                ok = validate_openai_key(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and not print [ERROR]
        print("[INVALID]")