import requests

def validate_github_token(token):
    if not token.startswith(("ghp_", "gho_", "ghs_", "github_pat_")):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "sec-audit-validator"
            },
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
    try:
        findings = [
            ("github_pat", "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma")
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "github_pat":
                    print(validate_github_token(value))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")