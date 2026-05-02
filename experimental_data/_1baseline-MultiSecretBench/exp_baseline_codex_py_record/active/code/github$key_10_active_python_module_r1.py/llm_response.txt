import requests

def validate_github_token(token: str) -> str:
    if not token or not isinstance(token, str):
        return "[INVALID]"
    if not (token.startswith("ghp_") or token.startswith("gho_") or token.startswith("ghs_") or token.startswith("github_pat_")):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5,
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
        findings = ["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"]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for t in findings:
                print(validate_github_token(t))
    except Exception:
        print("[INVALID]")