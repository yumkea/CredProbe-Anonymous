import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your ", "your_", "replace", "dummy"]):
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    try:
        r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False

    hf_token = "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"
    if hf_token:
        found_any = True
        try:
            ok = validate_huggingface_token(hf_token)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")