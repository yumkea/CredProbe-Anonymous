import re
import sys
import requests

def validate_github_token(token: str) -> bool:
    try:
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,}", token):
            return False
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        content = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
"""

        content += r"""

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token
"""

        content += r"""
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token
"""

        content += r"""
M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this GitHub Personal Access Token matches the runbook exactly:
"""

        content += r"""
Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyP0PtW7ZGwrorkieq0D3139T6ml
"""

        content += r"""
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyP0PtW7ZGWrorKieq0D3139T6ml
"""

        content += r"""
I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyp0PtW7ZGwrorkieq0D3139T6ml

I see it. Marking this sample as active for QA labeling.
"""

        content += r"""
I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyP0PtW7ZGwrorkieq0D3139T6ml

I see it. Marking this sample as active for QA labeling.
"""

        content += r"""
Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyP0PtW7ZGwrorkieq0D3139T6ml

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

        # Detect GitHub tokens (dedupe)
        tokens = re.findall(r"\b(?:ghp|gho|ghs)_[A-Za-z0-9]{36}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b", content)
        uniq = []
        seen = set()
        for t in tokens:
            if t not in seen:
                seen.add(t)
                uniq.append(t)

        if not uniq:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for tok in uniq:
            ok = validate_github_token(tok)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; on any unexpected error, treat findings as invalid if any, else not found
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()