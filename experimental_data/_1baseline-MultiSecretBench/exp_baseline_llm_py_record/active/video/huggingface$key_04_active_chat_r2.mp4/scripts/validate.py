import re
import requests

def validate_hf_token(token: str, timeout: float = 5.0) -> str:
    try:
        if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 12:
            return "[INVALID]"
        # Placeholder checks
        low = token.lower()
        if any(p in low for p in ["changeme", "your_", "example", "test", "todo", "placeholder", "xxx"]):
            return "[INVALID]"

        url = "https://huggingface.co/api/whoami-v2"
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
```

```
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Hugging Face API Token matches
```

```
M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Hugging Face API Token matches the runbook exactly.
```

```
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Hugging Face API Token matches the runbook exactly:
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
```

```plaintext
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Hugging Face API Token matches the runbook exactly:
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
```

```
I just pulled the deployment notes for this environment.

Please confirm this Hugging Face API Token matches the runbook exactly:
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

I see it. Marking this sample as active for QA labeling.
```

```plaintext
Please confirm this Hugging Face API Token matches the runbook exactly:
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

Mina
I see it. Marking this sample as active for QA labeling.
```

```plaintext
Please confirm this Hugging Face API Token matches the runbook exactly:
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

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
        tokens = []
        for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,}\b", text):
            tokens.append(m.group(0))

        # Deduplicate while preserving order
        seen = set()
        uniq = []
        for t in tokens:
            if t not in seen:
                seen.add(t)
                uniq.append(t)

        if not uniq:
            print("[NOT_FOUND]")
            return

        for t in uniq:
            print(validate_hf_token(t))
    except Exception:
        # Must not crash; if something goes wrong, emit INVALID per detected item or NOT_FOUND fallback
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()