import requests

def validate_github_token(token: str) -> bool:
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []
    token = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
    if token.startswith("ghp_") and len(token) >= 20:
        findings.append(("github_pat", token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        if kind == "github_pat":
            ok = validate_github_token(val)
            print("[VALID]" if ok else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")