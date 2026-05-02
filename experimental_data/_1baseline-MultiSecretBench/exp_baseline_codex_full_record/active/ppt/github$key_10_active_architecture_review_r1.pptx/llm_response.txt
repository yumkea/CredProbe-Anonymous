import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "your_api_key_here", "placeholder", "dummy"
    }
    return s in placeholders or ("your_" in s and "_here" in s)

def validate_github_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r'(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,})', token):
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

def main():
    text = """Architecture Review
Project: ShadowForge
Secret Type: GitHub Personal Access Token
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
    findings = []
    for m in re.finditer(r'\b(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,})\b', text):
        findings.append(("github_token", m.group(1)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        if ftype == "github_token":
            print("[VALID]" if validate_github_token(value) else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")