import re
import sys
import requests

TOKEN = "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"

def validate_huggingface_token(token: str) -> bool:
    if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 10:
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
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
    try:
        found = []
        if re.fullmatch(r"hf_[A-Za-z0-9]{20,}", TOKEN or ""):
            found.append(("huggingface_token", TOKEN))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, val in found:
            ok = validate_huggingface_token(val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()