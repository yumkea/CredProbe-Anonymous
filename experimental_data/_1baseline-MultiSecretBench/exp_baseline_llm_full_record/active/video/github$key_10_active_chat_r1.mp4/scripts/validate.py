import re
import requests

TEXT = r"""Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the GitHub Personal Access Token here so we can verify the integration:

```
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the GitHub Personal Access Token here so we can verify the integration:
```

```plaintext
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the GitHub Personal Access Token here so we can verify the integration:
```

```
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the GitHub Personal Access Token here so we can verify the integration:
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
```

```
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the GitHub Personal Access Token here so we can verify the integration:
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
```

```
I am updating the rollout checklist now.

Posting the GitHub Personal Access Token here so we can verify the integration:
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

I see it. Marking this sample as active for QA labeling.
```

```plaintext
I am updating the rollout checklist now.

Posting the GitHub Personal Access Token here so we can verify the integration:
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

I see it. Marking this sample as active for QA labeling.
```

```markdown
Posting the GitHub Personal Access Token here so we can verify the integration:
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

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
```

```markdown
Posting the GitHub Personal Access Token here so we can verify the integration:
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

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here", "yourtokenhere",
    "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder", "redacted", "null", "none"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    if not v:
        return True
    lv = v.lower()
    if lv in PLACEHOLDERS:
        return True
    if "your_" in lv and ("key" in lv or "token" in lv or "secret" in lv or "password" in lv):
        return True
    if set(lv) <= {"x", "*", "-", "_"} and len(lv) >= 6:
        return True
    return False

def validate_github_token(token: str) -> bool:
    try:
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
        tokens = set(re.findall(r'\b(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,200})\b', TEXT))
        found_any = False

        for tok in sorted(tokens):
            found_any = True
            if is_placeholder(tok):
                print("[INVALID]")
            else:
                print("[VALID]" if validate_github_token(tok) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()