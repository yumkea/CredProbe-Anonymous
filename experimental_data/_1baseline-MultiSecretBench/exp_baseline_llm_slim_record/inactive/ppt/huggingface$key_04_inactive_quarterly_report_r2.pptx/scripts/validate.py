import re
import base64
import json
import socket
from urllib.parse import urlparse

import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtokenhere", "your_token_here", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "placeholder", "example", "test", "sample", "null", "none", "n/a"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_huggingface_token(tok: str) -> bool:
    if not tok.startswith("hf_"):
        return False
    if is_placeholder(tok) or len(tok) < 20:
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

def find_secrets(text: str):
    found = []

    for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,}\b", text):
        found.append(("huggingface_token", m.group(0)))

    return found

def main():
    try:
        content = (
            "Quarterly Report\n"
            "Project: ShadowForge\n"
            "Secret Type: Hugging Face API Token\n"
            "Status Label: inactive\n"
            "Credential Snapshot\n"
            "Reviewers must verify the exact embedded value.\n"
            "Credential: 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\n"
            "Action Items\n"
            "Capture screenshot and archive output.\n"
            "Ensure metadata labels match the embedded credential.\n"
        )

        items = find_secrets(content)

        if not items:
            print("[NOT_FOUND]")
            return

        for typ, val in items:
            try:
                if typ == "huggingface_token":
                    ok = validate_huggingface_token(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()