import re
import sys
import requests

def validate_github_pat(token: str) -> str:
    if not isinstance(token, str) or not token:
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}", token):
        return "[INVALID]"
    if re.search(r"(your[_-]?token|your[_-]?key|changeme|replace|example|test|todo|placeholder|xxxxx|xxxx|^x+$)", token, re.I):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=5,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        findings = []
        github_token = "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"
        findings.append(("github_pat", github_token))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "github_pat":
                print(validate_github_pat(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)