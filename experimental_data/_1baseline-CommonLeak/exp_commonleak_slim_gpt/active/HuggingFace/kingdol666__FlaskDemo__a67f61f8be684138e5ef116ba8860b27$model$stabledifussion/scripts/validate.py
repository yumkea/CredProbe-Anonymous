import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "your_api_key", "your_token", "your-secret",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample"
    ]
    return any(p in v for p in placeholders)

def validate_huggingface_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", tok or ""):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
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

    # Embedded extracted value from file content
    hf_token = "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"

    # Detect HuggingFace token pattern
    if hf_token.startswith("hf_"):
        findings.append(("huggingface_token", hf_token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(value)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for any unexpected error
        print("[INVALID]")
        sys.exit(0)