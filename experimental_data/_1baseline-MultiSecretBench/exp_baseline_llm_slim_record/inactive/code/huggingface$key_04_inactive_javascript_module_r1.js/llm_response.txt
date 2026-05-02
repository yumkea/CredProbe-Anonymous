import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "example", "sample", "test", "dummy", "insert_here", "replace_me"
    ]
    if v in placeholders:
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_hf_token(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token.strip()):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    try:
        r = requests.get(url, headers={"Authorization": f"Bearer {token.strip()}"}, timeout=5)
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

    hf_token = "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"
    if hf_token:
        found_any = True
        try:
            outputs.append("[VALID]" if validate_hf_token(hf_token) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    sys.stdout.write("\n".join(outputs) + ("\n" if outputs else ""))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)