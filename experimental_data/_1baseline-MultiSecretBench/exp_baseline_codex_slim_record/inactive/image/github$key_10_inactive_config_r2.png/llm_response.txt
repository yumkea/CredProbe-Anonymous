import re
import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "n/a", "na"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_github_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.match(r"^(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,})$", token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5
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
        leaked_secret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
        if leaked_secret:
            findings.append(validate_github_token(leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for label in findings:
                if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                    print(label)
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")