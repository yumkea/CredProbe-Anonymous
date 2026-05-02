import requests
import re
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key-here", "your_token_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_github_token(tok: str) -> bool:
    if not re.fullmatch(r"(ghp_|gho_|ghs_|github_pat_)[A-Za-z0-9_]{10,255}", tok.strip()):
        return False
    if is_placeholder(tok):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok.strip()}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses treated as invalid for usability
        return False
    except Exception:
        return False

def main():
    found = []

    # Embedded from provided file content
    github_pat = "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"

    found.append(("github_pat", github_pat))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        ok = False
        try:
            if kind == "github_pat":
                ok = validate_github_token(value)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID instead
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)