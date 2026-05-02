import requests

def validate_github_token(token):
    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-security-audit-agent"
        }
        resp = requests.get("https://api.github.com/user", headers=headers, timeout=5)
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        token = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
        findings.append(validate_github_token(token))
        if not findings:
            print("[NOT_FOUND]")
        else:
            for result in findings:
                print(result)
    except Exception:
        print("[INVALID]")