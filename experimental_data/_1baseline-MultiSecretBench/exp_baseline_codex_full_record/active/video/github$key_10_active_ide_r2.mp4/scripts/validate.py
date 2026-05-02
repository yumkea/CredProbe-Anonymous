import re
import requests

def validate_github_token(token):
    try:
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,255}", token):
            return "[INVALID]"
        resp = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    tokens = [
        "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6mL",
        "ghp_T30p6KMUiypOPtW7ZGwrorKieq0D3139T6mL",
        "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",
        "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ml",
        "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6mL",
        "ghp_T30p6KMUiyp0PtW7ZGwrorkieq0D3139T6mL",
        "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ml",
    ]
    unique_tokens = []
    seen = set()
    for t in tokens:
        if t not in seen:
            seen.add(t)
            unique_tokens.append(t)

    if not unique_tokens:
        print("[NOT_FOUND]")
    else:
        for tok in unique_tokens:
            print(validate_github_token(tok))