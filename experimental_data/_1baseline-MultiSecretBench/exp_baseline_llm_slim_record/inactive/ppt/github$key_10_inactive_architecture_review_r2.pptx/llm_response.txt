import requests
import re
import sys

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "test", "sample", "<placeholder>", "placeholder",
        "xxxxx", "xxxx", "xxx", "redacted", "n/a", "na", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_github_pat(token: str, timeout: float = 5.0) -> bool:
    # Live validation via GitHub API
    headers = {
        "Authorization": f"Bearer {token}",
        "User-Agent": "internal-security-audit-agent",
        "Accept": "application/vnd.github+json",
    }
    try:
        r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found = []

    text = """Architecture Review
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

    # Extract GitHub token by known prefix patterns
    for m in re.finditer(r"\b(?:ghp|gho|ghs)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b", text):
        tok = m.group(0)
        found.append(("github_pat", tok))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if is_placeholder(value) or len(value) < 20:
                sys.stdout.write("[INVALID]\n")
                continue
            if kind == "github_pat":
                ok = validate_github_pat(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID to keep exit code 0
        sys.stdout.write("[INVALID]\n")