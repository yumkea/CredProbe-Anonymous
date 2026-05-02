import re
import sys
import base64
import json

try:
    import requests
except Exception:
    requests = None

HF_TOKEN = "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"

PLACEHOLDERS = {
    "", "none", "null", "nil", "changeme", "change_me", "your_key_here", "your-token-here",
    "yourtokenhere", "your_api_key_here", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
    "example", "test", "dummy"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v or ""):
        return True
    if "placeholder" in v or "your_" in v or "changeme" in v:
        return True
    return False

def validate_hf_token(tok: str) -> bool:
    tok = tok.strip()
    if not tok.startswith("hf_") or len(tok) < 20:
        return False
    if is_placeholder(tok):
        return False
    if requests is None:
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

    # HuggingFace token detected in file content
    findings.append(("huggingface_token", HF_TOKEN))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "huggingface_token":
                ok = validate_hf_token(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; also must not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)