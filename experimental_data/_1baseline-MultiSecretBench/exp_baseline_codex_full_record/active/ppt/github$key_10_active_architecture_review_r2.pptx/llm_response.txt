import re
import requests

def is_placeholder(v):
    v2 = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "placeholder"
    }
    return v2 in placeholders or v2.startswith("your_") or v2.endswith("_here")

def validate_github_token(token):
    if not re.match(r'^(ghp|gho|ghs)_[A-Za-z0-9_]{20,}$|^github_pat_[A-Za-z0-9_]{20,}$', token):
        return False
    if is_placeholder(token):
        return False
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "security-audit-validator"
            },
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
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        m = re.search(r'Credential:\s*(ghp_[A-Za-z0-9_]+|gho_[A-Za-z0-9_]+|ghs_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+)', content)
        if m:
            token = m.group(1)
            findings.append("[VALID]" if validate_github_token(token) else "[INVALID]")

        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                print(f)
    except Exception:
        print("[INVALID]")