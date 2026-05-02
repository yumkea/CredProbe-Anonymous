import re
import requests

def validate_github_token(tok: str) -> str:
    try:
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}", tok or ""):
            return "[INVALID]"
        headers = {
            "Authorization": f"Bearer {tok}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-security-audit-agent"
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    # Extracted from provided file content (hardcoded, no file I/O)
    tokens = [
        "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",
        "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",
        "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",
        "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",
        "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",
        "ghp_T30p6KMUiyP0PtW7ZGwrorkieq0D3139T6ml",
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
        print(validate_github_token(t))

if __name__ == "__main__":
    main()