import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key-here", "yourapikey",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example",
        "test", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v or ""):
        return True
    return False

def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return False
    if is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    outputs = []

    hf_token = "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"
    if hf_token and not is_placeholder(hf_token):
        outputs.append("[VALID]" if validate_hf_token(hf_token) else "[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")