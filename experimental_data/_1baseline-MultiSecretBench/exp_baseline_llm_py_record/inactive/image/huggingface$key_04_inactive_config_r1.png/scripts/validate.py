import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= len(p) + 10:
            return True
    return False

def validate_huggingface_token(tok: str, timeout: float = 5.0) -> str:
    t = tok.strip().strip('"').strip("'")
    if is_placeholder(t):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", t):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {t}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    outputs = []

    # Extracted from provided file content (embedded directly; no file I/O).
    leaked_secret = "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"

    outputs.append(validate_huggingface_token(leaked_secret))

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