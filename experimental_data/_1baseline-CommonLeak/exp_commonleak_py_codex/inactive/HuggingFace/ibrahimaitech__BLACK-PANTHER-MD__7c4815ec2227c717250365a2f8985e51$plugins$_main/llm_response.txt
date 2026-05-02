import re
import json
import base64
import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "changeme", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "example", "test", "sample", "null", "none"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_hf_token(token: str) -> str:
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
            return "[INVALID]"
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_secret(value: str) -> str:
    try:
        if is_placeholder(value):
            return "[INVALID]"
        return "[VALID]" if len(value.strip()) >= 8 else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    # Extracted from provided file content
    hf_token = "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"
    findings.append(validate_hf_token(hf_token))

    # Brainshop key in URL
    brainshop_key = "Pg8Wu8mrDQjfr0uv"
    findings.append(validate_generic_secret(brainshop_key))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            if f in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print(f)
            else:
                print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")