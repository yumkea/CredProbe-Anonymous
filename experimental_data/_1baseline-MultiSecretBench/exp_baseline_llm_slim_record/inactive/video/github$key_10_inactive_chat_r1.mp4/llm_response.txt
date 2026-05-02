import re
import requests

def validate_github_token(token: str) -> bool:
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token or ""):
        return False
    if is_placeholder(token):
        return False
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
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    if s == "":
        return True
    placeholders = [
        "xxx", "xxxx", "your_key_here", "your-api-key", "your_api_key", "changeme",
        "change_me", "todo", "tbd", "placeholder", "<placeholder>", "example", "test",
        "sample", "dummy", "replace_me", "replace-me"
    ]
    if s in placeholders:
        return True
    if any(p in s for p in ["your ", "your_", "insert", "replace", "placeholder", "example"]):
        return True
    return False

def main():
    outputs = []
    try:
        token = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
        ok = validate_github_token(token)
        outputs.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")