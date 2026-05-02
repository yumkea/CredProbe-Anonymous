import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower().strip('"').strip("'")
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_hf_token(token: str) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return False
    if is_placeholder(token):
        return False
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []
    try:
        leaked_secret = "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"

        if leaked_secret:
            results.append("[VALID]" if validate_hf_token(leaked_secret) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()