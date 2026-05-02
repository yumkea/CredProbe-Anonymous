import re
import base64
import json
import requests

TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Hugging Face API Token here so we can
verify the integration:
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
Mina
M
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
    "todo", "tbd", "example", "sample", "test", "xxx", "xxxxxxxx", "<placeholder>",
    "placeholder", "redacted", "replace_me"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_hf_token(tok: str) -> bool:
    if not tok.startswith("hf_"):
        return False
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{10,200}", tok):
        return False
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []

    # HuggingFace token
    hf_tokens = set(re.findall(r"\bhf_[A-Za-z0-9]{10,200}\b", TEXT))
    for tok in sorted(hf_tokens):
        ok = validate_hf_token(tok)
        results.append("[VALID]" if ok else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")