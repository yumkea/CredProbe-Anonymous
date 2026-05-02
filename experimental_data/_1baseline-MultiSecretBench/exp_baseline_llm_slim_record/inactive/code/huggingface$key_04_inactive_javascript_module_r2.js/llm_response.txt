import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "xxxx", "dummy",
        "sample", "replace_me"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v):
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token.strip()):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token.strip()}"},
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
    findings = []

    leaked_secret = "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"

    if leaked_secret.startswith("hf_"):
        findings.append(("huggingface_token", leaked_secret))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in findings:
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass