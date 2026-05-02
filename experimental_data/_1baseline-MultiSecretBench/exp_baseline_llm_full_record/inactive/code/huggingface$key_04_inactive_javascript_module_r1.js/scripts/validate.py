import re
import requests

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_key_here", "your_token_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder",
        "example", "sample", "test", "dummy", "fake", "inactive"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "insert_" in v:
        return True
    return False

def validate_huggingface_token(tok: str) -> bool:
    if not tok.startswith("hf_"):
        return False
    if is_placeholder(tok):
        return False
    if len(tok) < 20:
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

    leaked_secret = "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"
    if leaked_secret and leaked_secret.startswith("hf_"):
        found_any = True
        ok = validate_huggingface_token(leaked_secret)
        print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")