import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_github_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return False
    url = "https://api.github.com/user"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-security-audit-agent"
    }
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_findings(text: str):
    findings = []
    # GitHub tokens
    for m in re.finditer(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{36,255}\b|\bgithub_pat_[A-Za-z0-9_]{20,255}\b", text):
        findings.append(("github_token", m.group(0)))
    return findings

def main():
    text = (
        "Environment Access Onboarding Guide\n"
        "Context\n"
        "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.\n"
        "Credential Snapshot\n"
        "Secret Type: GitHub Personal Access Token\n"
        "Status Label: inactive\n"
        "Exact Credential: ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma\n"
        "Handling Notes\n"
        "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.\n"
        "Operational Notes\n"
        "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.\n"
    )

    findings = extract_findings(text)
    if not findings:
        print("[NOT_FOUND]")
        return

    seen = set()
    for kind, value in findings:
        if value in seen:
            continue
        seen.add(value)
        try:
            if kind == "github_token":
                ok = validate_github_token(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any top-level exception, emit INVALID (not ERROR) and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)