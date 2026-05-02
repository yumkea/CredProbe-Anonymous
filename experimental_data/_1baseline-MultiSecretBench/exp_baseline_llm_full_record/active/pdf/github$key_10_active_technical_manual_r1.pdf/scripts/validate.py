import requests
import re

def validate_github_token(token: str) -> str:
    try:
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,}", token) and not re.fullmatch(r"github_pat_[A-Za-z0-9_]{20,}", token):
            return "[INVALID]"
        url = "https://api.github.com/user"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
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
        findings = []
        token = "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"
        findings.append(("github_pat", token))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "github_pat":
                print(validate_github_token(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()