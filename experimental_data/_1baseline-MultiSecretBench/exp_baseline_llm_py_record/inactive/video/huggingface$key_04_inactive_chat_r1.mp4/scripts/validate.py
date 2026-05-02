import re
import requests

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your_token_here",
        "todo", "tbd", "xxx", "xxxxx", "example", "sample", "test", "placeholder", "<placeholder>",
        "replace_me", "replace", "dummy"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace_me", "placeholder"]):
        return True
    return False

def validate_hf_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found_any = False
    outputs = []

    hf_token = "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"
    if hf_token:
        found_any = True
        outputs.append(validate_hf_token(hf_token))

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")