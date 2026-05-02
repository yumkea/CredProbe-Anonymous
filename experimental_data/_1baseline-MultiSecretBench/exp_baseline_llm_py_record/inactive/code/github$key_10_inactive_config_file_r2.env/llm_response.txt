import re
import sys
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-token-here", "your_token_here",
        "yourapikey", "your_api_key", "your_api_key_here", "todo", "tbd", "xxx", "example",
        "<placeholder>", "placeholder", "test", "dummy", "replace_me"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_github_token(tok: str, timeout: float = 5.0) -> bool:
    tok = tok.strip().strip('"').strip("'")
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{30,255}|github_pat_[A-Za-z0-9_]{20,255}", tok):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    # Extracted from provided file content
    github_pat = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"

    # Detect GitHub token by prefix/pattern
    if github_pat and re.match(r"^(ghp|gho|ghs)_", github_pat) or github_pat.startswith("github_pat_"):
        found_any = True
        outputs.append("[VALID]" if validate_github_token(github_pat, timeout=5.0) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; if something unexpected happens, treat as invalid result per found item,
        # or NOT_FOUND if nothing was found.
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)