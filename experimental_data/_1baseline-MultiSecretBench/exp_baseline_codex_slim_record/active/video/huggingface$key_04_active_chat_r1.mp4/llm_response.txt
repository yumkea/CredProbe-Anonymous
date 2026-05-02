import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key_here", "placeholder", "sample", "dummy", "null", "none"
    }
    if s in placeholders:
        return True
    if "your_" in s and "_here" in s:
        return True
    return False

def validate_hf_token(token):
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
            return "[INVALID]"
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        found = []
        token = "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"
        found.append(("hf_token", token))

        if not found:
            print("[NOT_FOUND]")
        else:
            for typ, val in found:
                if typ == "hf_token":
                    print(validate_hf_token(val))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")