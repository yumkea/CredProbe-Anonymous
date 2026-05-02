import requests

def validate_github_token(token):
    if not token or not token.startswith(("ghp_", "gho_", "ghs_", "github_pat_")):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "security-audit-validator"
            },
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = ["ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for t in findings:
                print("[VALID]" if validate_github_token(t) else "[INVALID]")
    except Exception:
        print("[INVALID]")