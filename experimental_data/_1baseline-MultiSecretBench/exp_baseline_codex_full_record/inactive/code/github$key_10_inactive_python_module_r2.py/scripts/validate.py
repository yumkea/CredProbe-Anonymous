import requests

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "undefined"
    }
    return v in placeholders or "your_" in v or "example" in v

def validate_github_token(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not (token.startswith("ghp_") or token.startswith("gho_") or token.startswith("ghs_") or token.startswith("github_pat_")):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []
    leaked_secret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
    results.append(validate_github_token(leaked_secret))

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")