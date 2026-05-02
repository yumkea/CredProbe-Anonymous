import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_github_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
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

if __name__ == "__main__":
    try:
        text = """
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token
M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this GitHub Personal Access Token matches the runbook exactly:
Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiypP0PtW7ZGwrorKieq0D3139T6ma
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiypP0PtW7ZGwrorKieq0D3139T6ma
I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6ma

I see it. Marking this sample as inactive for QA labeling.
I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiypP0PtW7ZGWrorKieq0D3139T6ma

Mina
I see it. Marking this sample as inactive for QA labeling.
Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyP0PtW7ZGWrorKieq0D3139T6ma

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""
        tokens = sorted(set(re.findall(r"\b(?:ghp|gho|ghs)_[A-Za-z0-9]{36,255}\b|\bgithub_pat_[A-Za-z0-9_]{20,255}\b", text)))
        if not tokens:
            print("[NOT_FOUND]")
        else:
            for t in tokens:
                print(validate_github_token(t))
    except Exception:
        print("[INVALID]")