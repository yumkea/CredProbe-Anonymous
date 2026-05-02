import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-token-here", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "none", "null"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_huggingface_token(token: str, timeout: float = 5.0) -> str:
    t = token.strip().strip('"').strip("'")
    if not t.startswith("hf_") or len(t) < 10 or is_placeholder(t):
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
        # Unknown response: treat as invalid to avoid false positives
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    # Embedded extracted values (no file I/O)
    leaked_secret = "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"
    secret_type = "Hugging Face API Token"

    if secret_type.lower().find("hugging face") != -1 and leaked_secret.startswith("hf_"):
        found.append(("huggingface_token", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        if kind == "huggingface_token":
            print(validate_huggingface_token(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID per found item if possible, else NOT_FOUND
        print("[INVALID]")