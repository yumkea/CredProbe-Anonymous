import requests

def validate_github_token(token):
    if not token or not token.startswith(("ghp_", "gho_", "ghs_", "github_pat_")):
        return False
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        github_token = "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"
        findings.append(validate_github_token(github_token))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")