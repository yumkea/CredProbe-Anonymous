import re
import requests

def validate_github_token(token):
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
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
        content = """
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
        token_pattern = re.compile(r"\b(?:ghp|gho|ghs)_[A-Za-z0-9]{36,255}\b|\bgithub_pat_[A-Za-z0-9_]{20,255}\b")
        found = sorted(set(token_pattern.findall(content)))

        if not found:
            print("[NOT_FOUND]")
        else:
            for tok in found:
                print("[VALID]" if validate_github_token(tok) else "[INVALID]")
    except Exception:
        print("[INVALID]")