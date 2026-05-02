import re
import requests

def is_github_token(token: str) -> bool:
    return bool(re.match(r'^(ghp_|gho_|ghs_|github_pat_)[A-Za-z0-9_]{20,}$', token))

def validate_github_token(token: str) -> str:
    if not is_github_token(token):
        return "[INVALID]"
    try:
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
    findings = [
        "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma",
        "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ma",
        "ghp_T30p6KMUiyP0PtW7ZGwrOrKieq0D3139T6ma",
        "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ma",
    ]

    unique_findings = []
    seen = set()
    for t in findings:
        if t not in seen:
            seen.add(t)
            unique_findings.append(t)

    if not unique_findings:
        print("[NOT_FOUND]")
    else:
        for token in unique_findings:
            print(validate_github_token(token))