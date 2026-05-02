import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your-token-here", "your_token_here", "todo", "tbd", "xxx", "example",
        "<placeholder>", "placeholder", "sample", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_huggingface_token(tok: str) -> bool:
    if not tok or is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", tok):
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
    found_any = False

    hf_token = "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"
    found_any = True
    if validate_huggingface_token(hf_token):
        print("[VALID]")
    else:
        print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)