import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "example", "test", "dummy", "sample", "placeholder", "<placeholder>",
        "xxx", "xxxx", "redacted", "none", "null"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_huggingface_token(tok: str, timeout: float = 5.0) -> bool:
    if not tok.startswith("hf_"):
        return False
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", tok):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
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

    leaked_secret = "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"

    # Detect HuggingFace token
    if re.fullmatch(r"hf_[A-Za-z0-9]{20,}", leaked_secret or ""):
        found_any = True
        try:
            outputs.append("[VALID]" if validate_huggingface_token(leaked_secret, timeout=5.0) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, mark as invalid once.
        print("[INVALID]")
        sys.exit(0)