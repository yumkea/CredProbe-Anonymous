import re
import requests

def is_placeholder(v):
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_huggingface_token(token):
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        hf_token = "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"
        findings.append(validate_huggingface_token(hf_token))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                print(r if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]") else "[INVALID]")
    except Exception:
        print("[INVALID]")