import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxxx", "xxx", "dummy"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*]{4,}", v):
        return True
    return False

def validate_hf_token(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    try:
        r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []

    # Extracted from provided file content
    hf_token = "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"

    # Detect HuggingFace token
    if re.fullmatch(r"hf_[A-Za-z0-9]{20,}", hf_token or ""):
        findings.append(("huggingface_token", hf_token))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in findings:
        ok = False
        try:
            if kind == "huggingface_token":
                ok = validate_hf_token(val)
            else:
                ok = False
        except Exception:
            ok = False

        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for safety.
        sys.stdout.write("[INVALID]\n")