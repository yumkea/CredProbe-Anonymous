import requests

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "dummy", "sample", "none", "null", "undefined"
    }
    return v in placeholders or "your_" in v or "placeholder" in v

def validate_github_token(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not (token.startswith("ghp_") or token.startswith("gho_") or token.startswith("ghs_") or token.startswith("github_pat_")):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-security-audit"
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
            ("github_token", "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"),
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ftype, value in findings:
                if ftype == "github_token":
                    print(validate_github_token(value))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")