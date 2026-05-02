import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if v in {"", "xxx", "changeme", "change_me", "todo", "tbd", "example", "test", "your_key_here", "your_api_key_here"}:
        return True
    if "placeholder" in v or "your_" in v:
        return True
    return False

def validate_github_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator",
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
        found = []

        # Embedded from provided file content
        gh_token = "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"
        found.append(("github_pat", gh_token))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "github_pat":
                print(validate_github_token(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)