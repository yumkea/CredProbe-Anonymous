import requests

def validate_github_token(token: str) -> bool:
    try:
        if not isinstance(token, str) or not token:
            return False
        url = "https://api.github.com/user"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []

    leaked_secret = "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"
    results.append("[VALID]" if validate_github_token(leaked_secret) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for line in results:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")