import re
import sys

import requests


def validate_hf_token(token: str) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{10,}", token or ""):
        return False
    if re.search(r"(your[_-]?token|example|test|dummy|changeme|todo|xxx|placeholder)", token, re.I):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    try:
        r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def main():
    found = []

    hf_token = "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"
    found.append(("hf_token", hf_token))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, val in found:
        ok = False
        try:
            ok = validate_hf_token(val)
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)