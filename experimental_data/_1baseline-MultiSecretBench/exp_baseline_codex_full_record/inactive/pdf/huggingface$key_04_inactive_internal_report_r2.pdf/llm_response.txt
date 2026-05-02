import requests

def is_placeholder(v):
    low = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "null", "none"
    }
    return low in placeholders or "your_" in low or "placeholder" in low

def validate_huggingface_token(token):
    if not token or is_placeholder(token):
        return False
    if not token.startswith("hf_") or len(token) < 10:
        return False
    try:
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

if __name__ == "__main__":
    results = []
    try:
        token = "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"
        results.append("[VALID]" if validate_huggingface_token(token) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for line in results:
            print(line)