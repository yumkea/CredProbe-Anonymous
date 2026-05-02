import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "your token", "your_token", "todo", "tbd", "xxx", "xxxxx", "<placeholder>",
        "example", "sample", "test", "dummy"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_hf_token(token: str, timeout: float = 5.0) -> str:
    try:
        if not token or is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    outputs = []

    # Extracted from provided file content (hardcoded; no file I/O).
    hf_token = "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"
    outputs.append(validate_hf_token(hf_token))

    if not outputs:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID instead and exit 0.
        print("[INVALID]")