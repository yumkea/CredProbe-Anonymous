import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your_api_key", "your_token",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>",
        "placeholder", "dummy", "redacted"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in placeholders):
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if not isinstance(token, str):
        return False
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{16,200}", token.strip()):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token.strip()}"}
    try:
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        # Non-auth-related responses are treated as invalid for "usable" requirement
        return False
    except Exception:
        return False

def main():
    findings = []
    LEAKED_SECRET = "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"
    findings.append(("huggingface_token", LEAKED_SECRET))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")