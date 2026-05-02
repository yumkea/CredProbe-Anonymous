import re
import requests

TOKEN = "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"

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "placeholder", "<placeholder>", "todo", "example", "test", "xxx", "xxxx",
        "redacted", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_github_pat(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,200}|github_pat_[A-Za-z0-9_]{20,300}", token):
        return "[INVALID]"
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
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        found_any = False
        results = []

        if "ghp_" in TOKEN:
            found_any = True
            results.append(validate_github_pat(TOKEN))

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in results:
            print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()