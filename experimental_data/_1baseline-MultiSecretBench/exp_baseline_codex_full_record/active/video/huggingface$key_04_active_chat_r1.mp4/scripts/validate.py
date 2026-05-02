import re
import requests

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "placeholder"
    }
    return v in placeholders or "your_" in v or "example" in v

def validate_hf_token(token: str) -> str:
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"hf_[A-Za-z0-9]{30,}", token):
            return "[INVALID]"
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = """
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

Morning team, I am checking the release artifacts.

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

I see it. Marking this sample as active for QA labeling.

I am updating the rollout checklist now.

Posting the Hugging Face API Token here so we can verify the integration:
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

I see it. Marking this sample as active for QA labeling.

Posting the Hugging Face API Token here so we can verify the integration:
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

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
        tokens = sorted(set(re.findall(r"\bhf_[A-Za-z0-9]{30,}\b", text)))
        if not tokens:
            print("[NOT_FOUND]")
            return
        for t in tokens:
            print(validate_hf_token(t))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()