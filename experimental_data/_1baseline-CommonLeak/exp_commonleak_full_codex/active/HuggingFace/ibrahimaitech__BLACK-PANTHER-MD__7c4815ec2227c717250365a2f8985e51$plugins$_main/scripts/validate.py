import re
import json
import base64
import requests

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "sample", "null", "none", "undefined", ""
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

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
        return r.status_code == 200
    except Exception:
        return False

def validate_brainshop_key(k):
    try:
        if is_placeholder(k):
            return False
        return re.fullmatch(r"[A-Za-z0-9]{16}", k) is not None
    except Exception:
        return False

def main():
    results = []

    file_text = r'''http://api.brainshop.ai/get?bid=175685&key=Pg8Wu8mrDQjfr0uv&uid=[ ... Authorization: "Bearer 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"'''

    hf_tokens = set(re.findall(r'\bhf_[A-Za-z0-9]{20,}\b', file_text))
    brainshop_keys = set(re.findall(r'key=([A-Za-z0-9]{16})', file_text))

    for t in hf_tokens:
        results.append("[VALID]" if validate_hf_token(t) else "[INVALID]")

    for k in brainshop_keys:
        results.append("[VALID]" if validate_brainshop_key(k) else "[INVALID]")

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