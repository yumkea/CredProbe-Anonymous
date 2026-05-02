import requests
import re
import base64
import json

TOKEN = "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"

def is_placeholder(s: str) -> bool:
    if not s:
        return True
    t = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "<placeholder>", "placeholder", "example", "test", "xxx", "xxxx",
        "replace_me", "replace-me"
    ]
    if t in placeholders:
        return True
    if re.fullmatch(r"x{3,}", t):
        return True
    return False

def validate_hf_token(token: str) -> str:
    try:
        if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 20:
            return "[INVALID]"
        if is_placeholder(token):
            return "[INVALID]"
        # Live validation: whoami endpoint
        url = "https://huggingface.co/api/whoami-v2"
        r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Other status codes treated as invalid per conservative audit stance
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []
    if TOKEN and isinstance(TOKEN, str) and TOKEN.startswith("hf_"):
        findings.append(("huggingface_token", TOKEN))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "huggingface_token":
            print(validate_hf_token(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    main()