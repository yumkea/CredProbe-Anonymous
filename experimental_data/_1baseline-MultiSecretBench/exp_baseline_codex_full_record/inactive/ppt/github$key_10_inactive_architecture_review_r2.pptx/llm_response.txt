import re
import requests

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key_here", "placeholder", "dummy", "sample"
    }
    return v in placeholders or v.startswith("your_") or v.endswith("_here")

def validate_github_token(token: str) -> bool:
    if not re.fullmatch(r'(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,})', token):
        return False
    if is_placeholder(token):
        return False
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5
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
        content = """Architecture Review
Project: ShadowForge
Secret Type: GitHub Personal Access Token
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        token_matches = re.findall(r'\b(?:ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,})\b', content)
        for t in token_matches:
            findings.append(("github_token", t))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "github_token":
                    print("[VALID]" if validate_github_token(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")