import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your_token_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test", "dummy"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace_me", "insert_", "add_", "sample", "example"]):
        return True
    return False

def validate_github_token(token: str, timeout: float = 5.0) -> str:
    t = token.strip().strip('"').strip("'")
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,200}|github_pat_[A-Za-z0-9_]{20,200}", t):
        return "[INVALID]"
    if is_placeholder(t):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {t}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-agent"
            },
            timeout=timeout
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Unknown response; treat as invalid to avoid false positives
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    leaked_secret = "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6ml"
    secret_type = "GitHub Personal Access Token"

    if leaked_secret and secret_type.lower().find("github") != -1:
        findings.append(("github_token", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "github_token":
            print(validate_github_token(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")