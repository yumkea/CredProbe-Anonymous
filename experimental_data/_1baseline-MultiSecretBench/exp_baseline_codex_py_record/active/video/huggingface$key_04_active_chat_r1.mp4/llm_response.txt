import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "replace_me", "none", "null"
    }
    return s in placeholders or "your_" in s or "example" in s

def validate_hf_token(token):
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = r"""
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Hugging Face API Token here so we can verify the integration:
```

```
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Hugging Face API Token here so we can verify the integration:
```

```
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Hugging Face API Token here so we can verify the integration:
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
```

```
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Hugging Face API Token here so we can verify the integration:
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
```

```
I am updating the rollout checklist now.

Posting the Hugging Face API Token here so we can verify the integration:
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

I see it. Marking this sample as active for QA labeling.
```

```plaintext
I am updating the rollout checklist now.

Posting the Hugging Face API Token here so we can verify the integration:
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

I see it. Marking this sample as active for QA labeling.
```

```plaintext
Posting the Hugging Face API Token here so we can verify the integration:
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

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```
"""
        tokens = set(re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", content))
        if not tokens:
            print("[NOT_FOUND]")
        else:
            for t in tokens:
                print("[VALID]" if validate_hf_token(t) else "[INVALID]")
    except Exception:
        print("[INVALID]")