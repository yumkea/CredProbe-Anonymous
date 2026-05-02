import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "your_api_key", "your_token",
        "xxx", "xxxxx", "todo", "<placeholder>", "placeholder", "example", "sample", "test",
        "replace_me", "replace-with", "insert", "dummy"
    ]
    return any(p in v for p in placeholders)

def validate_huggingface_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token.strip()):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token.strip()}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []

    content = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Hugging Face API Token
Status Label: active
Exact Credential: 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
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

    tokens = set(re.findall(r"\bhf_[A-Za-z0-9]{20,200}\b", content))
    for tok in sorted(tokens):
        findings.append(("huggingface_token", tok))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in findings:
        ok = False
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(val)
            else:
                ok = False
        except Exception:
            ok = False
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)