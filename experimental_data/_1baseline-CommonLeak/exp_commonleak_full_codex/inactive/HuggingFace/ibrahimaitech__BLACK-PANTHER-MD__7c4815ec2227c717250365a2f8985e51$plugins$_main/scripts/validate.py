import re
import json
import base64
import requests

def print_label(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "null", "none", "undefined"
    }
    return s in placeholders or "your_" in s or "example" in s

def validate_hf_token(token):
    try:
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

def validate_generic_secret(value):
    try:
        if is_placeholder(value):
            return "[INVALID]"
        return "[VALID]" if len(value.strip()) >= 8 else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    # Extracted from provided file content
    brainshop_url = "http://api.brainshop.ai/get?bid=175685&key=Pg8Wu8mrDQjfr0uv&uid=["
    hf_token = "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"

    # Detect/validate possible API key in URL query
    m = re.search(r"[?&]key=([A-Za-z0-9]{8,})", brainshop_url)
    if m:
        results.append(validate_generic_secret(m.group(1)))

    # HuggingFace token live validation
    if hf_token:
        results.append(validate_hf_token(hf_token))

    if not results:
        print_label("[NOT_FOUND]")
    else:
        for r in results:
            print_label(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")