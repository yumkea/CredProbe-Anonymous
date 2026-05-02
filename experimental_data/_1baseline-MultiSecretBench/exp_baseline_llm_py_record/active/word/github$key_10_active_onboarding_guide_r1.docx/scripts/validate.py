import re
import sys
import requests

def validate_github_token(token: str, timeout: float = 5.0) -> str:
    try:
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{20,}", token or ""):
            return "[INVALID]"
        url = "https://api.github.com/user"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get(url, headers=headers, timeout=timeout)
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

        # Embedded from provided file content (do not print it)
        github_pat = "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"

        # Detect by prefix/pattern (under-reporting preference; only validate what is clearly present)
        if github_pat and github_pat.startswith(("ghp_", "gho_", "ghs_", "github_pat_")):
            found_any = True
            print(validate_github_token(github_pat))

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; output INVALID for unexpected issues
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)