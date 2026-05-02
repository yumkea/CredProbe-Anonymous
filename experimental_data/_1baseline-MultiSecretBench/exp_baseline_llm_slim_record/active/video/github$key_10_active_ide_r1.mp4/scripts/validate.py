import sys
import requests

TOKENS = [
    "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6mL",
    "ghp_T30p6KMUiypOPtW7ZGwrorKieq0D3139T6mL",
    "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",
    "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ml",
    "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6mL",
    "ghp_T30p6KMUiyp0PtW7ZGwrorkieq0D3139T6mL",
    "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ml",
]

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    bad = ["changeme", "change_me", "your_", "todo", "placeholder", "example", "sample", "test", "xxx", "dummy", "<"]
    return (not v) or any(b in v for b in bad)

def validate_github_pat(token: str, timeout: float = 5.0) -> bool:
    if not token.startswith(("ghp_", "gho_", "ghs_", "github_pat_")):
        return False
    if is_placeholder(token) or len(token) < 20:
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator",
            },
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main() -> None:
    try:
        found = []
        seen = set()
        for t in TOKENS:
            if t and t not in seen:
                seen.add(t)
                found.append(t)

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for token in found:
            ok = validate_github_pat(token)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()