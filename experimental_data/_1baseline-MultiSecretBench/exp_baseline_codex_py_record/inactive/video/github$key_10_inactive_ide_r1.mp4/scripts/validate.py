import requests

def validate_github_token(token):
    try:
        if not token or not (token.startswith("ghp_") or token.startswith("gho_") or token.startswith("ghs_") or token.startswith("github_pat_")):
            return "[INVALID]"
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "secret-validator"
            },
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        tokens = [
            "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma",
            "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ma",
            "ghp_T30p6KMUiyP0PtW7ZGwrOrKieq0D3139T6ma",
            "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ma",
        ]
        if not tokens:
            print("[NOT_FOUND]")
        else:
            for t in tokens:
                print(validate_github_token(t))
    except Exception:
        print("[INVALID]")