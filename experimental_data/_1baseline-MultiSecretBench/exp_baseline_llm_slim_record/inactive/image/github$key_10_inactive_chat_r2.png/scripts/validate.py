import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "redacted", "replace_me", "replace-me"
    ]
    return v in placeholders or any(p in v for p in ["your_", "your-", "example", "placeholder"])

def validate_github_token(tok: str) -> str:
    if is_placeholder(tok) or not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{30,200}|github_pat_[A-Za-z0-9_]{20,500}", tok):
        return "[INVALID]"
    url = "https://api.github.com/user"
    headers = {
        "Authorization": f"Bearer {tok}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-audit-validator"
    }
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

    tokens = set(re.findall(r"\b(?:ghp|gho|ghs)_[A-Za-z0-9]{30,200}\b|\bgithub_pat_[A-Za-z0-9_]{20,500}\b", content))
    for t in sorted(tokens):
        findings.append(("github_token", t))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        if kind == "github_token":
            print(validate_github_token(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")