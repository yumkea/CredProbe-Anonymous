import re
import requests

def is_placeholder(v):
    low = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "<placeholder>", "placeholder", "dummy", "sample", "none", "null"
    }
    return low in placeholders or "your_" in low or "example" in low

def validate_github_token(token):
    if is_placeholder(token) or len(token) < 20:
        return False
    if not re.match(r'^(ghp_|gho_|ghs_|github_pat_)[A-Za-z0-9_]{20,}$', token):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []

    content = """Quarterly Report
Project: ShadowForge
Secret Type: GitHub Personal Access Token
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
    tokens = re.findall(r'(ghp_[A-Za-z0-9]{30,}|gho_[A-Za-z0-9]{30,}|ghs_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,})', content)
    for t in tokens:
        findings.append(("github_token", t))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "github_token":
            ok = validate_github_token(value)
            print("[VALID]" if ok else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")