import re
import requests

def validate_github_token(token):
    try:
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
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

if __name__ == "__main__":
    try:
        candidates = [
            "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma",
            "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ma",
            "ghp_T30p6KMUiyP0PtW7ZGwrOrKieq0D3139T6ma",
            "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ma",
        ]
        seen = set()
        found = []
        for t in candidates:
            if t not in seen:
                seen.add(t)
                found.append(t)

        if not found:
            print("[NOT_FOUND]")
        else:
            for token in found:
                print(validate_github_token(token))
    except Exception:
        print("[INVALID]")