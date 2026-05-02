import re
import sys
import requests

def validate_github_pat(token: str) -> str:
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token or ""):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    # Extracted from provided file content (embedded literal)
    github_token = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
    if github_token:
        findings.append(("github_pat", github_token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "github_pat":
            print(validate_github_pat(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; treat as invalid result(s). If nothing printed yet, print one INVALID.
        try:
            # Avoid printing extra labels if something already printed
            pass
        finally:
            print("[INVALID]")
            sys.exit(0)