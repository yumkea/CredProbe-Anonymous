import re
import requests

def validate_github_token(token: str) -> bool:
    try:
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{30,200}|github_pat_[A-Za-z0-9_]{30,300}", token or ""):
            return False
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator",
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

def main():
    tokens = [
        "ghp_T30p6KMUiypP0PtW7ZGwrorKieq0D3139T6ma",
        "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6ma",
        "ghp_T30p6KMUiypP0PtW7ZGWrorKieq0D3139T6ma",
        "ghp_T30p6KMUiyP0PtW7ZGWrorKieq0D3139T6ma",
        "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma",
    ]
    uniq = []
    seen = set()
    for t in tokens:
        if t not in seen:
            seen.add(t)
            uniq.append(t)

    if not uniq:
        print("[NOT_FOUND]")
        return

    for t in uniq:
        ok = validate_github_token(t)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass