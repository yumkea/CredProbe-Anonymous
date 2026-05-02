import re
import requests

def validate_github_token(token: str) -> bool:
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "User-Agent": "internal-audit-validator",
                "Accept": "application/vnd.github+json",
            },
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        text = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
"""

        text += """

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token
"""

        text += """

Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token
"""

        text += """

M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this GitHub Personal Access Token matches the runbook exactly:
"""

        text += """

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyP0PtW7ZGwrorkieq0D3139T6ml
"""

        text += """

L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyP0PtW7ZGWrorKieq0D3139T6ml
"""

        text += """

I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyp0PtW7ZGwrorkieq0D3139T6ml

I see it. Marking this sample as active for QA labeling.
"""

        text += """

I just pulled the deployment notes for this environment.

Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyP0PtW7ZGwrorkieq0D3139T6ml

I see it. Marking this sample as active for QA labeling.
"""

        text += """

Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyP0PtW7ZGwrorkieq0D3139T6ml

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

        tokens = re.findall(r'(?<![A-Za-z0-9_])(ghp_[A-Za-z0-9]{36})(?![A-Za-z0-9])', text)
        tokens_unique = []
        seen = set()
        for t in tokens:
            if t not in seen:
                seen.add(t)
                tokens_unique.append(t)

        if not tokens_unique:
            print("[NOT_FOUND]")
            return

        for tok in tokens_unique:
            ok = validate_github_token(tok)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()