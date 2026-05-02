import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "dummy", "sample",
        "replace_me", "na", "n/a", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

def validate_github_token(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not (token.startswith("ghp_") or token.startswith("gho_") or token.startswith("ghs_") or token.startswith("github_pat_")):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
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
    results = []
    try:
        token = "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"
        results.append(validate_github_token(token))
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for line in results:
            if line in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print(line)
            else:
                print("[INVALID]")