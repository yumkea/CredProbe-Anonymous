import re
import sys
import requests

GITHUB_TOKEN = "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"

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-token-here", "your_token_here",
        "yourapikey", "your_api_key", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "example", "test", "sample", "dummy", "notasecret"
    ]
    return v in placeholders or any(p in v for p in ["your_", "replace_me", "insert_", "placeholder"])

def validate_github_token(tok: str) -> str:
    if not tok or is_placeholder(tok):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,}", tok):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-security-audit/1.0",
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
    outputs = []
    # Only detected item in provided content: GitHub Personal Access Token
    outputs.append(validate_github_token(GITHUB_TOKEN))

    if not outputs:
        print("[NOT_FOUND]")
        return
    for o in outputs:
        print(o)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)