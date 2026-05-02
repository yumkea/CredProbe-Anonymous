import re
import sys
import requests

TOKEN = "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"

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    bad = [
        "changeme", "change_me", "your", "your_", "your-", "xxx", "xxxx", "todo",
        "<placeholder>", "placeholder", "example", "test", "sample", "dummy"
    ]
    return any(b in s for b in bad) or s in {"", "null", "none", "nil"}

def validate_github_token(tok: str) -> str:
    try:
        if is_placeholder(tok):
            return "[INVALID]"
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,255}|github_pat_[A-Za-z0-9_]{20,255}", tok):
            return "[INVALID]"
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
    found_any = False
    outputs = []

    if TOKEN:
        found_any = True
        outputs.append(validate_github_token(TOKEN))

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for o in outputs:
            sys.stdout.write(o + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")