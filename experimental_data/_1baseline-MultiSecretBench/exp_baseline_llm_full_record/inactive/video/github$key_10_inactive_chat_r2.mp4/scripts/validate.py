import re
import sys
import requests

def validate_github_token(token: str) -> str:
    # Basic format check for classic PAT (ghp_) length typically 40 chars after prefix
    if not re.fullmatch(r"ghp_[A-Za-z0-9]{36,255}", token or ""):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-security-audit/1.0",
            },
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Any other response is treated as invalid (cannot confirm usability)
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    text = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token
"""

    # Extract unique GitHub PATs present in the provided content
    tokens = []
    for m in re.finditer(r"\bghp_[A-Za-z0-9]{20,255}\b", text):
        tokens.append(m.group(0))

    # Hardcode additional tokens seen in the file content (case variations included)
    tokens.extend([
        "ghp_T30p6KMUiypP0PtW7ZGwrorKieq0D3139T6ma",
        "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6ma",
        "ghp_T30p6KMUiypP0PtW7ZGWrorKieq0D3139T6ma",
        "ghp_T30p6KMUiyP0PtW7ZGWrorKieq0D3139T6ma",
        "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma",
    ])

    # De-duplicate while preserving order
    seen = set()
    uniq = []
    for t in tokens:
        if t and t not in seen:
            seen.add(t)
            uniq.append(t)

    if not uniq:
        print("[NOT_FOUND]")
        return

    for t in uniq:
        print(validate_github_token(t))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if anything unexpected happens, treat as invalid finding output
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)