import re
import sys
import requests

def validate_github_token(token: str, timeout: float = 5.0) -> str:
    try:
        if not isinstance(token, str) or not token:
            return "[INVALID]"
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
            return "[INVALID]"
        resp = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator/1.0",
            },
            timeout=timeout,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main() -> None:
    found_any = False

    # Extracted from provided file content
    github_pat = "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"
    found_any = True
    print(validate_github_token(github_pat))

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; classify as INVALID for safety
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)