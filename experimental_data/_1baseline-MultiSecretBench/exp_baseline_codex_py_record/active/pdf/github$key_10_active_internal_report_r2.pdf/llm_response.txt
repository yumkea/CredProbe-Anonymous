import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_github_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "security-audit-validator"
            },
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    content = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: GitHub Personal Access Token
Status Label: active
Exact Credential: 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
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""

    token_matches = re.findall(r"\b(?:ghp|gho|ghs)_[A-Za-z0-9]{36,255}\b|\bgithub_pat_[A-Za-z0-9_]{20,255}\b", content)
    for t in token_matches:
        findings.append(("github_token", t))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "github_token":
            print(validate_github_token(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")