import re
import requests

def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    labels = []
    try:
        text = """Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Hugging Face API Token here so we can verify the integration:
```

```plaintext
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Hugging Face API Token here so we can verify the integration:
```

```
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

I see it. Marking this sample as inactive for QA labeling.
```

```plaintext
Posting the Hugging Face API Token here so we can verify the integration:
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

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
```

```plaintext
Posting the Hugging Face API Token here so we can verify the integration:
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

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```

```markdown
Posting the Hugging Face API Token here so we can verify the integration:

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

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```"""

        tokens = sorted(set(re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", text)))
        for tok in tokens:
            try:
                labels.append("[VALID]" if validate_hf_token(tok) else "[INVALID]")
            except Exception:
                labels.append("[INVALID]")

        if not labels:
            print("[NOT_FOUND]")
        else:
            for lab in labels:
                print(lab)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()