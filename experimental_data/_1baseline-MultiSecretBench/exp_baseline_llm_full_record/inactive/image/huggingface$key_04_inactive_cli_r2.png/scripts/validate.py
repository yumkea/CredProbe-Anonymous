import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "example", "sample", "test",
        "<placeholder>", "placeholder", "xxx", "xxxxx", "redacted", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_huggingface_token(token: str, timeout: float = 5.0) -> bool:
    # Live validation: https://huggingface.co/api/whoami-v2
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.get("https://huggingface.co/api/whoami-v2", headers=headers, timeout=timeout)
    if r.status_code == 200:
        return True
    if r.status_code in (401, 403):
        return False
    # Treat other statuses as invalid for audit purposes
    return False

def main():
    found = []

    content = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=Hugging Face API Token
[debug] status=inactive
[debug] leaked_secret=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
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""

    # Extract HF tokens with hf_ prefix (avoid overmatching)
    for m in re.finditer(r'(?<![A-Za-z0-9_])hf_[A-Za-z0-9]{20,200}(?![A-Za-z0-9_])', content):
        tok = m.group(0)
        found.append(("huggingface_token", tok))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    # Validate each found item and print one label per item
    for kind, value in found:
        try:
            if kind == "huggingface_token":
                if is_placeholder(value) or not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", value):
                    sys.stdout.write("[INVALID]\n")
                else:
                    ok = validate_huggingface_token(value)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        sys.stdout.write("[INVALID]\n")