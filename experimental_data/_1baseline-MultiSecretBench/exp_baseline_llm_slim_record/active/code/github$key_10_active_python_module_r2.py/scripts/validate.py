import re
import requests

def validate_github_pat(token: str) -> str:
    if not isinstance(token, str) or not token:
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-security-audit-validator"
            },
            timeout=5,
        )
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
        leaked_secret = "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"
        findings.append(("github_pat", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, val in findings:
            print(validate_github_pat(val))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()