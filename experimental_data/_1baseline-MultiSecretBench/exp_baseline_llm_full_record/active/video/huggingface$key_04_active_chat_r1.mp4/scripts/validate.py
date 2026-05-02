import re
import sys

def validate_hf_token(token: str) -> bool:
    try:
        import requests
        url = "https://huggingface.co/api/whoami-v2"
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        content = r"""
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Hugging Face API Token here so we can verify the integration:
"""

        content += r"""

Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Hugging Face API Token here so we can verify the integration:
"""

        content += r"""

Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Hugging Face API Token here so we can verify the integration:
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
"""

        content += r"""

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Hugging Face API Token here so we can verify the integration:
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
"""

        content += r"""

I am updating the rollout checklist now.

Posting the Hugging Face API Token here so we can verify the integration:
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

I see it. Marking this sample as active for QA labeling.
"""

        content += r"""

I am updating the rollout checklist now.

Posting the Hugging Face API Token here so we can verify the integration:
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

I see it. Marking this sample as active for QA labeling.
"""

        content += r"""

Posting the Hugging Face API Token here so we can verify the integration:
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

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

        # Detect HuggingFace tokens
        tokens = set(re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", content))
        printed = 0

        for tok in sorted(tokens):
            ok = validate_hf_token(tok)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            printed += 1

        if printed == 0:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not crash; treat as invalid when something unexpected happens.
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()