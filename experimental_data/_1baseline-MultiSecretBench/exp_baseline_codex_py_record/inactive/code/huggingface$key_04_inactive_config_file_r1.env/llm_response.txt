import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "todo",
        "<placeholder>", "placeholder", "example", "test", "dummy", "none", "null"
    }
    return s in placeholders or s == ""

def validate_hf_token(token: str) -> str:
    t = token.strip().strip('"').strip("'")
    if is_placeholder(t):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", t):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {t}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []
    leaked_secret = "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"
    if leaked_secret:
        results.append(validate_hf_token(leaked_secret))

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")