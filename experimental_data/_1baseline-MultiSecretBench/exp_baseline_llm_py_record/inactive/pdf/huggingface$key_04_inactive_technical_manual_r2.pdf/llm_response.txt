import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "<placeholder>", "placeholder", "example", "test", "dummy",
        "xxxx", "xxx", "redacted"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "insert_", "insert-", "replace_", "replace-"]):
        return True
    return False

def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token.strip()):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token.strip()}"},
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
    found_any = False
    outputs = []

    # Extracted from provided file content
    hf_token = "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"

    if hf_token and re.fullmatch(r"hf_[A-Za-z0-9]{10,200}", hf_token.strip()):
        found_any = True
        ok = validate_hf_token(hf_token)
        outputs.append("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID for unexpected runtime issues
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)