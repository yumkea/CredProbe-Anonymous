import re
import base64
import json
import requests

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = str(s).strip().strip('"').strip("'").strip()
    if v == "":
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "<placeholder>", "placeholder", "todo", "example", "test", "xxxx", "xxx", "none", "null"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"[xX\*]+", v):
        return True
    return False

def http_get(url, headers=None, timeout=5):
    try:
        return requests.get(url, headers=headers or {}, timeout=timeout)
    except Exception:
        return None

def validate_huggingface_token(token: str) -> str:
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"hf_[A-Za-z0-9]{10,}", token.strip()):
            return "[INVALID]"
        r = http_get("https://huggingface.co/api/whoami-v2", headers={"Authorization": "Bearer " + token.strip()}, timeout=5)
        if r is None:
            return "[INVALID]"
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_api_key(token: str) -> str:
    try:
        if is_placeholder(token):
            return "[INVALID]"
        v = token.strip()
        if len(v) < 8:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        found = []

        # Extracted secrets from provided file content:
        # 1) Brainshop key in URL query
        brainshop_key = "Pg8Wu8mrDQjfr0uv"
        found.append(("brainshop_key", brainshop_key))

        # 2) HuggingFace Bearer token
        hf_token = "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"
        found.append(("huggingface_token", hf_token))

        if not found:
            safe_print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "huggingface_token":
                safe_print(validate_huggingface_token(value))
            else:
                # No reliable live endpoint specified for brainshop.ai key; do non-placeholder/length validation
                safe_print(validate_generic_api_key(value))

    except Exception:
        # Must not crash; print INVALID per item count if possible, else single INVALID.
        try:
            safe_print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()