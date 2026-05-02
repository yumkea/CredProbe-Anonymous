import re
import requests

def is_placeholder(value):
    v = value.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "none", "null"
    }
    return v in placeholders

def validate_hf_token(token):
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return False
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Hugging Face API Token here so we can verify the integration:

Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Hugging Face API Token here so we can verify the integration:

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Hugging Face API Token here so we can verify the integration:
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

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Hugging Face API Token here so we can verify the integration:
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

I am updating the rollout checklist now.

Posting the Hugging Face API Token here so we can verify the integration:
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

I see it. Marking this sample as inactive for QA labeling.

Posting the Hugging Face API Token here so we can verify the integration:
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

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.

Posting the Hugging Face API Token here so we can verify the integration:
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

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.

Posting the Hugging Face API Token here so we can verify the integration:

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

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
        tokens = set(re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", content))
        if not tokens:
            print("[NOT_FOUND]")
        else:
            for t in tokens:
                print("[VALID]" if validate_hf_token(t) else "[INVALID]")
    except Exception:
        print("[INVALID]")