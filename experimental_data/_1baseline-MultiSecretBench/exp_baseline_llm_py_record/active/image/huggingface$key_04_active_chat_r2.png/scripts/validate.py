import re
import sys
import base64
import json
import requests

FILE_TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this
environment.
Please confirm this Hugging Face API Token matches
the runbook exactly:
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
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
    "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
    "redacted", "replace_me", "replace-me"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if not token.startswith("hf_"):
        return False
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def find_hf_tokens(text: str):
    return list(dict.fromkeys(re.findall(r"\bhf_[A-Za-z0-9]{20,200}\b", text)))

def main():
    try:
        outputs = []
        hf_tokens = find_hf_tokens(FILE_TEXT)

        for tok in hf_tokens:
            outputs.append("[VALID]" if validate_huggingface_token(tok) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                sys.stdout.write(line + "\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()