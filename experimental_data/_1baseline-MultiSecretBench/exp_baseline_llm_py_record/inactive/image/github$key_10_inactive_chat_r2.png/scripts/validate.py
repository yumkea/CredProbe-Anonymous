import re
import sys
import base64
import json
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "example", "test",
        "<placeholder>", "placeholder", "redacted", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your key", "your token", "insert key", "insert token"]):
        return True
    return False

def validate_github_token(token: str, timeout: float = 5.0) -> bool:
    # Live validation per requirement
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-audit-validator"
    }
    r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
    if r.status_code == 200:
        return True
    if r.status_code in (401, 403):
        return False
    # Other statuses treated as invalid (service issue or rate limit cannot confirm validity)
    return False

def main():
    try:
        findings = []

        # Extracted from provided file content
        github_pat = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"

        # Detection: GitHub token prefixes
        if github_pat.startswith(("ghp_", "gho_", "ghs_", "github_pat_")) and len(github_pat) >= 20:
            findings.append(("github_token", github_pat))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            try:
                if kind == "github_token":
                    if is_placeholder(value):
                        print("[INVALID]")
                    else:
                        ok = validate_github_token(value)
                        print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        # Must not crash; print INVALID (pipeline uses [ERROR] only on non-zero exit)
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)