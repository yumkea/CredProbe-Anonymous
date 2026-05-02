import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "xxx", "changeme", "change_me", "your_key_here", "your-api-key", "your api key",
        "todo", "<placeholder>", "placeholder", "example", "test", "sample", "dummy"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v:
        return True
    if set(v) <= set("x*.-_"):
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if not token.startswith("hf_") or len(token) < 10:
        return False
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    # Extracted from provided file content
    hf_token = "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"

    if hf_token and hf_token.startswith("hf_"):
        found_any = True
        outputs.append("[VALID]" if validate_huggingface_token(hf_token) else "[INVALID]")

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
        sys.exit(0)