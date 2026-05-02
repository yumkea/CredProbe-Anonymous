import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "none", "null", ""
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_hf_token(token: str) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        return r.status_code == 200
    except Exception:
        return False

def validate_generic_secret(value: str) -> bool:
    if is_placeholder(value):
        return False
    return len((value or "").strip()) >= 8

if __name__ == "__main__":
    findings = []

    hf_token = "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"
    findings.append(validate_hf_token(hf_token))

    access_token_value = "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"
    findings.append(validate_generic_secret(access_token_value))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")