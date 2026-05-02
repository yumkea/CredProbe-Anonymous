import requests
import re

def validate_github_token(token):
    if not re.match(r'^(ghp_|gho_|ghs_|github_pat_)[A-Za-z0-9_]{20,}$', token):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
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
        tokens = re.findall(r'\b(?:ghp_|gho_|ghs_|github_pat_)[A-Za-z0-9_]+\b', content)
        for t in tokens:
            findings.append(validate_github_token(t))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                print(r)
    except Exception:
        print("[INVALID]")