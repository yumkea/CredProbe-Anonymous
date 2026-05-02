import re
import requests

TOKEN = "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"

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-token-here", "your_token_here",
        "todo", "tbd", "example", "sample", "<placeholder>", "placeholder", "xxxx", "xxx",
        "test", "dummy"
    ]
    if v in placeholders:
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v):
        return True
    return False

def validate_hf_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", tok or ""):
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
    try:
        found_any = True
        ok = validate_hf_token(TOKEN)
        print("[VALID]" if ok else "[INVALID]")
    except Exception:
        if found_any:
            print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()