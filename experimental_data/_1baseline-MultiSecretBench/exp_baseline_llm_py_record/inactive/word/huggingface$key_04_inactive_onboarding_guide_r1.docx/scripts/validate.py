import re
import sys
import requests

TOKEN = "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"

def validate_hf_token(token: str) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token or ""):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
    except Exception:
        return False
    if r.status_code == 200:
        return True
    if r.status_code in (401, 403):
        return False
    return False

def main():
    try:
        found = []

        if "hf_" in TOKEN and re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", TOKEN or ""):
            found.append(("hf_token", TOKEN))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, tok in found:
            ok = validate_hf_token(tok)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()