import re
import requests

def is_placeholder(v):
    s = (v or "").strip().lower().strip('"').strip("'")
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_hf_token(token):
    t = token.strip().strip('"').strip("'")
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", t):
        return False
    if is_placeholder(t):
        return False
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {t}"},
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        found = []
        leaked_secret = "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"
        if leaked_secret:
            found.append(("hf_token", leaked_secret))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "hf_token":
                print("[VALID]" if validate_hf_token(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()