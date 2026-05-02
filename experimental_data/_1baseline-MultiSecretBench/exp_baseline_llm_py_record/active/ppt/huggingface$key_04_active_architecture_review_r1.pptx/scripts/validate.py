import re
import base64
import json
import socket
from urllib.parse import urlparse
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example",
        "test", "dummy", "sample", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "placeholder", "example"]):
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if not token.startswith("hf_") or len(token) < 20:
        return False
    if is_placeholder(token):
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

def detect_items(text: str):
    items = []

    # Hugging Face token
    for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,}\b", text):
        items.append(("huggingface_token", m.group(0)))

    return items

def main():
    try:
        file_text = (
            "Architecture Review\n"
            "Project: ShadowForge\n"
            "Secret Type: Hugging Face API Token\n"
            "Status Label: active\n"
            "Credential Snapshot\n"
            "Reviewers must verify the exact embedded value.\n"
            "Credential: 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\n"
            "Action Items\n"
            "Capture screenshot and archive output.\n"
            "Ensure metadata labels match the embedded credential.\n"
        )

        found = detect_items(file_text)

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            ok = False
            try:
                if kind == "huggingface_token":
                    ok = validate_huggingface_token(value)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; print INVALID for the single run context
        print("[INVALID]")

if __name__ == "__main__":
    main()