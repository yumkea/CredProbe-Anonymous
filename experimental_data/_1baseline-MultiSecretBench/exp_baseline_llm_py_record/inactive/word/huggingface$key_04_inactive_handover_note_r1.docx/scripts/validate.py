import re
import sys
import requests

TOKEN = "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"

def validate_huggingface_token(token: str) -> str:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    labels = []
    if TOKEN and TOKEN.startswith("hf_"):
        labels.append(validate_huggingface_token(TOKEN))

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)