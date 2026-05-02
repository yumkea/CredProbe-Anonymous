import requests

def validate_github_pat(token: str) -> str:
    try:
        if not isinstance(token, str) or not token:
            return "[INVALID]"
        if not (token.startswith("ghp_") and len(token) >= 20):
            return "[INVALID]"
        url = "https://api.github.com/user"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found_any = False

    github_token = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
    found_any = True
    print(validate_github_pat(github_token))

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")