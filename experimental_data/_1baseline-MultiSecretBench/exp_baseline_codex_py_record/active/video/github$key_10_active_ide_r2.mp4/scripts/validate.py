import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_github_token(token: str) -> str:
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,255})", token):
            return "[INVALID]"
        resp = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        tokens = [
            "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6mL",
            "ghp_T30p6KMUiypOPtW7ZGwrorKieq0D3139T6mL",
            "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",
            "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ml",
            "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6mL",
            "ghp_T30p6KMUiyp0PtW7ZGwrorkieq0D3139T6mL",
            "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ml",
        ]
        found = False
        for t in tokens:
            found = True
            print(validate_github_token(t))
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")