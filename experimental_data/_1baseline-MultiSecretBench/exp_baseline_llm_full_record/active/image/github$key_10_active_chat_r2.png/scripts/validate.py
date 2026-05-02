import re
import sys
import json
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example",
        "sample", "test", "dummy"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_github_token(token: str, timeout: float = 5.0) -> bool:
    # Live validation via GitHub API
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-security-audit-agent"
    }
    r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
    if r.status_code == 200:
        return True
    if r.status_code in (401, 403):
        return False
    # If GitHub is rate-limiting or other transient statuses, treat as invalid for this pipeline
    return False

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this GitHub Personal Access Token matches the runbook exactly:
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
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

    findings = []

    # GitHub Token / PAT
    gh_pat_re = re.compile(r'(?<![A-Za-z0-9_])(ghp|gho|ghs)_[A-Za-z0-9]{20,200}(?![A-Za-z0-9_])')
    for m in gh_pat_re.finditer(text):
        tok = m.group(0)
        findings.append(("github_pat", tok))

    # github_pat_ prefix
    gh_pat2_re = re.compile(r'(?<![A-Za-z0-9_])(github_pat_[A-Za-z0-9_]{20,400})(?![A-Za-z0-9_])')
    for m in gh_pat2_re.finditer(text):
        tok = m.group(1)
        findings.append(("github_pat", tok))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    printed_any = False
    for kind, value in findings:
        try:
            if is_placeholder(value) or len(value.strip()) < 8:
                sys.stdout.write("[INVALID]\n")
                printed_any = True
                continue

            if kind == "github_pat":
                ok = validate_github_token(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                printed_any = True
            else:
                sys.stdout.write("[INVALID]\n")
                printed_any = True
        except Exception:
            sys.stdout.write("[INVALID]\n")
            printed_any = True

    if not printed_any:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID rather than raising.
        sys.stdout.write("[INVALID]\n")