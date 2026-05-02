import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "your token", "your_token", "todo", "tbd", "example", "sample", "test",
        "<placeholder>", "placeholder", "xxxx", "xxx", "redacted", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if not token or is_placeholder(token):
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

    # Extracted from provided file content (do not print the value)
    hf_token = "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"

    results = []
    if re.fullmatch(r"hf_[A-Za-z0-9]{20,}", hf_token or ""):
        found_any = True
        results.append("[VALID]" if validate_huggingface_token(hf_token) else "[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(results) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID on any unexpected error
        sys.stdout.write("[INVALID]\n")