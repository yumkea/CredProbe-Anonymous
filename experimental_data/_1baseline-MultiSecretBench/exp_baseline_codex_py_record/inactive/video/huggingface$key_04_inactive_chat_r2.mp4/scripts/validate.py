import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_hf_token(token):
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{30,}", token):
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
    try:
        text = """Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Hugging Face API Token matches
...
Please confirm this Hugging Face API Token matches the runbook exactly:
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
"""
        tokens = set(re.findall(r"\bhf_[A-Za-z0-9]{30,}\b", text))
        if not tokens:
            print("[NOT_FOUND]")
            return
        for t in tokens:
            print("[VALID]" if validate_hf_token(t) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()