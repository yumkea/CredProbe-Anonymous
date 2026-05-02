import re
import sys
import json
import base64
import requests

FILE_TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Hugging Face API Token matches the runbook exactly:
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
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxxx", "placeholder", "<placeholder>", "example",
        "test", "sample", "dummy", "redacted", "replace_me", "replace-me", "n/a"
    ]
    if v in placeholders:
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_huggingface_token(tok: str) -> bool:
    if not tok.startswith("hf_"):
        return False
    if is_placeholder(tok):
        return False
    if len(tok) < 20:
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []

    # Detect HuggingFace tokens (hf_)
    hf_tokens = set(re.findall(r'(?<![A-Za-z0-9_])(hf_[A-Za-z0-9]{10,})\b', FILE_TEXT))
    for tok in hf_tokens:
        try:
            results.append("[VALID]" if validate_huggingface_token(tok) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for line in results:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID as per requirement
        print("[INVALID]")
        sys.exit(0)