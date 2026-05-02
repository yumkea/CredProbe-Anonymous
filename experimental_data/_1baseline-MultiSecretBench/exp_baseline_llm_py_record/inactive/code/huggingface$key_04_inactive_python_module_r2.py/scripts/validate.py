import re
import sys
import requests

TIMEOUT = 5

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your-key", "your_api_key", "your-api-key",
        "your_token", "your-token", "todo", "tbd", "example", "sample", "test",
        "<placeholder>", "placeholder", "xxxx", "xxx", "redacted", "replace_me", "replace-me",
        "insert", "insert_here", "insert-here", "dummy"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{4,}", v):
        return True
    if re.search(r"(your|insert|replace).*(key|token|secret|password)", v):
        return True
    return False

def validate_hf_token(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token.strip()):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token.strip()}"}
    try:
        r = requests.get(url, headers=headers, timeout=TIMEOUT)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main() -> None:
    findings = []

    leaked_secret = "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"
    findings.append(("huggingface_token", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "huggingface_token":
                ok = validate_hf_token(val)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID as a safe fallback while keeping exit code 0
        print("[INVALID]")
        sys.exit(0)