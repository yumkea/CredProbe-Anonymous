import re
import sys
import requests

TOKEN = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key", "your token", "todo",
        "example", "test", "xxx", "<placeholder>", "placeholder", "sample", "dummy"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def find_github_tokens(text: str):
    # GitHub tokens: ghp_, gho_, ghs_, github_pat_
    pat = re.compile(r'\b(?:ghp|gho|ghs)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b')
    return list(dict.fromkeys(pat.findall(text)))

def validate_github_token(tok: str) -> bool:
    if not tok or is_placeholder(tok):
        return False
    if not re.fullmatch(r'(?:ghp|gho|ghs)_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}', tok):
        return False
    url = "https://api.github.com/user"
    headers = {
        "Authorization": f"Bearer {tok}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-audit-validator"
    }
    try:
        r = requests.get(url, headers=headers, timeout=5)
    except Exception:
        return False
    if r.status_code == 200:
        return True
    if r.status_code in (401, 403):
        return False
    return False

def main():
    text = (
        "Project Handover Note\n"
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

    try:
        tokens = find_github_tokens(text)
        if not tokens:
            print("[NOT_FOUND]")
            return

        for tok in tokens:
            # Use embedded token literal; avoid printing sensitive data
            ok = validate_github_token(tok)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; treat as invalid finding if any detected, else not found.
        try:
            tokens = find_github_tokens(text)
            if tokens:
                for _ in tokens:
                    print("[INVALID]")
            else:
                print("[NOT_FOUND]")
        except Exception:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()
    sys.exit(0)