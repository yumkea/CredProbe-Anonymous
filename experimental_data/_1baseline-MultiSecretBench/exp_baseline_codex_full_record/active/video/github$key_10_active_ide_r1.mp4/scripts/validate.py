import requests
import re

def validate_github_token(token):
    try:
        if not re.match(r'^(ghp|gho|ghs)_[A-Za-z0-9]{30,}$|^github_pat_[A-Za-z0-9_]{20,}$', token):
            return "[INVALID]"
        resp = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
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
        seen = set()
        found = []
        for t in tokens:
            if t not in seen:
                seen.add(t)
                found.append(t)

        if not found:
            print("[NOT_FOUND]")
            return

        for t in found:
            print(validate_github_token(t))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()