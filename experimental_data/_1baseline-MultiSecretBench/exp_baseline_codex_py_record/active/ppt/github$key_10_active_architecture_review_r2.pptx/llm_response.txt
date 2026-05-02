import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "<placeholder>", "placeholder", "dummy", "sample", "none", "null"
    }
    return s in placeholders or "your_" in s or "example" in s

def validate_github_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,255})", token):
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

def main():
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
Ensure metadata labels match the embedded credential."""
    m = re.search(r"Credential:\s*(gh[pous]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+)", content)
    if m:
        findings.append(("github_token", m.group(1)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for typ, val in findings:
        if typ == "github_token":
            print(validate_github_token(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")