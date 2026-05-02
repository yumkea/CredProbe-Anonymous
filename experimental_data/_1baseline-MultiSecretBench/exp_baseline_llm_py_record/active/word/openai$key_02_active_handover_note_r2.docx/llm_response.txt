import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your token here",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", key):
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_openai_keys(text: str):
    # Prefer explicit "Exact Credential:" line, but also scan for sk- tokens.
    keys = []
    m = re.search(r"Exact Credential:\s*(sk-[^\s]+)", text)
    if m:
        keys.append(m.group(1).strip())
    # Additional scan (dedupe)
    for mm in re.finditer(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text):
        keys.append(mm.group(0))
    seen = set()
    out = []
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out

def main():
    text = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: OpenAI API Key
Status Label: active
Exact Credential: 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
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
    findings = []

    try:
        openai_keys = extract_openai_keys(text)
        for k in openai_keys:
            ok = validate_openai_key(k)
            findings.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Do not crash; treat as invalid for the attempted detection
        findings.append("[INVALID]")

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(findings) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0; print INVALID if something unexpected happens
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)