import requests
import re
import sys

TOKEN = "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"

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "xxx", "xxxx"
    ]
    return any(p in v for p in placeholders)

def validate_github_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{20,}", token):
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
    try:
        found_any = False
        results = []

        if "ghp_" in TOKEN or "github_pat_" in TOKEN or "gho_" in TOKEN or "ghs_" in TOKEN:
            found_any = True
            results.append("[VALID]" if validate_github_token(TOKEN) else "[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            for line in results:
                sys.stdout.write(line + "\n")
    except Exception:
        # Must not crash; exit code 0.
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()