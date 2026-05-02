import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key", "your_token", "placeholder", "dummy"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_github_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not (token.startswith(("ghp_", "gho_", "ghs_", "github_pat_")) and len(token) >= 20):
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
    try:
        found = []
        github_token = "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"
        found.append(("github_token", github_token))

        if not found:
            print("[NOT_FOUND]")
        else:
            for _, value in found:
                print(validate_github_token(value))
    except Exception:
        print("[INVALID]")