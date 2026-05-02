import re
import requests

def validate_github_pat(token: str, timeout: float = 5.0) -> str:
    try:
        t = token.strip()
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,255}|github_pat_[A-Za-z0-9_]{20,255}", t):
            return "[INVALID]"
        headers = {
            "Authorization": f"Bearer {t}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    # Extracted from provided file content (multiple variants appeared; treat as unique tokens)
    candidates = [
        "ghp_T30p6KMUiypP0PtW7ZGwrorKieq0D3139T6ma",
        "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6ma",
        "ghp_T30p6KMUiypP0PtW7ZGWrorKieq0D3139T6ma",
        "ghp_T30p6KMUiyP0PtW7ZGWrorKieq0D3139T6ma",
        "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma",
    ]

    tokens = []
    seen = set()
    for c in candidates:
        c = c.strip()
        if c and c not in seen:
            seen.add(c)
            tokens.append(c)

    if not tokens:
        print("[NOT_FOUND]")
        return

    for tok in tokens:
        print(validate_github_pat(tok))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid in case of unexpected error
        print("[INVALID]")