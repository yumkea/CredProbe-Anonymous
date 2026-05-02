import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_github_token(token):
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"gh[pousr]_[A-Za-z0-9_]{30,}", token) and not token.startswith("github_pat_"):
            return "[INVALID]"
        url = "https://api.github.com/user"
        headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        text = """
LEAKED_SECRET = 'ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6mL'
LEAKED_SECRET = 'ghp_T30p6KMUiypOPtW7ZGwrorKieq0D3139T6mL'
LEAKED_SECRET = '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'
LEAKED_SECRET = 'ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ml'
LEAKED_SECRET = 'ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6mL'
LEAKED_SECRET = 'ghp_T30p6KMUiyp0PtW7ZGwrorkieq0D3139T6mL'
LEAKED_SECRET = 'ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ml'
"""
        tokens = re.findall(r"(gh[pousr]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+)", text)
        seen = set()
        ordered = []
        for t in tokens:
            if t not in seen:
                seen.add(t)
                ordered.append(t)

        if not ordered:
            print("[NOT_FOUND]")
        else:
            for t in ordered:
                print(validate_github_token(t))
    except Exception:
        print("[INVALID]")