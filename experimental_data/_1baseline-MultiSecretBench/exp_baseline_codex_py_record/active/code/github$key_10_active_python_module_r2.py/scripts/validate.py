import requests
import re

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "sample", "dummy"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_github_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]+)", token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        leaked_secret = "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"
        findings.append(validate_github_token(leaked_secret))

        if findings:
            for x in findings:
                print(x)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")