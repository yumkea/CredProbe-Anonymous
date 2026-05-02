import requests

def validate_github_token(token: str) -> bool:
    try:
        if not token.startswith(("ghp_", "gho_", "ghs_", "github_pat_")):
            return False
        resp = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5,
        )
        return resp.status_code == 200
    except Exception:
        return False

if __name__ == "__main__":
    try:
        leaked_secret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
        found = True

        if not found:
            print("[NOT_FOUND]")
        else:
            print("[VALID]" if validate_github_token(leaked_secret) else "[INVALID]")
    except Exception:
        print("[INVALID]")