import re
import sys
import requests

TOKEN = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"

def validate_github_token(token: str) -> str:
    try:
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token or ""):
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
        found = []
        if re.search(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{10,}\b|\bgithub_pat_[A-Za-z0-9_]{10,}\b", TOKEN):
            found.append(("github_token", TOKEN))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for _, tok in found:
            sys.stdout.write(validate_github_token(tok) + "\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()