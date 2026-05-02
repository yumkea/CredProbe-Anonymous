import re
import requests

def is_placeholder(v: str) -> bool:
    low = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "placeholder"
    }
    return low in placeholders or "your_" in low or "replace" in low

def validate_github_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.match(r'^(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,255})$', token):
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
    try:
        text = """Quarterly Report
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

        gh_tokens = re.findall(r'\b(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,255})\b', text)
        for t in gh_tokens:
            findings.append(("github_token", t))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "github_token":
                print("[VALID]" if validate_github_token(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()