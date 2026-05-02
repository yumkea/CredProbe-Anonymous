import re
import sys
import requests

TOKEN = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-token-here", "your_token_here",
        "yourapikey", "your_api_key", "todo", "tbd", "xxx", "example", "sample", "<placeholder>"
    ]
    return any(p in v for p in placeholders) or v in {"", "null", "none"}

def validate_github_token(tok: str) -> str:
    if is_placeholder(tok):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{10,500}", tok):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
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
    outputs = []

    # Detect GitHub token (explicit from file content)
    if TOKEN and TOKEN.startswith(("ghp_", "gho_", "ghs_", "github_pat_")):
        outputs.append(validate_github_token(TOKEN))

    if not outputs:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            line = "[INVALID]"
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)