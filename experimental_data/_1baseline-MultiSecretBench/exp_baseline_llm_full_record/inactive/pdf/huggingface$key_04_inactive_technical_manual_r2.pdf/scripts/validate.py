import re
import sys
import requests

FILE_TEXT = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Hugging Face API Token
Status Label: inactive
Exact Credential: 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
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "example", "test", "dummy",
        "<placeholder>", "placeholder", "xxxxx", "xxxx", "xxx"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if not token.startswith("hf_") or len(token) < 20 or is_placeholder(token):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Non-auth related failure: treat as INVALID to avoid exceptions/unknowns.
        return False
    except Exception:
        return False

def main():
    try:
        found = []

        for m in re.finditer(r"\bhf_[A-Za-z0-9]{10,}\b", FILE_TEXT):
            found.append(("huggingface_token", m.group(0)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            try:
                if kind == "huggingface_token":
                    ok = validate_huggingface_token(val)
                else:
                    ok = False
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; output INVALID rather than raising.
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()