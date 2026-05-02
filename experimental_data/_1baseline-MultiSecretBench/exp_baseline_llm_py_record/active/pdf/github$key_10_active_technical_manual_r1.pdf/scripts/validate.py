import requests

def validate_github_pat(token: str) -> str:
    try:
        if not isinstance(token, str) or not token.startswith(("ghp_", "gho_", "ghs_", "github_pat_")):
            return "[INVALID]"
        if len(token) < 20:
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
    token = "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"
    results = [validate_github_pat(token)]
    if not results:
        print("[NOT_FOUND]")
    else:
        for res in results:
            print(res)

if __name__ == "__main__":
    main()