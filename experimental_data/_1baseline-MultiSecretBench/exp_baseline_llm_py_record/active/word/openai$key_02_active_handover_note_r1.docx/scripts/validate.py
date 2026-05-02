import re
import base64
import json
import requests

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "placeholder", "<placeholder>", "todo", "tbd", "xxx", "example", "test", "dummy",
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 64:
            return True
    return False

def validate_openai_key(key: str) -> str:
    try:
        if is_placeholder(key):
            return "[INVALID]"
        if not key.startswith("sk-") or len(key) < 20:
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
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
        found = []

        m = re.search(r'Exact Credential:\s*(sk-[A-Za-z0-9_\-]+)', text)
        if m:
            found.append(("openai", m.group(1).strip()))
        else:
            # fallback: any sk- token present
            ms = re.findall(r'\bsk-[A-Za-z0-9_\-]{20,}\b', text)
            for t in ms:
                found.append(("openai", t.strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "openai":
                print(validate_openai_key(val))
            else:
                print("[INVALID]")
    except Exception:
        # Must not output [ERROR]; ensure exit code 0
        print("[INVALID]")

if __name__ == "__main__":
    main()