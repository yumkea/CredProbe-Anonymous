import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_github_token(token: str) -> bool:
    if is_placeholder(token):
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
    try:
        found_any = False

        # Embedded credential extracted from provided file content
        github_pat = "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"

        results = []
        if github_pat and re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}", github_pat):
            found_any = True
            results.append("[VALID]" if validate_github_token(github_pat) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in results:
                print(line)
        return 0
    except Exception:
        # Must not crash; print INVALID for safety
        try:
            print("[INVALID]")
        except Exception:
            pass
        return 0

if __name__ == "__main__":
    sys.exit(main())