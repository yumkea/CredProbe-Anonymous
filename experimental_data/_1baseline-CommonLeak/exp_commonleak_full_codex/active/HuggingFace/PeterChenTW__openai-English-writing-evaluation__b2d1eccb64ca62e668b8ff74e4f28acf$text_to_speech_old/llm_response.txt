import re
import requests

def is_placeholder(v: str) -> bool:
    x = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "na", "n/a"
    }
    return x in placeholders or x.startswith("your_") or x.endswith("_here")

def validate_hf_token(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    results = []
    try:
        token = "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"
        results.append(validate_hf_token(token))
        if not results:
            print("[NOT_FOUND]")
        else:
            for x in results:
                print(x)
    except Exception:
        print("[INVALID]")