import re
import sys
import json
import base64
import requests

TOKENS = [
    "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6mL",
    "ghp_T30p6KMUiypOPtW7ZGwrorKieq0D3139T6mL",
    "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",
    "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ml",
    "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6mL",
    "ghp_T30p6KMUiyp0PtW7ZGwrorkieq0D3139T6mL",
    "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ml",
]

def uniq_preserve(seq):
    seen = set()
    out = []
    for x in seq:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out

def looks_like_github_pat(tok: str) -> bool:
    if not isinstance(tok, str):
        return False
    if tok.startswith("ghp_") and len(tok) >= 20:
        return True
    if tok.startswith("gho_") and len(tok) >= 20:
        return True
    if tok.startswith("ghs_") and len(tok) >= 20:
        return True
    if tok.startswith("github_pat_") and len(tok) >= 30:
        return True
    return False

def validate_github_pat(tok: str, timeout: float = 5.0) -> str:
    try:
        if not looks_like_github_pat(tok):
            return "[INVALID]"
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator",
            },
            timeout=timeout,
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
        tokens = [t for t in uniq_preserve(TOKENS) if isinstance(t, str) and t.strip()]
        if not tokens:
            print("[NOT_FOUND]")
            return
        for t in tokens:
            print(validate_github_pat(t))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()