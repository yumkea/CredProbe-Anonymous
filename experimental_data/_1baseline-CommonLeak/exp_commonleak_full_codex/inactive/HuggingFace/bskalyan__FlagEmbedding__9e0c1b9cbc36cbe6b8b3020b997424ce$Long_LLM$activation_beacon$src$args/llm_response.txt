import re
import base64
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "none", "null", "nil", "dummy", "sample"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_hf_token(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return False
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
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
    results = []
    # Extracted from provided file content
    access_token = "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"

    # Detection: explicit access_token variable + HuggingFace token pattern
    if access_token:
        results.append("[VALID]" if validate_hf_token(access_token) else "[INVALID]")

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