import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtoken",
        "todo", "tbd", "example", "sample", "test", "<placeholder>", "placeholder",
        "xxxx", "xxxxx", "xxx", "redacted", "replace_me"
    ]
    return v in placeholders or "your_" in v or v.startswith("example_") or v.startswith("test_")

def validate_github_pat(token: str, timeout: float = 5.0) -> bool:
    # Live validation against GitHub API
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-audit-validator/1.0"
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
    found_any = False
    outputs = []

    try:
        candidates = set(re.findall(r'\b(ghp_[A-Za-z0-9]{30,}|gho_[A-Za-z0-9]{30,}|ghs_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b', text))
        for tok in sorted(candidates):
            found_any = True
            if is_placeholder(tok) or len(tok) < 20:
                outputs.append("[INVALID]")
                continue
            ok = validate_github_pat(tok)
            outputs.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; treat detection/validation failure as invalid only if something was found, else not_found
        pass

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    # Print one label per found item
    for line in outputs:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Always exit 0; do not output [ERROR]
        sys.stdout.write("[INVALID]\n")