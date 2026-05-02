import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "replace_me",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxxx", "<placeholder>", "placeholder"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v):
        return True
    return False

def validate_github_pat(token: str) -> bool:
    if is_placeholder(token) or len(token) < 10:
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_tokens(text: str):
    tokens = []
    # GitHub PAT prefixes: ghp_, gho_, ghs_, github_pat_
    for m in re.finditer(r"\b(?:ghp|gho|ghs)_[A-Za-z0-9]{20,}\b", text):
        tokens.append(("github_pat", m.group(0)))
    for m in re.finditer(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b", text):
        tokens.append(("github_pat", m.group(0)))
    # Deduplicate preserving order
    seen = set()
    out = []
    for t in tokens:
        if t[1] not in seen:
            seen.add(t[1])
            out.append(t)
    return out

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the GitHub Personal Access Token here so we can verify the integration:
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
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    findings = extract_tokens(text)
    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        ok = False
        try:
            if kind == "github_pat":
                ok = validate_github_pat(value)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid for a single-item run, or NOT_FOUND if nothing detected.
        # Since we cannot know here, default to INVALID.
        print("[INVALID]")