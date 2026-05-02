import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "xxx", "<placeholder>", "placeholder", "example", "sample",
        "test", "dummy", "redacted", "replace_me"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "insert_", "replace_", "enter_"]) and len(v) <= 64:
        return True
    return False

def validate_hf_token(token: str) -> bool:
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

def main():
    try:
        text = """Architecture Review
Project: ShadowForge
Secret Type: Hugging Face API Token
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        found = []

        for m in re.finditer(r'\bhf_[A-Za-z0-9]{10,}\b', text):
            found.append(("huggingface_token", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            ok = False
            if typ == "huggingface_token":
                ok = validate_hf_token(val)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()