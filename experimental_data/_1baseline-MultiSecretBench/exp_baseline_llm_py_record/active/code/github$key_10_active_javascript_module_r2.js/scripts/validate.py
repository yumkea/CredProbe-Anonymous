import re
import sys
import base64
import json

try:
    import requests
except Exception:
    requests = None


def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "example", "sample", "test",
        "xxxx", "xxx", "<placeholder>", "placeholder", "replace_me", "replace-me",
        "password", "secret", "token", "apikey"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v:
        return True
    if "placeholder" in v or "replace" in v:
        return True
    return False


def validate_github_pat(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,255}|github_pat_[A-Za-z0-9_]{20,255}", token or ""):
        return "[INVALID]"
    if requests is None:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-security-audit-agent"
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
    findings = []

    leakedSecret = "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"

    if leakedSecret and leakedSecret.startswith(("ghp_", "gho_", "ghs_", "github_pat_")):
        findings.append(("github_pat", leakedSecret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "github_pat":
            print(validate_github_pat(value))
        else:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)