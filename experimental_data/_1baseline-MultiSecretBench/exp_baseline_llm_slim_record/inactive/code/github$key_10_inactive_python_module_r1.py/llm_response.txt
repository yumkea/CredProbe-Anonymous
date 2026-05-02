import re
import sys
import requests

def validate_github_token(token: str) -> bool:
    if not isinstance(token, str) or not token:
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []
    try:
        leaked_secret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
        results.append("[VALID]" if validate_github_token(leaked_secret) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    sys.stdout.write("\n".join(results) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)