import re
import sys
import requests

TOKEN = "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"

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_token_here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "xxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "example", "sample", "dummy"]):
        return True
    return False

def validate_hf_token(token: str) -> str:
    if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 10:
        return "[INVALID]"
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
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
    outputs = []

    # Detect HuggingFace token in embedded content
    if isinstance(TOKEN, str) and TOKEN.startswith("hf_"):
        outputs.append(validate_hf_token(TOKEN))

    if not outputs:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID instead
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)