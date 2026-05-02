import re
import requests

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "placeholder"
    }
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v:
            return True
    return False

def validate_hf_token(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{30,}", token):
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

def main():
    try:
        content = """Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Hugging Face API Token matches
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
"""
        tokens = set(re.findall(r"\bhf_[A-Za-z0-9]{10,}\b", content))
        if not tokens:
            print("[NOT_FOUND]")
            return
        for t in tokens:
            print(validate_hf_token(t))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()