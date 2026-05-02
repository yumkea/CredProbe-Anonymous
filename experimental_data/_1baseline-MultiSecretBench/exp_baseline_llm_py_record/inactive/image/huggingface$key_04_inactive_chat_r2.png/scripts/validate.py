import re
import sys
import base64
import json
import requests

TOKEN = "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"

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-token-here", "your_token_here",
        "yourapikey", "your_api_key", "your api key", "todo", "tbd", "xxx", "example",
        "<placeholder>", "placeholder", "testtoken", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if not token.startswith("hf_") or len(token) < 20 or is_placeholder(token):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def detect_items(text: str):
    items = []
    # HuggingFace token
    for m in re.finditer(r"\bhf_[A-Za-z0-9]{10,}\b", text):
        items.append(("huggingface_token", m.group(0)))
    return items

def main():
    try:
        file_text = (
            "Mina\n"
            "M\n"
            "Morning team, I am checking the release artifacts.\n"
            "Leo\n"
            "I am in the bridge and watching the logs.\n"
            "I just pulled the deployment notes for this environment.\n"
            "Please confirm this Hugging Face API Token matches the runbook exactly:\n"
            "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\n"
            "Mina\n"
            "M\n"
            "I see it. Marking this sample as inactive for QA labeling.\n"
            "Leo\n"
            "Leave it for the screenshot set and then rotate it.\n"
        )

        found = detect_items(file_text)
        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in found:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()