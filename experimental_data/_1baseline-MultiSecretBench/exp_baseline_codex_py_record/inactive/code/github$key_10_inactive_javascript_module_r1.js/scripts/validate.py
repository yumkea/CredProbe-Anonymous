import requests

def validate_github_token(token):
    try:
        if not isinstance(token, str) or not token:
            return False
        if not (token.startswith("ghp_") or token.startswith("gho_") or token.startswith("ghs_") or token.startswith("github_pat_")):
            return False
        resp = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        leaked_secret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
        findings.append(validate_github_token(leaked_secret))
        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")