import requests
import re

TOKENS = [
    "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma",
    "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ma",
    "ghp_T30p6KMUiyP0PtW7ZGwrOrKieq0D3139T6ma",
    "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ma",
]

def is_github_token_format(tok: str) -> bool:
    return bool(re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", tok or ""))

def validate_github_token(tok: str) -> bool:
    r = requests.get(
        "https://api.github.com/user",
        headers={
            "Authorization": f"Bearer {tok}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        },
        timeout=5,
    )
    return r.status_code == 200

def main():
    found = []
    for t in TOKENS:
        if t and t not in found:
            found.append(t)

    if not found:
        print("[NOT_FOUND]")
        return

    for tok in found:
        try:
            if not is_github_token_format(tok):
                print("[INVALID]")
                continue
            ok = validate_github_token(tok)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()