import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-token-here", "your_token_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "null", "none"
    ]
    if v in placeholders:
        return True
    if "placeholder" in v or "example" in v:
        return True
    return False

def validate_hf_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", tok.strip()):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok.strip()}"},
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
    found = []

    LEAKED_SECRET = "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"

    if "hf_" in LEAKED_SECRET:
        found.append(("huggingface_token", LEAKED_SECRET))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in found:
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
        sys.stdout.write("[INVALID]\n")