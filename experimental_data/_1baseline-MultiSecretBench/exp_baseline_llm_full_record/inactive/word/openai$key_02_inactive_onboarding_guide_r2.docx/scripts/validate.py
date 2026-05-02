import re
import json
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('\'"').lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "xxx", "xxxx"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 40:
            return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-") or len(key) < 20:
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def detect_secrets(text: str):
    findings = []

    # OpenAI API key
    for m in re.finditer(r'\bsk-[A-Za-z0-9_\-]{20,}\b', text):
        findings.append(("openai_api_key", m.group(0)))

    return findings

def main():
    try:
        content = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: OpenAI API Key
Status Label: inactive
Exact Credential: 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
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        findings = detect_secrets(content)

        if not findings:
            print("[NOT_FOUND]")
            return

        printed = 0
        seen = set()
        for typ, val in findings:
            if (typ, val) in seen:
                continue
            seen.add((typ, val))

            ok = False
            try:
                if typ == "openai_api_key":
                    ok = validate_openai_key(val)
                else:
                    ok = False
            except Exception:
                ok = False

            print("[VALID]" if ok else "[INVALID]")
            printed += 1

        if printed == 0:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; print INVALID for safety
        print("[INVALID]")

if __name__ == "__main__":
    main()