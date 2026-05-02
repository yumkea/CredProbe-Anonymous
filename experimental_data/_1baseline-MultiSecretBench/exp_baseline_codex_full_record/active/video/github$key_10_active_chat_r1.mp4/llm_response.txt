import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_github_token(token):
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r'(ghp|gho|ghs)_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,255}', token):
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
        content = """Mina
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
ghp_T30p6KMUiyP0PtW7ZGwrorkieq0D3139T6ml

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```"""
        tokens = re.findall(r'\b(?:ghp|gho|ghs)_[A-Za-z0-9]{36}\b|\bgithub_pat_[A-Za-z0-9_]{20,255}\b', content)
        if not tokens:
            print("[NOT_FOUND]")
        else:
            seen = set()
            for t in tokens:
                if t in seen:
                    continue
                seen.add(t)
                print(validate_github_token(t))
    except Exception:
        print("[INVALID]")