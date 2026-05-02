import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "null", "none"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_hf_token(token):
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return False
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []
    content = """Project Handover Note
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
    hf_tokens = re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", content)
    for t in hf_tokens:
        findings.append(("hf_token", t))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "hf_token":
            print("[VALID]" if validate_hf_token(value) else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")