import re
import requests

def is_placeholder(v):
    p = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "placeholder"
    }
    return p in placeholders

def validate_hf_token(token):
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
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

def main():
    try:
        content = """
Please confirm this Hugging Face API Token matches the runbook exactly:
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
"""
        tokens = re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", content)
        if not tokens:
            print("[NOT_FOUND]")
            return

        for t in tokens:
            if validate_hf_token(t):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()