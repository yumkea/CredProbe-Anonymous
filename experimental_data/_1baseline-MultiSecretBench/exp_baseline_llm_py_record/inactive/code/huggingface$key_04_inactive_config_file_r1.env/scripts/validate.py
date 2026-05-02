import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxxx", "<placeholder>",
        "placeholder", "example", "sample", "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_huggingface_token(tok: str, timeout: float = 5.0) -> bool:
    if not tok or is_placeholder(tok):
        return False
    # HuggingFace tokens typically start with hf_
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", tok):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other status codes: treat as invalid for deterministic output
        return False
    except Exception:
        return False

def main():
    found = []

    # Extracted directly from provided file content
    hf_token = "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"

    # Detect HuggingFace token
    if isinstance(hf_token, str) and hf_token.startswith("hf_"):
        found.append(("huggingface_token", hf_token))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in found:
        ok = False
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(val, timeout=5.0)
            else:
                ok = False
        except Exception:
            ok = False
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unexpected error and exit 0
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)