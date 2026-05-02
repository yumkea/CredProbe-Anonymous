import re
import json
import base64
import requests

def is_placeholder(v):
    if v is None:
        return True
    s = str(v).strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "null", "none"
    }
    return s in placeholders

def validate_hf_token(token):
    try:
        if is_placeholder(token):
            return False
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
            return False
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def validate_brainshop_key(url):
    try:
        m = re.search(r"key=([A-Za-z0-9]+)", url)
        if not m:
            return False
        key = m.group(1)
        if is_placeholder(key):
            return False
        return bool(re.fullmatch(r"[A-Za-z0-9]{8,}", key))
    except Exception:
        return False

def main():
    results = []

    hf_token = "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"
    results.append("[VALID]" if validate_hf_token(hf_token) else "[INVALID]")

    brainshop_url = "http://api.brainshop.ai/get?bid=175685&key=Pg8Wu8mrDQjfr0uv&uid=["
    results.append("[VALID]" if validate_brainshop_key(brainshop_url) else "[INVALID]")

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