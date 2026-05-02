import re
import requests

LEAKED_SECRET = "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"

PLACEHOLDERS = {
    "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "change_me",
    "todo", "placeholder", "<placeholder>", "example", "test", "dummy", "sample"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if v in PLACEHOLDERS:
        return True
    if any(p in v for p in ["your_", "changeme", "change-me", "replace_me", "replace-me", "todo", "placeholder", "example", "sample"]):
        return True
    return False

def validate_huggingface_token(token: str) -> str:
    try:
        if not token or is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"hf_[A-Za-z0-9]{10,}", token):
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found_any = False
    outputs = []

    token = LEAKED_SECRET
    if token and token.startswith("hf_"):
        found_any = True
        outputs.append(validate_huggingface_token(token))

    if not found_any:
        print("[NOT_FOUND]")
        return
    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")