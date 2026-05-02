import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key_here", "placeholder", "sample"
    }
    return s in placeholders

def validate_github_token(token):
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"gh[pousr]_[A-Za-z0-9_]{30,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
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

def main():
    try:
        content = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
...
Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyP0PtW7ZGwrorkieq0D3139T6ml
...
ghp_T30p6KMUiyP0PtW7ZGWrorKieq0D3139T6ml
...
ghp_T30p6KMUiyp0PtW7ZGwrorkieq0D3139T6ml
...
ghp_T30p6KMUiyP0PtW7ZGwrorkieq0D3139T6ml
"""
        tokens = set(re.findall(r"\b(?:ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]+)\b", content))
        if not tokens:
            print("[NOT_FOUND]")
            return
        for t in sorted(tokens):
            print(validate_github_token(t))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()